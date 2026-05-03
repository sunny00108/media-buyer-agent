"""
Report builder for Media Buyer Agent.
Combines Meta + Google data into formatted client reports.
"""

import os
import json
import argparse
import sys
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

OUTPUT_DIR = Path("reports/output")
TEMPLATES_DIR = Path("templates")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _run_script(script, action, client=None, days=None, date_range=None):
    """Run a data-pull script and return parsed JSON."""
    cmd = [sys.executable, f"scripts/{script}", "--action", action]
    if client:
        cmd.extend(["--client", client])
    if days:
        cmd.extend(["--days", str(days)])
    if date_range:
        cmd.extend(["--date_range", date_range])

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return []
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return []


def _aggregate_metrics(records):
    """Sum up metrics from a list of records."""
    totals = {
        "spend": 0, "impressions": 0, "clicks": 0, "conversions": 0,
        "conversion_value": 0, "reach": 0
    }
    for r in records:
        totals["spend"] += float(r.get("spend", 0))
        totals["impressions"] += int(r.get("impressions", 0))
        totals["clicks"] += int(r.get("clicks", 0))
        totals["conversions"] += float(r.get("conversions", 0))
        totals["conversion_value"] += float(r.get("conversion_value", 0) or r.get("all_conversions_value", 0))
        totals["reach"] += int(r.get("reach", 0))

    totals["ctr"] = round(totals["clicks"] / totals["impressions"] * 100, 2) if totals["impressions"] > 0 else 0
    totals["cpc"] = round(totals["spend"] / totals["clicks"], 2) if totals["clicks"] > 0 else 0
    totals["cpm"] = round(totals["spend"] / totals["impressions"] * 1000, 2) if totals["impressions"] > 0 else 0
    totals["cpa"] = round(totals["spend"] / totals["conversions"], 2) if totals["conversions"] > 0 else 0
    totals["roas"] = round(totals["conversion_value"] / totals["spend"], 2) if totals["spend"] > 0 else 0
    totals["cvr"] = round(totals["conversions"] / totals["clicks"] * 100, 2) if totals["clicks"] > 0 else 0
    return totals


def _format_currency(value):
    return f"${value:,.2f}"


def _format_pct(value):
    return f"{value:.2f}%"


def build_daily_report(client, date=None):
    """Build a daily performance report."""
    date = date or datetime.now().strftime("%Y-%m-%d")
    meta_data = _run_script("meta_ads_api.py", "get_report", client=client, days=1)
    google_data = _run_script("google_ads_api.py", "get_report", client=client, days=1)

    meta = _aggregate_metrics(meta_data)
    google = _aggregate_metrics(google_data)
    total_spend = meta["spend"] + google["spend"]
    total_conv = meta["conversions"] + google["conversions"]
    blended_cpa = round(total_spend / total_conv, 2) if total_conv > 0 else 0
    total_value = meta["conversion_value"] + google["conversion_value"]
    blended_roas = round(total_value / total_spend, 2) if total_spend > 0 else 0

    report = f"""# Daily Performance Report — {client}
**Date:** {date} | **Prepared by:** Admiral Media

---

## Yesterday's Snapshot

| Platform | Spend | Impressions | Clicks | CTR | Conversions | CPA | ROAS |
|----------|-------|-------------|--------|-----|-------------|-----|------|
| Meta Ads | {_format_currency(meta['spend'])} | {meta['impressions']:,} | {meta['clicks']:,} | {_format_pct(meta['ctr'])} | {meta['conversions']:.0f} | {_format_currency(meta['cpa'])} | {meta['roas']} |
| Google Ads | {_format_currency(google['spend'])} | {google['impressions']:,} | {google['clicks']:,} | {_format_pct(google['ctr'])} | {google['conversions']:.0f} | {_format_currency(google['cpa'])} | {google['roas']} |
| **TOTAL** | **{_format_currency(total_spend)}** | | | | **{total_conv:.0f}** | **{_format_currency(blended_cpa)}** | **{blended_roas}** |

---

## Top Performing Campaigns

### Meta Ads — Top 3
"""

    meta_sorted = sorted(meta_data, key=lambda x: float(x.get("spend", 0)), reverse=True)[:3]
    for i, campaign in enumerate(meta_sorted, 1):
        report += f"{i}. **{campaign.get('campaign_name', 'N/A')}** — "
        report += f"Spend: {_format_currency(float(campaign.get('spend', 0)))} | "
        report += f"CPA: {_format_currency(float(campaign.get('cpa', 0)))} | "
        report += f"ROAS: {campaign.get('roas', 0)}\n"

    report += "\n### Google Ads — Top 3\n"
    google_sorted = sorted(google_data, key=lambda x: float(x.get("spend", 0)), reverse=True)[:3]
    for i, campaign in enumerate(google_sorted, 1):
        report += f"{i}. **{campaign.get('campaign_name', 'N/A')}** — "
        report += f"Spend: {_format_currency(float(campaign.get('spend', 0)))} | "
        report += f"CPA: {_format_currency(float(campaign.get('cpa', 0)))} | "
        report += f"ROAS: {campaign.get('roas', 0)}\n"

    report += f"""
---

## Generated
Report generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""

    output_path = OUTPUT_DIR / f"daily_report_{client}_{date}.md"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(json.dumps({"status": "built", "path": str(output_path), "type": "daily"}))
    return str(output_path)


def build_weekly_report(client, date=None):
    """Build a weekly performance report."""
    date = date or datetime.now().strftime("%Y-%m-%d")
    meta_data = _run_script("meta_ads_api.py", "get_report", client=client, days=7)
    google_data = _run_script("google_ads_api.py", "get_report", client=client, days=7)

    meta = _aggregate_metrics(meta_data)
    google = _aggregate_metrics(google_data)
    total_spend = meta["spend"] + google["spend"]
    total_conv = meta["conversions"] + google["conversions"]
    blended_cpa = round(total_spend / total_conv, 2) if total_conv > 0 else 0
    total_value = meta["conversion_value"] + google["conversion_value"]
    blended_roas = round(total_value / total_spend, 2) if total_spend > 0 else 0

    week_start = (datetime.now() - timedelta(days=7)).strftime("%b %d")
    week_end = datetime.now().strftime("%b %d, %Y")

    report = f"""# Weekly Performance Report — {client}
**Week:** {week_start} → {week_end} | **Prepared by:** Admiral Media

---

## Executive Summary

This week we spent {_format_currency(total_spend)} across Meta and Google Ads, generating {total_conv:.0f} conversions at a blended CPA of {_format_currency(blended_cpa)} and {blended_roas}x ROAS.

---

## Weekly KPI Dashboard

| Metric | This Week |
|--------|-----------|
| Total Spend | {_format_currency(total_spend)} |
| Total Conversions | {total_conv:.0f} |
| Blended CPA | {_format_currency(blended_cpa)} |
| Blended ROAS | {blended_roas} |

---

## Platform Breakdown

### Meta Ads
| Metric | Value |
|--------|-------|
| Spend | {_format_currency(meta['spend'])} |
| Impressions | {meta['impressions']:,} |
| Clicks | {meta['clicks']:,} |
| CTR | {_format_pct(meta['ctr'])} |
| CPC | {_format_currency(meta['cpc'])} |
| CPM | {_format_currency(meta['cpm'])} |
| Conversions | {meta['conversions']:.0f} |
| CPA | {_format_currency(meta['cpa'])} |
| ROAS | {meta['roas']} |

### Google Ads
| Metric | Value |
|--------|-------|
| Spend | {_format_currency(google['spend'])} |
| Impressions | {google['impressions']:,} |
| Clicks | {google['clicks']:,} |
| CTR | {_format_pct(google['ctr'])} |
| CPC | {_format_currency(google['cpc'])} |
| Conversions | {google['conversions']:.0f} |
| CPA | {_format_currency(google['cpa'])} |
| ROAS | {google['roas']} |

---

## Next Week's Priorities
1. Review and optimize underperforming campaigns
2. Check creative frequency and refresh if needed
3. Review search terms for negative keyword opportunities

---

## Generated
Report generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""

    output_path = OUTPUT_DIR / f"weekly_report_{client}_{date}.md"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(json.dumps({"status": "built", "path": str(output_path), "type": "weekly"}))
    return str(output_path)


def build_monthly_report(client, month=None):
    """Build a monthly performance report."""
    month = month or datetime.now().strftime("%Y-%m")
    meta_data = _run_script("meta_ads_api.py", "get_report", client=client, date_range="month_to_date")
    google_data = _run_script("google_ads_api.py", "get_report", client=client, date_range="month_to_date")

    meta = _aggregate_metrics(meta_data)
    google = _aggregate_metrics(google_data)
    total_spend = meta["spend"] + google["spend"]
    total_conv = meta["conversions"] + google["conversions"]
    blended_cpa = round(total_spend / total_conv, 2) if total_conv > 0 else 0
    total_value = meta["conversion_value"] + google["conversion_value"]
    blended_roas = round(total_value / total_spend, 2) if total_spend > 0 else 0

    report = f"""# Monthly Performance Report — {client}
**Month:** {datetime.now().strftime("%B %Y")} | **Prepared by:** Admiral Media

---

## Month in Review

Total investment of {_format_currency(total_spend)} across Meta and Google Ads generated {total_conv:.0f} conversions at {_format_currency(blended_cpa)} CPA and {blended_roas}x ROAS.

---

## Monthly KPI Summary

| KPI | Meta Ads | Google Ads | Combined |
|-----|----------|------------|----------|
| Spend | {_format_currency(meta['spend'])} | {_format_currency(google['spend'])} | {_format_currency(total_spend)} |
| Impressions | {meta['impressions']:,} | {google['impressions']:,} | {meta['impressions']+google['impressions']:,} |
| Clicks | {meta['clicks']:,} | {google['clicks']:,} | {meta['clicks']+google['clicks']:,} |
| CTR | {_format_pct(meta['ctr'])} | {_format_pct(google['ctr'])} | — |
| Conversions | {meta['conversions']:.0f} | {google['conversions']:.0f} | {total_conv:.0f} |
| CPA | {_format_currency(meta['cpa'])} | {_format_currency(google['cpa'])} | {_format_currency(blended_cpa)} |
| ROAS | {meta['roas']} | {google['roas']} | {blended_roas} |
| Revenue | {_format_currency(meta['conversion_value'])} | {_format_currency(google['conversion_value'])} | {_format_currency(total_value)} |

---

## Next Month Strategy

### Priorities
1. Scale campaigns performing at CPA below target
2. Creative refresh for any ads showing fatigue
3. Expand keyword list based on search terms data

---

## Generated
Report generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""

    output_path = OUTPUT_DIR / f"monthly_report_{client}_{month}.md"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(json.dumps({"status": "built", "path": str(output_path), "type": "monthly"}))
    return str(output_path)


def analyze_performance(client):
    """Quick performance analysis for optimizer."""
    meta_data = _run_script("meta_ads_api.py", "get_report", client=client, days=7)
    google_data = _run_script("google_ads_api.py", "get_report", client=client, days=7)
    meta = _aggregate_metrics(meta_data)
    google = _aggregate_metrics(google_data)
    print(json.dumps({"meta": meta, "google": google}, indent=2))


def monthly_budget_reconciliation(client, month=None):
    """Budget reconciliation for end of month."""
    month = month or datetime.now().strftime("%Y-%m")
    meta_data = _run_script("meta_ads_api.py", "get_spend", client=client, date_range="month_to_date")
    google_data = _run_script("google_ads_api.py", "get_spend", client=client, date_range="month_to_date")

    meta_total = sum(float(r.get("spend", 0)) for r in meta_data)
    google_total = sum(float(r.get("spend", 0)) for r in google_data)

    output = {
        "month": month,
        "client": client,
        "meta_spend": meta_total,
        "google_spend": google_total,
        "total_spend": meta_total + google_total,
        "generated": datetime.now().isoformat(),
    }
    print(json.dumps(output, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Report builder")
    parser.add_argument("--client", required=True)
    parser.add_argument("--type", default="weekly", dest="report_type")
    parser.add_argument("--action", default=None)
    parser.add_argument("--date", default=None)
    parser.add_argument("--month", default=None)
    parser.add_argument("--output", default=None)
    parser.add_argument("--include_optimization_log", default="false")
    args = parser.parse_args()

    if args.action == "analyze_performance":
        analyze_performance(args.client)
    elif args.action == "monthly_budget_reconciliation":
        monthly_budget_reconciliation(args.client, args.month)
    elif args.report_type == "daily":
        build_daily_report(args.client, args.date)
    elif args.report_type == "weekly":
        build_weekly_report(args.client, args.date)
    elif args.report_type == "monthly":
        build_monthly_report(args.client, args.month)
    else:
        print(json.dumps({"error": f"Unknown report type: {args.report_type}"}))
        sys.exit(1)


if __name__ == "__main__":
    main()
