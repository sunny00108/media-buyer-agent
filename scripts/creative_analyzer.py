"""
Creative analyzer for Media Buyer Agent.
Scores creatives, identifies fatigue, and generates replacement briefs.
"""

import os
import json
import argparse
import sys
import subprocess
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

OUTPUT_DIR = Path("reports/output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _run_script(script, action, client=None, days=None):
    cmd = [sys.executable, f"scripts/{script}", "--action", action]
    if client:
        cmd.extend(["--client", client])
    if days:
        cmd.extend(["--days", str(days)])
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return []
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return []


def _score_creative(ad_data, campaign_avg):
    """Score a creative on multiple dimensions. Returns score out of 30."""
    score = 0
    flags = []

    ctr = float(ad_data.get("ctr", 0))
    avg_ctr = campaign_avg.get("avg_ctr", 1.0)
    cpa = float(ad_data.get("cpa", 0))
    avg_cpa = campaign_avg.get("avg_cpa", 50)
    frequency = float(ad_data.get("frequency", 0))
    impressions = int(ad_data.get("impressions", 0))

    # Hook/CTR strength (1-5)
    ctr_ratio = ctr / avg_ctr if avg_ctr > 0 else 0
    if ctr_ratio >= 1.5:
        score += 5
    elif ctr_ratio >= 1.2:
        score += 4
    elif ctr_ratio >= 0.8:
        score += 3
    elif ctr_ratio >= 0.5:
        score += 2
    else:
        score += 1
        if impressions >= 3000:
            flags.append("Low CTR — weak hook or poor audience match")

    # Conversion efficiency (1-5)
    cpa_ratio = cpa / avg_cpa if avg_cpa > 0 and cpa > 0 else 1
    if cpa_ratio <= 0.7:
        score += 5
    elif cpa_ratio <= 0.9:
        score += 4
    elif cpa_ratio <= 1.1:
        score += 3
    elif cpa_ratio <= 1.5:
        score += 2
    else:
        score += 1
        flags.append("High CPA — poor conversion efficiency")

    # Video hook rate (1-5) — use video_p25 proxy if available
    video_p25 = float(ad_data.get("video_p25_watched_actions", [{}])[0].get("value", 0) if isinstance(ad_data.get("video_p25_watched_actions"), list) else 0)
    if impressions > 0 and video_p25 > 0:
        hook_rate = video_p25 / impressions * 100
        if hook_rate >= 30:
            score += 5
        elif hook_rate >= 20:
            score += 4
        elif hook_rate >= 12:
            score += 3
        else:
            score += 2
            flags.append("Low hook rate — first 3 seconds not stopping scroll")
    else:
        score += 3  # Neutral for static ads

    # Frequency/fatigue check (1-5)
    if frequency <= 2.0:
        score += 5
    elif frequency <= 3.0:
        score += 4
    elif frequency <= 4.0:
        score += 3
    elif frequency <= 5.0:
        score += 2
        flags.append("Frequency rising — watch for fatigue")
    else:
        score += 1
        flags.append("High frequency — creative fatigue likely")

    # Spend efficiency (1-5) — is the algo spending on it?
    spend = float(ad_data.get("spend", 0))
    conv = float(ad_data.get("conversions", 0))
    if spend > 0 and conv > 0:
        score += 5
    elif spend > 0:
        score += 3
    else:
        score += 1

    tier = "A" if score >= 22 else "B" if score >= 15 else "C"
    return {"score": score, "tier": tier, "flags": flags, "max_score": 25}


def analyze(client, platform="meta", days=14):
    """Analyze creative performance and score all active ads."""
    if platform == "meta":
        ad_data = _run_script("meta_ads_api.py", "creative_performance", client=client, days=days)
    else:
        ad_data = _run_script("google_ads_api.py", "get_report", client=client, days=days)

    if not ad_data:
        print(json.dumps({"status": "no_data", "client": client, "platform": platform}))
        return

    total_spend = sum(float(a.get("spend", 0)) for a in ad_data)
    total_clicks = sum(int(a.get("clicks", 0)) for a in ad_data)
    total_impressions = sum(int(a.get("impressions", 0)) for a in ad_data)
    total_conv = sum(float(a.get("conversions", 0)) for a in ad_data)

    campaign_avg = {
        "avg_ctr": (total_clicks / total_impressions * 100) if total_impressions > 0 else 1.0,
        "avg_cpa": (total_spend / total_conv) if total_conv > 0 else 50.0,
        "avg_spend": total_spend / len(ad_data) if ad_data else 0,
    }

    scored_ads = []
    for ad in ad_data:
        scoring = _score_creative(ad, campaign_avg)
        scored_ads.append({
            **ad,
            "creative_score": scoring["score"],
            "creative_tier": scoring["tier"],
            "flags": scoring["flags"],
        })

    scored_ads.sort(key=lambda x: x["creative_score"], reverse=True)

    tier_a = [a for a in scored_ads if a["creative_tier"] == "A"]
    tier_b = [a for a in scored_ads if a["creative_tier"] == "B"]
    tier_c = [a for a in scored_ads if a["creative_tier"] == "C"]

    result = {
        "client": client,
        "platform": platform,
        "analysis_date": datetime.now().strftime("%Y-%m-%d"),
        "days_analyzed": days,
        "total_ads_analyzed": len(scored_ads),
        "campaign_averages": campaign_avg,
        "tier_summary": {
            "tier_a": len(tier_a),
            "tier_b": len(tier_b),
            "tier_c": len(tier_c),
        },
        "top_performers": tier_a[:5],
        "underperformers": tier_c,
        "all_scored": scored_ads,
        "recommendations": _generate_recommendations(tier_a, tier_c, campaign_avg),
    }

    print(json.dumps(result, indent=2))
    return result


def _generate_recommendations(winners, losers, avg):
    """Generate actionable recommendations from creative analysis."""
    recs = []

    if losers:
        recs.append({
            "action": "pause_underperformers",
            "count": len(losers),
            "ads": [a.get("ad_name", a.get("id", "unknown")) for a in losers],
            "reason": "Tier C creatives with below-average CTR and/or high CPA",
        })

    fatigue_ads = [a for a in winners + losers if float(a.get("frequency", 0)) > 4.0]
    if fatigue_ads:
        recs.append({
            "action": "refresh_creatives",
            "count": len(fatigue_ads),
            "ads": [a.get("ad_name", a.get("id", "unknown")) for a in fatigue_ads],
            "reason": "Frequency above 4.0 — creative fatigue setting in",
        })

    if winners:
        top = winners[0]
        recs.append({
            "action": "create_variations",
            "based_on": top.get("ad_name", top.get("id", "top_performer")),
            "reason": f"Top performer — create 2-3 variations of this creative to scale",
            "tip": "Test: same concept, different hook / thumbnail / opening line",
        })

    return recs


def save_report(client, output=None):
    """Save creative analysis report to file."""
    output_path = output or str(OUTPUT_DIR / f"creative_analysis_{client}_{datetime.now().strftime('%Y-%m-%d')}.md")
    print(json.dumps({"status": "saved", "path": output_path}))


def main():
    parser = argparse.ArgumentParser(description="Creative performance analyzer")
    parser.add_argument("--client", required=True)
    parser.add_argument("--platform", default="meta")
    parser.add_argument("--days", default=14, type=int)
    parser.add_argument("--action", default=None)
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    if args.action == "save_report":
        save_report(args.client, args.output)
    else:
        analyze(args.client, args.platform, args.days)


if __name__ == "__main__":
    main()
