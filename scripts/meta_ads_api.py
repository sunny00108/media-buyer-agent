"""
Meta Marketing API wrapper for Media Buyer Agent.
Handles campaigns, ad sets, ads, reporting, and audience management.
"""

import os
import json
import argparse
import sys
from datetime import datetime, timedelta
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.campaign import Campaign
from facebook_business.adobjects.adset import AdSet
from facebook_business.adobjects.ad import Ad
from facebook_business.adobjects.adcreative import AdCreative
from facebook_business.adobjects.customaudience import CustomAudience
from facebook_business.adobjects.adsinsights import AdsInsights
from facebook_business.exceptions import FacebookRequestError
from dotenv import load_dotenv

load_dotenv()

APP_ID = os.environ["META_APP_ID"]
APP_SECRET = os.environ["META_APP_SECRET"]
ACCESS_TOKEN = os.environ["META_ACCESS_TOKEN"]
AD_ACCOUNT_ID = os.environ["META_AD_ACCOUNT_ID"]

FacebookAdsApi.init(APP_ID, APP_SECRET, ACCESS_TOKEN)
account = AdAccount(f"act_{AD_ACCOUNT_ID}")


def health_check():
    """Verify API connection is live."""
    try:
        info = account.api_get(fields=["name", "account_status"])
        status = info.get("account_status")
        status_map = {1: "ACTIVE", 2: "DISABLED", 3: "UNSETTLED", 7: "PENDING_RISK_REVIEW", 9: "IN_GRACE_PERIOD"}
        print(json.dumps({"status": "ok", "account": info.get("name"), "account_status": status_map.get(status, status)}))
    except FacebookRequestError as e:
        print(json.dumps({"status": "error", "message": str(e)}))
        sys.exit(1)


def account_status(client=None):
    """Get account health — billing, disapproved ads, active campaigns."""
    fields = ["name", "account_status", "amount_spent", "balance", "currency", "timezone_name"]
    info = account.api_get(fields=fields)

    # Check for disapproved ads
    ads = account.get_ads(fields=["name", "effective_status"], params={"effective_status": ["DISAPPROVED"]})
    disapproved = [{"id": a["id"], "name": a["name"]} for a in ads]

    print(json.dumps({
        "account": dict(info),
        "disapproved_ads": disapproved,
        "disapproved_count": len(disapproved)
    }, indent=2))


def create_campaign(params_json=None):
    """Create a campaign. Pass params as JSON string or load from stdin."""
    if params_json:
        params = json.loads(params_json)
    else:
        params = json.load(sys.stdin)

    campaign = account.create_campaign(fields=[], params={
        Campaign.Field.name: params["name"],
        Campaign.Field.objective: params.get("objective", "OUTCOME_SALES"),
        Campaign.Field.status: params.get("status", "PAUSED"),
        Campaign.Field.special_ad_categories: params.get("special_ad_categories", []),
        Campaign.Field.buying_type: params.get("buying_type", "AUCTION"),
    })
    print(json.dumps({"campaign_id": campaign["id"], "name": params["name"]}))


def create_adset(params_json=None):
    """Create an ad set under a campaign."""
    if params_json:
        params = json.loads(params_json)
    else:
        params = json.load(sys.stdin)

    adset = account.create_ad_set(fields=[], params=params)
    print(json.dumps({"adset_id": adset["id"], "name": params["name"]}))


def create_ad(params_json=None):
    """Create an ad under an ad set."""
    if params_json:
        params = json.loads(params_json)
    else:
        params = json.load(sys.stdin)

    ad = account.create_ad(fields=[], params=params)
    print(json.dumps({"ad_id": ad["id"], "name": params["name"]}))


def get_report(client=None, days=7, date_range=None, breakdown=None):
    """Pull campaign performance report."""
    end_date = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=int(days))).strftime("%Y-%m-%d")

    if date_range == "month_to_date":
        start_date = datetime.now().replace(day=1).strftime("%Y-%m-%d")

    fields = [
        AdsInsights.Field.campaign_name,
        AdsInsights.Field.adset_name,
        AdsInsights.Field.ad_name,
        AdsInsights.Field.spend,
        AdsInsights.Field.impressions,
        AdsInsights.Field.reach,
        AdsInsights.Field.frequency,
        AdsInsights.Field.clicks,
        AdsInsights.Field.ctr,
        AdsInsights.Field.cpc,
        AdsInsights.Field.cpm,
        AdsInsights.Field.actions,
        AdsInsights.Field.action_values,
        AdsInsights.Field.cost_per_action_type,
        AdsInsights.Field.purchase_roas,
        AdsInsights.Field.video_play_actions,
        AdsInsights.Field.video_p25_watched_actions,
        AdsInsights.Field.video_p50_watched_actions,
        AdsInsights.Field.video_p75_watched_actions,
        AdsInsights.Field.video_p100_watched_actions,
    ]

    params = {
        "time_range": {"since": start_date, "until": end_date},
        "level": "ad",
        "limit": 500,
    }

    if breakdown:
        params["breakdowns"] = breakdown.split(",")

    insights = account.get_insights(fields=fields, params=params)
    results = [dict(row) for row in insights]
    print(json.dumps(results, indent=2))


def get_spend(client=None, breakdown="daily", date_range="month_to_date"):
    """Get spend data for pacing analysis."""
    if date_range == "month_to_date":
        start_date = datetime.now().replace(day=1).strftime("%Y-%m-%d")
    else:
        days = int(date_range) if date_range.isdigit() else 7
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    end_date = datetime.now().strftime("%Y-%m-%d")

    fields = [AdsInsights.Field.spend, AdsInsights.Field.campaign_name]
    params = {
        "time_range": {"since": start_date, "until": end_date},
        "time_increment": 1 if breakdown == "daily" else 7,
        "level": "campaign",
        "limit": 500,
    }

    insights = account.get_insights(fields=fields, params=params)
    print(json.dumps([dict(r) for r in insights], indent=2))


def creative_performance(client=None, days=14, breakdown=None):
    """Pull creative-level performance with video metrics."""
    get_report(client=client, days=days, breakdown=breakdown)


def update_budget(campaign_id, daily_budget, reason=""):
    """Update campaign daily budget."""
    campaign = Campaign(campaign_id)
    campaign.api_update(params={Campaign.Field.daily_budget: str(daily_budget)})
    print(json.dumps({"status": "updated", "campaign_id": campaign_id, "new_budget_cents": daily_budget, "reason": reason}))


def update_bid_strategy(adset_id, strategy, bid_amount=None):
    """Update ad set bid strategy."""
    params = {AdSet.Field.bid_strategy: strategy}
    if bid_amount:
        params[AdSet.Field.bid_amount] = str(bid_amount)

    adset = AdSet(adset_id)
    adset.api_update(params=params)
    print(json.dumps({"status": "updated", "adset_id": adset_id, "strategy": strategy}))


def update_exclusions(adset_id, exclude_audience_id):
    """Add exclusion audience to an ad set."""
    adset = AdSet(adset_id)
    current = adset.api_get(fields=[AdSet.Field.targeting])
    targeting = current.get("targeting", {})
    exclusions = targeting.get("excluded_custom_audiences", [])
    exclusions.append({"id": exclude_audience_id})
    targeting["excluded_custom_audiences"] = exclusions
    adset.api_update(params={AdSet.Field.targeting: targeting})
    print(json.dumps({"status": "updated", "adset_id": adset_id, "excluded": exclude_audience_id}))


def get_audience_size(targeting=None, location="US"):
    """Estimate audience size for targeting parameters."""
    if targeting:
        targeting_spec = json.loads(targeting)
    else:
        targeting_spec = {"geo_locations": {"countries": [location]}}

    result = account.get_reach_estimate(params={"targeting_spec": targeting_spec, "optimize_for": "OFFSITE_CONVERSIONS"})
    print(json.dumps({"estimate": result.get("estimate", {})}))


def check_audience_overlap(campaign_id):
    """Check for audience overlap between ad sets in a campaign."""
    campaign = Campaign(campaign_id)
    adsets = campaign.get_ad_sets(fields=[AdSet.Field.name, AdSet.Field.targeting])
    print(json.dumps({"adsets": [dict(a) for a in adsets], "note": "Review targeting manually for overlap"}))


def bulk_optimize(client, changes_json):
    """Execute bulk optimizations from a JSON plan."""
    if isinstance(changes_json, str):
        changes = json.loads(changes_json)
    else:
        changes = changes_json

    results = []
    for change in changes:
        action = change.get("action")
        try:
            if action == "update_budget":
                update_budget(change["campaign_id"], change["daily_budget"], change.get("reason", ""))
                results.append({"status": "success", "change": change})
            elif action == "update_bid_strategy":
                update_bid_strategy(change["adset_id"], change["strategy"], change.get("bid_amount"))
                results.append({"status": "success", "change": change})
            elif action == "pause_ad":
                ad = Ad(change["ad_id"])
                ad.api_update(params={Ad.Field.status: "PAUSED"})
                results.append({"status": "success", "change": change})
            elif action == "pause_adset":
                adset = AdSet(change["adset_id"])
                adset.api_update(params={AdSet.Field.status: "PAUSED"})
                results.append({"status": "success", "change": change})
        except FacebookRequestError as e:
            results.append({"status": "error", "change": change, "error": str(e)})

    print(json.dumps({"results": results}, indent=2))


def get_performance(client=None, days=7):
    """Alias for get_report for optimizer use."""
    get_report(client=client, days=days)


def main():
    parser = argparse.ArgumentParser(description="Meta Ads API wrapper")
    parser.add_argument("--action", required=True)
    parser.add_argument("--client", default=None)
    parser.add_argument("--days", default=7)
    parser.add_argument("--date_range", default=None)
    parser.add_argument("--breakdown", default=None)
    parser.add_argument("--campaign_id", default=None)
    parser.add_argument("--adset_id", default=None)
    parser.add_argument("--ad_id", default=None)
    parser.add_argument("--params", default=None)
    parser.add_argument("--changes", default=None)
    parser.add_argument("--daily_budget", default=None)
    parser.add_argument("--strategy", default=None)
    parser.add_argument("--bid_amount", default=None)
    parser.add_argument("--exclude_audience_id", default=None)
    parser.add_argument("--targeting", default=None)
    parser.add_argument("--location", default="US")
    parser.add_argument("--reason", default="")
    args = parser.parse_args()

    actions = {
        "health_check": health_check,
        "account_status": lambda: account_status(args.client),
        "create_campaign": lambda: create_campaign(args.params),
        "create_adset": lambda: create_adset(args.params),
        "create_ad": lambda: create_ad(args.params),
        "get_report": lambda: get_report(args.client, args.days, args.date_range, args.breakdown),
        "get_spend": lambda: get_spend(args.client, args.breakdown or "daily", args.date_range or "month_to_date"),
        "creative_performance": lambda: creative_performance(args.client, args.days, args.breakdown),
        "update_budget": lambda: update_budget(args.campaign_id, args.daily_budget, args.reason),
        "update_bid_strategy": lambda: update_bid_strategy(args.adset_id, args.strategy, args.bid_amount),
        "update_exclusions": lambda: update_exclusions(args.adset_id, args.exclude_audience_id),
        "get_audience_size": lambda: get_audience_size(args.targeting, args.location),
        "check_audience_overlap": lambda: check_audience_overlap(args.campaign_id),
        "bulk_optimize": lambda: bulk_optimize(args.client, args.changes),
        "get_performance": lambda: get_performance(args.client, args.days),
    }

    action_fn = actions.get(args.action)
    if not action_fn:
        print(json.dumps({"error": f"Unknown action: {args.action}"}))
        sys.exit(1)
    action_fn()


if __name__ == "__main__":
    main()
