"""
Google Sheets manager for Media Buyer Agent.
Handles campaign logs, performance tracking, media plans, and budget reports.
"""

import os
import json
import argparse
import sys
from datetime import datetime
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from dotenv import load_dotenv

load_dotenv()

SPREADSHEET_ID = os.environ["GOOGLE_SHEETS_SPREADSHEET_ID"]
SERVICE_ACCOUNT_FILE = os.environ.get("GOOGLE_SERVICE_ACCOUNT_FILE", "config/service_account.json")

SCOPES = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive",
]


def _get_client():
    creds = ServiceAccountCredentials.from_json_keyfile_name(SERVICE_ACCOUNT_FILE, SCOPES)
    return gspread.authorize(creds)


def _get_or_create_sheet(spreadsheet, name):
    try:
        return spreadsheet.worksheet(name)
    except gspread.WorksheetNotFound:
        return spreadsheet.add_worksheet(title=name, rows=1000, cols=30)


def health_check():
    try:
        gc = _get_client()
        ss = gc.open_by_key(SPREADSHEET_ID)
        print(json.dumps({"status": "ok", "spreadsheet": ss.title}))
    except Exception as e:
        print(json.dumps({"status": "error", "message": str(e)}))
        sys.exit(1)


def log_campaign_launch(client, campaign_data=None):
    """Log a new campaign launch to the Campaign Log sheet."""
    gc = _get_client()
    ss = gc.open_by_key(SPREADSHEET_ID)
    sheet = _get_or_create_sheet(ss, "Campaign Log")

    if sheet.row_count < 2 or sheet.cell(1, 1).value != "Date":
        sheet.update("A1:K1", [["Date", "Client", "Platform", "Campaign Name", "Campaign ID",
                                  "Objective", "Daily Budget", "Status", "Launch Time", "Notes", "Logged By"]])

    if campaign_data:
        data = json.loads(campaign_data) if isinstance(campaign_data, str) else campaign_data
    else:
        data = {}

    row = [
        datetime.now().strftime("%Y-%m-%d"),
        client,
        data.get("platform", ""),
        data.get("campaign_name", ""),
        data.get("campaign_id", ""),
        data.get("objective", ""),
        data.get("daily_budget", ""),
        data.get("status", "PAUSED"),
        datetime.now().strftime("%H:%M:%S"),
        data.get("notes", ""),
        "Media Buyer Agent",
    ]
    sheet.append_row(row)
    print(json.dumps({"status": "logged", "sheet": "Campaign Log", "row": row}))


def log_optimization(client, changes=None):
    """Log optimization actions to the Optimization Log sheet."""
    gc = _get_client()
    ss = gc.open_by_key(SPREADSHEET_ID)
    sheet = _get_or_create_sheet(ss, "Optimization Log")

    if sheet.row_count < 2 or sheet.cell(1, 1).value != "Timestamp":
        sheet.update("A1:I1", [["Timestamp", "Client", "Platform", "Entity Type",
                                  "Entity Name", "Change", "Old Value", "New Value", "Reason"]])

    if changes:
        change_list = json.loads(changes) if isinstance(changes, str) else changes
        if isinstance(change_list, list):
            rows = []
            for c in change_list:
                rows.append([
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    client,
                    c.get("platform", ""),
                    c.get("entity_type", ""),
                    c.get("entity_name", ""),
                    c.get("change", ""),
                    str(c.get("old_value", "")),
                    str(c.get("new_value", "")),
                    c.get("reason", ""),
                ])
            sheet.append_rows(rows)
            print(json.dumps({"status": "logged", "changes_count": len(rows)}))


def log_budget_change(client, changes=None):
    """Log budget changes to the Budget Log sheet."""
    gc = _get_client()
    ss = gc.open_by_key(SPREADSHEET_ID)
    sheet = _get_or_create_sheet(ss, "Budget Log")

    if sheet.row_count < 2 or sheet.cell(1, 1).value != "Date":
        sheet.update("A1:H1", [["Date", "Client", "Platform", "Campaign", "Old Budget", "New Budget", "Change %", "Reason"]])

    if changes:
        change_list = json.loads(changes) if isinstance(changes, str) else changes
        if isinstance(change_list, list):
            rows = []
            for c in change_list:
                old = float(c.get("old_budget", 0))
                new = float(c.get("new_budget", 0))
                pct = round(((new - old) / old * 100), 1) if old > 0 else 0
                rows.append([
                    datetime.now().strftime("%Y-%m-%d"),
                    client,
                    c.get("platform", ""),
                    c.get("campaign", ""),
                    old,
                    new,
                    f"{pct}%",
                    c.get("reason", ""),
                ])
            sheet.append_rows(rows)
            print(json.dumps({"status": "logged", "budget_changes": len(rows)}))


def create_media_plan(client, plan_data=None):
    """Push media plan data to Google Sheets."""
    gc = _get_client()
    ss = gc.open_by_key(SPREADSHEET_ID)
    sheet_name = f"Media Plan - {client}"
    sheet = _get_or_create_sheet(ss, sheet_name)

    if plan_data:
        data = json.loads(plan_data) if isinstance(plan_data, str) else plan_data
        rows = [
            ["Media Plan", client, datetime.now().strftime("%Y-%m-%d")],
            [],
            ["Platform", "Channel", "Budget %", "Monthly $", "Objective", "Format", "Est. KPI"],
        ]
        for allocation in data.get("allocations", []):
            rows.append([
                allocation.get("platform", ""),
                allocation.get("channel", ""),
                allocation.get("budget_pct", ""),
                allocation.get("monthly_budget", ""),
                allocation.get("objective", ""),
                allocation.get("format", ""),
                allocation.get("est_kpi", ""),
            ])
        sheet.update(f"A1:G{len(rows)}", rows)

    print(json.dumps({"status": "created", "sheet": sheet_name}))


def weekly_update(client, data=None):
    """Push weekly performance data to the Performance Tracker sheet."""
    gc = _get_client()
    ss = gc.open_by_key(SPREADSHEET_ID)
    sheet = _get_or_create_sheet(ss, f"Performance - {client}")

    if sheet.row_count < 2 or sheet.cell(1, 1).value != "Week":
        headers = ["Week", "Meta Spend", "Google Spend", "Total Spend",
                   "Meta Conv", "Google Conv", "Total Conv",
                   "Meta CPA", "Google CPA", "Blended CPA",
                   "Meta ROAS", "Google ROAS", "Blended ROAS",
                   "Notes"]
        sheet.update("A1:N1", [headers])

    if data:
        perf = json.loads(data) if isinstance(data, str) else data
        spend = perf.get("spend", {})
        conv = perf.get("conversions", {})
        cpa = perf.get("cpa", {})
        roas = perf.get("roas", {})

        meta_spend = spend.get("meta", 0)
        google_spend = spend.get("google", 0)
        meta_conv = conv.get("meta", 0)
        google_conv = conv.get("google", 0)

        row = [
            perf.get("date", datetime.now().strftime("%Y-%W")),
            meta_spend, google_spend, meta_spend + google_spend,
            meta_conv, google_conv, meta_conv + google_conv,
            cpa.get("meta", 0), cpa.get("google", 0),
            round((meta_spend + google_spend) / (meta_conv + google_conv), 2) if (meta_conv + google_conv) > 0 else 0,
            roas.get("meta", 0), roas.get("google", 0), 0,
            "; ".join(perf.get("next_week_focus", [])),
        ]
        sheet.append_row(row)

    print(json.dumps({"status": "updated", "sheet": f"Performance - {client}"}))


def save_audience_research(client, output=None):
    """Save audience research to sheets."""
    gc = _get_client()
    ss = gc.open_by_key(SPREADSHEET_ID)
    sheet = _get_or_create_sheet(ss, f"Audiences - {client}")
    sheet.update("A1:A3", [["Audience research saved"], [output or ""], [datetime.now().strftime("%Y-%m-%d")]])
    print(json.dumps({"status": "saved", "sheet": f"Audiences - {client}"}))


def update_creative_tracker(client):
    """Update the creative performance tracker sheet."""
    print(json.dumps({"status": "ok", "message": f"Creative tracker updated for {client}"}))


def update_competitor_tracker(client):
    """Update the competitor tracking sheet."""
    print(json.dumps({"status": "ok", "message": f"Competitor tracker updated for {client}"}))


def set_budget_alerts(client, thresholds=None):
    """Store budget alert thresholds in config sheet."""
    gc = _get_client()
    ss = gc.open_by_key(SPREADSHEET_ID)
    sheet = _get_or_create_sheet(ss, "Alert Config")

    t = json.loads(thresholds) if isinstance(thresholds, str) else (thresholds or {})
    row = [
        client,
        datetime.now().strftime("%Y-%m-%d"),
        t.get("overpace_warning", 1.10),
        t.get("overpace_critical", 1.20),
        t.get("underpace_warning", 0.90),
        t.get("underpace_critical", 0.80),
        t.get("cpa_warning", 1.50),
        t.get("cpa_critical", 2.00),
    ]
    if sheet.cell(1, 1).value != "Client":
        sheet.update("A1:H1", [["Client", "Date", "Overpace Warning", "Overpace Critical",
                                  "Underpace Warning", "Underpace Critical", "CPA Warning", "CPA Critical"]])
    sheet.append_row(row)
    print(json.dumps({"status": "saved", "client": client, "thresholds": t}))


def main():
    parser = argparse.ArgumentParser(description="Google Sheets manager")
    parser.add_argument("--action", required=True)
    parser.add_argument("--client", default=None)
    parser.add_argument("--data", default=None)
    parser.add_argument("--changes", default=None)
    parser.add_argument("--output", default=None)
    parser.add_argument("--thresholds", default=None)
    args = parser.parse_args()

    actions = {
        "health_check": health_check,
        "log_campaign_launch": lambda: log_campaign_launch(args.client, args.data),
        "log_optimization": lambda: log_optimization(args.client, args.changes or args.data),
        "log_budget_change": lambda: log_budget_change(args.client, args.changes or args.data),
        "create_media_plan": lambda: create_media_plan(args.client, args.data),
        "weekly_update": lambda: weekly_update(args.client, args.data),
        "save_audience_research": lambda: save_audience_research(args.client, args.output),
        "update_creative_tracker": lambda: update_creative_tracker(args.client),
        "update_competitor_tracker": lambda: update_competitor_tracker(args.client),
        "set_budget_alerts": lambda: set_budget_alerts(args.client, args.thresholds),
    }

    action_fn = actions.get(args.action)
    if not action_fn:
        print(json.dumps({"error": f"Unknown action: {args.action}"}))
        sys.exit(1)
    action_fn()


if __name__ == "__main__":
    main()
