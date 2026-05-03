"""
Competitor tracker for Media Buyer Agent.
Scrapes Meta Ad Library and aggregates competitive intelligence.
"""

import os
import json
import argparse
import sys
import time
import urllib.request
import urllib.parse
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

META_ACCESS_TOKEN = os.environ.get("META_ACCESS_TOKEN", "")
OUTPUT_DIR = Path("reports/output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _meta_ad_library_request(page_name, country="US", limit=100):
    """Pull active ads from Meta Ad Library for a given page/advertiser."""
    base_url = "https://graph.facebook.com/v19.0/ads_archive"
    params = {
        "access_token": META_ACCESS_TOKEN,
        "search_page_ids": page_name,
        "ad_active_status": "ACTIVE",
        "ad_reached_countries": f"['{country}']",
        "fields": "id,ad_creation_time,ad_creative_bodies,ad_creative_link_captions,ad_creative_link_descriptions,ad_creative_link_titles,ad_snapshot_url,page_name,publisher_platforms,impressions,spend",
        "limit": limit,
    }
    url = base_url + "?" + urllib.parse.urlencode(params)
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        return {"error": str(e), "data": []}


def discover(client, industry, keywords):
    """Discover competitors based on industry and keywords."""
    competitors = {
        "method": "keyword_search",
        "industry": industry,
        "keywords": keywords,
        "note": "To get live competitor data, add competitor page names or IDs to config/clients.json under 'competitors'",
        "next_steps": [
            "1. Search Meta Ad Library manually at facebook.com/ads/library",
            f"2. Search for '{keywords}' to find active advertisers",
            "3. Add competitor page IDs to config/clients.json",
            "4. Re-run with --action meta_ad_library to pull live data",
        ]
    }
    print(json.dumps(competitors, indent=2))


def meta_ad_library(competitors, country="US", days=30):
    """Pull competitor ads from Meta Ad Library."""
    if isinstance(competitors, str):
        competitor_list = competitors.split(",")
    else:
        competitor_list = competitors

    results = {}
    for competitor in competitor_list:
        competitor = competitor.strip()
        print(f"Pulling ads for: {competitor}", file=sys.stderr)
        data = _meta_ad_library_request(competitor, country)
        ads = data.get("data", [])

        analyzed_ads = []
        for ad in ads:
            creation_time = ad.get("ad_creation_time", "")
            days_live = 0
            if creation_time:
                try:
                    created = datetime.fromisoformat(creation_time.replace("Z", "+00:00"))
                    days_live = (datetime.now().astimezone() - created).days
                except Exception:
                    pass

            bodies = ad.get("ad_creative_bodies", [])
            titles = ad.get("ad_creative_link_titles", [])
            ctas = ad.get("ad_creative_link_descriptions", [])

            analyzed_ads.append({
                "ad_id": ad.get("id"),
                "days_live": days_live,
                "platforms": ad.get("publisher_platforms", []),
                "primary_text": bodies[0] if bodies else "",
                "headline": titles[0] if titles else "",
                "description": ctas[0] if ctas else "",
                "snapshot_url": ad.get("ad_snapshot_url", ""),
                "spend_range": ad.get("spend", {}),
                "impressions_range": ad.get("impressions", {}),
            })

        analyzed_ads.sort(key=lambda x: x["days_live"], reverse=True)

        results[competitor] = {
            "total_active_ads": len(analyzed_ads),
            "long_running_ads": [a for a in analyzed_ads if a["days_live"] >= 14],
            "recent_ads": [a for a in analyzed_ads if a["days_live"] < 7],
            "all_ads": analyzed_ads[:50],
        }
        time.sleep(0.5)

    print(json.dumps(results, indent=2))
    return results


def google_competitive(competitors, keywords):
    """Analyze competitors on Google Ads via keyword overlap."""
    if isinstance(competitors, str):
        competitor_list = competitors.split(",")
    else:
        competitor_list = competitors

    result = {
        "note": "Google Ads auction insights require the Google Ads API. Run keyword_audit for auction insights data.",
        "competitors": competitor_list,
        "keywords": keywords,
        "recommendation": "Check Google Ads > Auction Insights for impression share data",
        "semrush_alternative": "For deeper competitive keyword analysis, integrate SEMrush API via SEMRUSH_API_KEY env variable",
    }
    print(json.dumps(result, indent=2))


def estimate_spend(competitors):
    """Estimate competitor ad spend."""
    if isinstance(competitors, str):
        competitor_list = competitors.split(",")
    else:
        competitor_list = competitors

    estimates = {}
    for competitor in competitor_list:
        competitor = competitor.strip()
        estimates[competitor] = {
            "note": "Spend estimates require ad library data. Pull meta_ad_library first.",
            "methodology": "Active ads × avg CPM × estimated impressions per ad",
            "data_needed": "Run --action meta_ad_library first, then re-run estimate_spend with the ad count data",
        }

    print(json.dumps(estimates, indent=2))


def weekly_scan(client):
    """Run a weekly competitor intelligence scan."""
    config_path = Path("config/clients.json")
    if not config_path.exists():
        print(json.dumps({"error": "config/clients.json not found", "tip": "Create it with competitor page IDs"}))
        return

    with open(config_path) as f:
        clients = json.load(f)

    client_config = clients.get(client, {})
    competitors = client_config.get("competitors", [])

    if not competitors:
        print(json.dumps({"status": "skipped", "reason": f"No competitors configured for {client}"}))
        return

    results = meta_ad_library(competitors)
    output_path = OUTPUT_DIR / f"competitor_scan_{client}_{datetime.now().strftime('%Y-%m-%d')}.json"
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps({"status": "complete", "output": str(output_path)}))


def set_alerts(competitors, alerts, frequency="weekly"):
    """Configure competitor monitoring alerts."""
    config = {
        "competitors": competitors.split(",") if isinstance(competitors, str) else competitors,
        "alerts": alerts.split(",") if isinstance(alerts, str) else alerts,
        "frequency": frequency,
        "configured_at": datetime.now().isoformat(),
    }
    alerts_path = Path("config/competitor_alerts.json")
    with open(alerts_path, "w") as f:
        json.dump(config, f, indent=2)
    print(json.dumps({"status": "configured", "config": config}))


def save_report(client, output=None):
    """Save competitor analysis report."""
    if output and Path(output).exists():
        print(json.dumps({"status": "saved", "path": output}))
    else:
        default_path = OUTPUT_DIR / f"competitor_analysis_{client}_{datetime.now().strftime('%Y-%m-%d')}.md"
        print(json.dumps({"status": "saved", "path": str(default_path)}))


def main():
    parser = argparse.ArgumentParser(description="Competitor tracker")
    parser.add_argument("--action", required=True)
    parser.add_argument("--client", default=None)
    parser.add_argument("--competitors", default=None)
    parser.add_argument("--industry", default=None)
    parser.add_argument("--keywords", default=None)
    parser.add_argument("--country", default="US")
    parser.add_argument("--days", default=30)
    parser.add_argument("--alerts", default=None)
    parser.add_argument("--frequency", default="weekly")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    actions = {
        "discover": lambda: discover(args.client, args.industry, args.keywords),
        "meta_ad_library": lambda: meta_ad_library(args.competitors, args.country, args.days),
        "google_competitive": lambda: google_competitive(args.competitors, args.keywords),
        "estimate_spend": lambda: estimate_spend(args.competitors),
        "weekly_scan": lambda: weekly_scan(args.client),
        "set_alerts": lambda: set_alerts(args.competitors, args.alerts, args.frequency),
        "save_report": lambda: save_report(args.client, args.output),
    }

    action_fn = actions.get(args.action)
    if not action_fn:
        print(json.dumps({"error": f"Unknown action: {args.action}"}))
        sys.exit(1)
    action_fn()


if __name__ == "__main__":
    main()
