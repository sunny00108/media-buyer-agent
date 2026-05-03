"""
Weekly optimization orchestrator for Media Buyer Agent.
Runs the full cycle: health check → budget → performance → creative → competitor → optimize → report → log.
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


def _run(script, action, **kwargs):
    """Run a script with args and return parsed output."""
    cmd = [sys.executable, f"scripts/{script}", "--action", action]
    for key, value in kwargs.items():
        if value is not None:
            cmd.extend([f"--{key}", str(value)])
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return json.loads(result.stdout), result.returncode == 0
    except json.JSONDecodeError:
        return {"raw": result.stdout, "stderr": result.stderr}, result.returncode == 0


def _load_clients():
    config_path = Path("config/clients.json")
    if config_path.exists():
        with open(config_path) as f:
            return json.load(f)
    return {}


def run_client_cycle(client):
    """Run the full optimization cycle for a single client."""
    start_time = datetime.now()
    log = {"client": client, "started": start_time.isoformat(), "steps": []}

    print(f"\n{'='*60}", file=sys.stderr)
    print(f"Starting cycle for: {client}", file=sys.stderr)
    print(f"{'='*60}", file=sys.stderr)

    # Step 1: Pre-flight health checks
    print("Step 1: Health checks...", file=sys.stderr)
    meta_health, ok1 = _run("meta_ads_api.py", "health_check")
    google_health, ok2 = _run("google_ads_api.py", "health_check")
    sheets_health, ok3 = _run("sheets_manager.py", "health_check")
    log["steps"].append({"step": "health_check", "meta": ok1, "google": ok2, "sheets": ok3})

    if not ok1 or not ok2:
        log["status"] = "ABORTED"
        log["reason"] = "API health checks failed"
        print(json.dumps(log, indent=2))
        return

    # Step 2: Budget pacing
    print("Step 2: Budget pacing check...", file=sys.stderr)
    meta_spend, _ = _run("meta_ads_api.py", "get_spend", client=client, date_range="month_to_date")
    google_spend, _ = _run("google_ads_api.py", "get_spend", client=client, date_range="month_to_date")
    log["steps"].append({"step": "budget_pacing", "status": "checked"})

    # Step 3: Pull 7-day performance
    print("Step 3: Pulling performance data...", file=sys.stderr)
    meta_perf, _ = _run("meta_ads_api.py", "get_performance", client=client, days=7)
    google_perf, _ = _run("google_ads_api.py", "get_performance", client=client, days=7)
    log["steps"].append({"step": "performance_pull", "status": "complete"})

    # Step 4: Creative analysis
    print("Step 4: Creative analysis...", file=sys.stderr)
    creative_analysis, _ = _run("creative_analyzer.py", "analyze", client=client, platform="meta", days=14)
    log["steps"].append({
        "step": "creative_analysis",
        "tier_a": creative_analysis.get("tier_summary", {}).get("tier_a", 0),
        "tier_c": creative_analysis.get("tier_summary", {}).get("tier_c", 0),
    })

    # Step 5: Competitor scan
    print("Step 5: Competitor scan...", file=sys.stderr)
    competitor_data, _ = _run("competitor_tracker.py", "weekly_scan", client=client)
    log["steps"].append({"step": "competitor_scan", "status": "complete"})

    # Step 6: Build optimization plan
    print("Step 6: Building optimization plan...", file=sys.stderr)
    meta_changes = []
    google_changes = []

    underperformers = creative_analysis.get("underperformers", [])
    for ad in underperformers:
        if ad.get("id"):
            meta_changes.append({
                "action": "pause_ad",
                "ad_id": ad["id"],
                "reason": f"Tier C creative: score {ad.get('creative_score', 0)}/25",
            })

    if meta_changes:
        print(f"  Pausing {len(meta_changes)} underperforming Meta ads...", file=sys.stderr)
        _run("meta_ads_api.py", "bulk_optimize", client=client, changes=json.dumps(meta_changes))

    log["steps"].append({
        "step": "optimizations",
        "meta_changes": len(meta_changes),
        "google_changes": len(google_changes),
    })

    # Step 7: Build weekly report
    print("Step 7: Generating weekly report...", file=sys.stderr)
    report_result, _ = _run("report_builder.py", "weekly",
                              client=client, type="weekly",
                              date=datetime.now().strftime("%Y-%m-%d"))
    report_path = report_result.get("path") if isinstance(report_result, dict) else None
    log["steps"].append({"step": "report_generated", "path": report_path})

    # Step 8: Send report to client
    if report_path:
        print("Step 8: Sending report to client...", file=sys.stderr)
        send_result, sent = _run("email_sender.py", "send",
                                  client=client, report_type="weekly",
                                  report_path=report_path)
        log["steps"].append({"step": "report_sent", "success": sent})
    else:
        log["steps"].append({"step": "report_sent", "success": False, "reason": "No report path"})

    # Step 9: Log to Google Sheets
    print("Step 9: Logging to Google Sheets...", file=sys.stderr)
    weekly_data = {
        "date": datetime.now().strftime("%Y-W%V"),
        "spend": {
            "meta": sum(float(r.get("spend", 0)) for r in (meta_perf if isinstance(meta_perf, list) else [])),
            "google": sum(float(r.get("spend", 0)) for r in (google_perf if isinstance(google_perf, list) else [])),
        },
        "next_week_focus": [
            "Review optimization impact",
            f"Replace {len(underperformers)} paused creatives",
            "Check search terms for negatives",
        ],
    }
    _run("sheets_manager.py", "weekly_update", client=client, data=json.dumps(weekly_data))
    log["steps"].append({"step": "sheets_logged", "status": "complete"})

    end_time = datetime.now()
    duration = (end_time - start_time).seconds

    log["completed"] = end_time.isoformat()
    log["duration_seconds"] = duration
    log["status"] = "COMPLETE"

    log_path = OUTPUT_DIR / f"cycle_log_{client}_{datetime.now().strftime('%Y-%m-%d')}.json"
    with open(log_path, "w") as f:
        json.dump(log, f, indent=2)

    print(json.dumps({
        "status": "COMPLETE",
        "client": client,
        "duration_seconds": duration,
        "optimizations": {"meta": len(meta_changes), "google": len(google_changes)},
        "report_path": report_path,
        "log_path": str(log_path),
    }, indent=2))


def run_all_clients(day="monday"):
    """Run optimization cycle for all configured clients."""
    clients = _load_clients()
    if not clients:
        print(json.dumps({"error": "No clients found in config/clients.json"}))
        sys.exit(1)

    results = {}
    for client_name in clients:
        print(f"\nProcessing: {client_name}", file=sys.stderr)
        try:
            run_client_cycle(client_name)
            results[client_name] = "complete"
        except Exception as e:
            results[client_name] = f"error: {str(e)}"

    print(json.dumps({"status": "all_complete", "results": results}, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Weekly optimization orchestrator")
    parser.add_argument("--action", required=True)
    parser.add_argument("--client", default=None)
    parser.add_argument("--day", default="monday")
    args = parser.parse_args()

    if args.action == "run_client":
        if not args.client:
            print(json.dumps({"error": "--client required"}))
            sys.exit(1)
        run_client_cycle(args.client)
    elif args.action == "run_all_clients":
        run_all_clients(args.day)
    else:
        print(json.dumps({"error": f"Unknown action: {args.action}"}))
        sys.exit(1)


if __name__ == "__main__":
    main()
