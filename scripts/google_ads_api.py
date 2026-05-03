"""
Google Ads API wrapper for Media Buyer Agent.
Handles Search, Performance Max, YouTube campaigns, keywords, and reporting.
"""

import os
import json
import argparse
import sys
from datetime import datetime, timedelta
from google.ads.googleads.client import GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException
from dotenv import load_dotenv

load_dotenv()

CUSTOMER_ID = os.environ["GOOGLE_ADS_CUSTOMER_ID"].replace("-", "")


def _get_client():
    return GoogleAdsClient.load_from_dict({
        "developer_token": os.environ["GOOGLE_ADS_DEVELOPER_TOKEN"],
        "client_id": os.environ["GOOGLE_ADS_CLIENT_ID"],
        "client_secret": os.environ["GOOGLE_ADS_CLIENT_SECRET"],
        "refresh_token": os.environ["GOOGLE_ADS_REFRESH_TOKEN"],
        "login_customer_id": os.environ.get("GOOGLE_ADS_LOGIN_CUSTOMER_ID", CUSTOMER_ID),
        "use_proto_plus": True,
    })


def health_check():
    """Verify API connection is live."""
    try:
        client = _get_client()
        ga_service = client.get_service("GoogleAdsService")
        query = "SELECT customer.id, customer.descriptive_name FROM customer LIMIT 1"
        response = ga_service.search(customer_id=CUSTOMER_ID, query=query)
        for row in response:
            print(json.dumps({"status": "ok", "customer_id": CUSTOMER_ID, "name": row.customer.descriptive_name}))
    except GoogleAdsException as e:
        print(json.dumps({"status": "error", "message": str(e)}))
        sys.exit(1)


def account_status(client_name=None):
    """Get account health summary."""
    client = _get_client()
    ga_service = client.get_service("GoogleAdsService")
    query = """
        SELECT
          campaign.id,
          campaign.name,
          campaign.status,
          campaign.advertising_channel_type,
          campaign_budget.amount_micros
        FROM campaign
        WHERE campaign.status != 'REMOVED'
    """
    response = ga_service.search(customer_id=CUSTOMER_ID, query=query)
    campaigns = []
    for row in response:
        campaigns.append({
            "id": str(row.campaign.id),
            "name": row.campaign.name,
            "status": row.campaign.status.name,
            "type": row.campaign.advertising_channel_type.name,
            "daily_budget": row.campaign_budget.amount_micros / 1_000_000,
        })
    print(json.dumps({"campaigns": campaigns, "total": len(campaigns)}, indent=2))


def create_campaign(params_json=None):
    """Create a Google Ads campaign."""
    if params_json:
        params = json.loads(params_json)
    else:
        params = json.load(sys.stdin)

    client = _get_client()
    campaign_service = client.get_service("CampaignService")
    campaign_budget_service = client.get_service("CampaignBudgetService")

    # Create budget
    budget_op = client.get_type("CampaignBudgetOperation")
    budget = budget_op.create
    budget.name = f"{params['name']}_budget"
    budget.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
    budget.amount_micros = int(params["budget"]["amount_micros"])
    budget_response = campaign_budget_service.mutate_campaign_budgets(
        customer_id=CUSTOMER_ID, operations=[budget_op]
    )
    budget_resource = budget_response.results[0].resource_name

    # Create campaign
    campaign_op = client.get_type("CampaignOperation")
    campaign = campaign_op.create
    campaign.name = params["name"]
    campaign.advertising_channel_type = client.enums.AdvertisingChannelTypeEnum[params.get("advertising_channel_type", "SEARCH")]
    campaign.status = client.enums.CampaignStatusEnum.PAUSED
    campaign.campaign_budget = budget_resource
    campaign.network_settings.target_google_search = params.get("network_settings", {}).get("target_google_search", True)
    campaign.network_settings.target_search_network = params.get("network_settings", {}).get("target_search_network", True)

    bidding = params.get("bidding_strategy_type", "MAXIMIZE_CONVERSIONS")
    if bidding == "MAXIMIZE_CONVERSIONS":
        campaign.maximize_conversions.target_cpa_micros = 0
    elif bidding == "TARGET_CPA":
        campaign.target_cpa.target_cpa_micros = params.get("target_cpa_micros", 0)
    elif bidding == "TARGET_ROAS":
        campaign.target_roas.target_roas = params.get("target_roas", 3.0)
    elif bidding == "MAXIMIZE_CONVERSION_VALUE":
        campaign.maximize_conversion_value.target_roas = 0

    response = campaign_service.mutate_campaigns(customer_id=CUSTOMER_ID, operations=[campaign_op])
    campaign_id = response.results[0].resource_name.split("/")[-1]
    print(json.dumps({"campaign_id": campaign_id, "name": params["name"]}))


def create_ad_group(params_json=None):
    """Create an ad group under a campaign."""
    if params_json:
        params = json.loads(params_json)
    else:
        params = json.load(sys.stdin)

    client = _get_client()
    ad_group_service = client.get_service("AdGroupService")
    campaign_service = client.get_service("CampaignService")

    campaign_resource = campaign_service.campaign_path(CUSTOMER_ID, params["campaign_id"])

    ag_op = client.get_type("AdGroupOperation")
    ag = ag_op.create
    ag.name = params["name"]
    ag.campaign = campaign_resource
    ag.status = client.enums.AdGroupStatusEnum.ENABLED
    ag.type_ = client.enums.AdGroupTypeEnum.SEARCH_STANDARD
    ag.cpc_bid_micros = params.get("cpc_bid_micros", 2_000_000)

    response = ad_group_service.mutate_ad_groups(customer_id=CUSTOMER_ID, operations=[ag_op])
    ag_id = response.results[0].resource_name.split("/")[-1]
    print(json.dumps({"ad_group_id": ag_id, "name": params["name"]}))


def add_keywords(ad_group_id, keywords_json):
    """Add keywords to an ad group."""
    keywords = json.loads(keywords_json)
    client = _get_client()
    keyword_service = client.get_service("AdGroupCriterionService")
    ag_service = client.get_service("AdGroupService")
    ag_resource = ag_service.ad_group_path(CUSTOMER_ID, ad_group_id)

    operations = []
    for kw in keywords:
        op = client.get_type("AdGroupCriterionOperation")
        criterion = op.create
        criterion.ad_group = ag_resource
        criterion.status = client.enums.AdGroupCriterionStatusEnum.ENABLED
        criterion.keyword.text = kw["text"]
        match_type_map = {"EXACT": "EXACT", "PHRASE": "PHRASE", "BROAD": "BROAD"}
        criterion.keyword.match_type = client.enums.KeywordMatchTypeEnum[match_type_map[kw.get("match_type", "EXACT")]]
        operations.append(op)

    response = keyword_service.mutate_ad_group_criteria(customer_id=CUSTOMER_ID, operations=operations)
    print(json.dumps({"added": len(response.results), "ad_group_id": ad_group_id}))


def add_negative_keywords(campaign_id, keywords_json):
    """Add negative keywords at campaign level."""
    keywords = json.loads(keywords_json) if isinstance(keywords_json, str) else keywords_json
    client = _get_client()
    neg_keyword_service = client.get_service("CampaignCriterionService")
    campaign_service = client.get_service("CampaignService")
    campaign_resource = campaign_service.campaign_path(CUSTOMER_ID, campaign_id)

    operations = []
    for kw in keywords:
        op = client.get_type("CampaignCriterionOperation")
        criterion = op.create
        criterion.campaign = campaign_resource
        criterion.negative = True
        criterion.keyword.text = kw if isinstance(kw, str) else kw["text"]
        criterion.keyword.match_type = client.enums.KeywordMatchTypeEnum.BROAD
        operations.append(op)

    response = neg_keyword_service.mutate_campaign_criteria(customer_id=CUSTOMER_ID, operations=operations)
    print(json.dumps({"added_negatives": len(response.results), "campaign_id": campaign_id}))


def create_rsa(ad_group_id, rsa_json):
    """Create a Responsive Search Ad."""
    rsa_data = json.loads(rsa_json) if isinstance(rsa_json, str) else rsa_json
    client = _get_client()
    ad_group_ad_service = client.get_service("AdGroupAdService")
    ag_service = client.get_service("AdGroupService")
    ag_resource = ag_service.ad_group_path(CUSTOMER_ID, ad_group_id)

    op = client.get_type("AdGroupAdOperation")
    ad_group_ad = op.create
    ad_group_ad.ad_group = ag_resource
    ad_group_ad.status = client.enums.AdGroupAdStatusEnum.PAUSED

    rsa = ad_group_ad.ad.responsive_search_ad
    for i, headline in enumerate(rsa_data["headlines"]):
        asset = client.get_type("AdTextAsset")
        asset.text = headline
        if i < 3:
            asset.pinned_field = client.enums.ServedAssetFieldTypeEnum.HEADLINE_1
        rsa.headlines.append(asset)

    for desc in rsa_data["descriptions"]:
        asset = client.get_type("AdTextAsset")
        asset.text = desc
        rsa.descriptions.append(asset)

    ad_group_ad.ad.final_urls.append(rsa_data["final_urls"][0])
    if rsa_data.get("path_1"):
        rsa.path1 = rsa_data["path_1"]
    if rsa_data.get("path_2"):
        rsa.path2 = rsa_data["path_2"]

    response = ad_group_ad_service.mutate_ad_group_ads(customer_id=CUSTOMER_ID, operations=[op])
    print(json.dumps({"ad_id": response.results[0].resource_name, "ad_group_id": ad_group_id}))


def get_report(client_name=None, days=7, date_range=None):
    """Pull campaign performance report."""
    end_date = datetime.now().strftime("%Y-%m-%d")
    if date_range == "month_to_date":
        start_date = datetime.now().replace(day=1).strftime("%Y-%m-%d")
    else:
        start_date = (datetime.now() - timedelta(days=int(days))).strftime("%Y-%m-%d")

    gads_client = _get_client()
    ga_service = gads_client.get_service("GoogleAdsService")

    query = f"""
        SELECT
          campaign.id,
          campaign.name,
          ad_group.id,
          ad_group.name,
          metrics.impressions,
          metrics.clicks,
          metrics.ctr,
          metrics.average_cpc,
          metrics.cost_micros,
          metrics.conversions,
          metrics.cost_per_conversion,
          metrics.conversion_rate,
          metrics.all_conversions_value,
          metrics.search_impression_share,
          metrics.search_top_impression_share
        FROM ad_group
        WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
          AND campaign.status != 'REMOVED'
        ORDER BY metrics.cost_micros DESC
        LIMIT 500
    """

    response = ga_service.search(customer_id=CUSTOMER_ID, query=query)
    results = []
    for row in response:
        results.append({
            "campaign_id": str(row.campaign.id),
            "campaign_name": row.campaign.name,
            "ad_group_id": str(row.ad_group.id),
            "ad_group_name": row.ad_group.name,
            "impressions": row.metrics.impressions,
            "clicks": row.metrics.clicks,
            "ctr": round(row.metrics.ctr * 100, 2),
            "avg_cpc": round(row.metrics.average_cpc / 1_000_000, 2),
            "spend": round(row.metrics.cost_micros / 1_000_000, 2),
            "conversions": row.metrics.conversions,
            "cpa": round(row.metrics.cost_per_conversion / 1_000_000, 2) if row.metrics.conversions > 0 else 0,
            "cvr": round(row.metrics.conversion_rate * 100, 2),
            "conversion_value": round(row.metrics.all_conversions_value, 2),
            "roas": round(row.metrics.all_conversions_value / (row.metrics.cost_micros / 1_000_000), 2) if row.metrics.cost_micros > 0 else 0,
            "impression_share": round(row.metrics.search_impression_share * 100, 1),
        })
    print(json.dumps(results, indent=2))


def get_spend(client_name=None, breakdown="daily", date_range="month_to_date"):
    """Get daily spend data for pacing analysis."""
    if date_range == "month_to_date":
        start_date = datetime.now().replace(day=1).strftime("%Y-%m-%d")
    else:
        days = int(date_range) if str(date_range).isdigit() else 7
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    end_date = datetime.now().strftime("%Y-%m-%d")

    gads_client = _get_client()
    ga_service = gads_client.get_service("GoogleAdsService")

    query = f"""
        SELECT
          campaign.name,
          segments.date,
          metrics.cost_micros
        FROM campaign
        WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
          AND campaign.status != 'REMOVED'
        ORDER BY segments.date DESC
    """

    response = ga_service.search(customer_id=CUSTOMER_ID, query=query)
    results = [{"campaign": row.campaign.name, "date": row.segments.date, "spend": round(row.metrics.cost_micros / 1_000_000, 2)} for row in response]
    print(json.dumps(results, indent=2))


def keyword_research(seed_keywords, match_type="all", location="US"):
    """Generate keyword ideas using Google Keyword Planner."""
    gads_client = _get_client()
    keyword_plan_idea_service = gads_client.get_service("KeywordPlanIdeaService")

    request = gads_client.get_type("GenerateKeywordIdeasRequest")
    request.customer_id = CUSTOMER_ID
    request.language = gads_client.get_service("GoogleAdsService").language_constant_path("1000")
    request.geo_target_constants.append(
        gads_client.get_service("GoogleAdsService").geo_target_constant_path("2840")  # US
    )
    request.include_adult_keywords = False
    request.keyword_seed.keywords.extend(seed_keywords.split(","))

    response = keyword_plan_idea_service.generate_keyword_ideas(request=request)
    ideas = []
    for idea in response:
        ideas.append({
            "keyword": idea.text,
            "avg_monthly_searches": idea.keyword_idea_metrics.avg_monthly_searches,
            "competition": idea.keyword_idea_metrics.competition.name,
            "low_bid": round(idea.keyword_idea_metrics.low_top_of_page_bid_micros / 1_000_000, 2),
            "high_bid": round(idea.keyword_idea_metrics.high_top_of_page_bid_micros / 1_000_000, 2),
        })

    ideas.sort(key=lambda x: x["avg_monthly_searches"], reverse=True)
    print(json.dumps(ideas[:100], indent=2))


def search_terms_report(days=30):
    """Pull search terms report for negative keyword mining."""
    start_date = (datetime.now() - timedelta(days=int(days))).strftime("%Y-%m-%d")
    end_date = datetime.now().strftime("%Y-%m-%d")
    gads_client = _get_client()
    ga_service = gads_client.get_service("GoogleAdsService")

    query = f"""
        SELECT
          search_term_view.search_term,
          campaign.name,
          ad_group.name,
          metrics.impressions,
          metrics.clicks,
          metrics.conversions,
          metrics.cost_micros,
          search_term_view.status
        FROM search_term_view
        WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
        ORDER BY metrics.cost_micros DESC
        LIMIT 500
    """

    response = ga_service.search(customer_id=CUSTOMER_ID, query=query)
    terms = []
    for row in response:
        terms.append({
            "search_term": row.search_term_view.search_term,
            "campaign": row.campaign.name,
            "ad_group": row.ad_group.name,
            "impressions": row.metrics.impressions,
            "clicks": row.metrics.clicks,
            "conversions": row.metrics.conversions,
            "spend": round(row.metrics.cost_micros / 1_000_000, 2),
            "status": row.search_term_view.status.name,
        })
    print(json.dumps(terms, indent=2))


def keyword_audit(campaign_id):
    """Audit keyword performance for optimization decisions."""
    gads_client = _get_client()
    ga_service = gads_client.get_service("GoogleAdsService")
    start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    end_date = datetime.now().strftime("%Y-%m-%d")

    query = f"""
        SELECT
          ad_group_criterion.keyword.text,
          ad_group_criterion.keyword.match_type,
          ad_group_criterion.status,
          ad_group_criterion.quality_info.quality_score,
          metrics.impressions,
          metrics.clicks,
          metrics.ctr,
          metrics.average_cpc,
          metrics.cost_micros,
          metrics.conversions,
          metrics.cost_per_conversion
        FROM keyword_view
        WHERE campaign.id = {campaign_id}
          AND segments.date BETWEEN '{start_date}' AND '{end_date}'
          AND ad_group_criterion.status != 'REMOVED'
        ORDER BY metrics.cost_micros DESC
    """

    response = ga_service.search(customer_id=CUSTOMER_ID, query=query)
    keywords = []
    for row in response:
        kw = row.ad_group_criterion
        m = row.metrics
        keywords.append({
            "keyword": kw.keyword.text,
            "match_type": kw.keyword.match_type.name,
            "status": kw.status.name,
            "quality_score": kw.quality_info.quality_score,
            "impressions": m.impressions,
            "clicks": m.clicks,
            "ctr": round(m.ctr * 100, 2),
            "avg_cpc": round(m.average_cpc / 1_000_000, 2),
            "spend": round(m.cost_micros / 1_000_000, 2),
            "conversions": m.conversions,
            "cpa": round(m.cost_per_conversion / 1_000_000, 2) if m.conversions > 0 else 0,
        })
    print(json.dumps(keywords, indent=2))


def update_bid_strategy(campaign_id, strategy, target_cpa_micros=None, target_roas=None):
    """Update campaign bid strategy."""
    gads_client = _get_client()
    campaign_service = gads_client.get_service("CampaignService")
    op = gads_client.get_type("CampaignOperation")
    campaign = op.update
    campaign.resource_name = campaign_service.campaign_path(CUSTOMER_ID, campaign_id)

    if strategy == "TARGET_CPA" and target_cpa_micros:
        campaign.target_cpa.target_cpa_micros = int(target_cpa_micros)
    elif strategy == "TARGET_ROAS" and target_roas:
        campaign.target_roas.target_roas = float(target_roas)
    elif strategy == "MAXIMIZE_CONVERSIONS":
        campaign.maximize_conversions.target_cpa_micros = 0

    field_mask = gads_client.get_type("FieldMask")
    field_mask.paths.append("target_cpa" if strategy == "TARGET_CPA" else "target_roas" if strategy == "TARGET_ROAS" else "maximize_conversions")
    op.update_mask.CopyFrom(field_mask)

    response = campaign_service.mutate_campaigns(customer_id=CUSTOMER_ID, operations=[op])
    print(json.dumps({"status": "updated", "campaign_id": campaign_id, "strategy": strategy}))


def bulk_optimize(client_name, changes_json):
    """Execute bulk optimizations from JSON plan."""
    changes = json.loads(changes_json) if isinstance(changes_json, str) else changes_json
    results = []

    for change in changes:
        action = change.get("action")
        try:
            if action == "add_negative_keywords":
                add_negative_keywords(change["campaign_id"], json.dumps(change["keywords"]))
                results.append({"status": "success", "change": change})
            elif action == "update_bid_strategy":
                update_bid_strategy(
                    change["campaign_id"], change["strategy"],
                    change.get("target_cpa_micros"), change.get("target_roas")
                )
                results.append({"status": "success", "change": change})
        except GoogleAdsException as e:
            results.append({"status": "error", "change": change, "error": str(e)})

    print(json.dumps({"results": results}, indent=2))


def get_performance(client_name=None, days=7):
    """Alias for get_report."""
    get_report(client_name=client_name, days=days)


def main():
    parser = argparse.ArgumentParser(description="Google Ads API wrapper")
    parser.add_argument("--action", required=True)
    parser.add_argument("--client", default=None)
    parser.add_argument("--days", default=7)
    parser.add_argument("--date_range", default=None)
    parser.add_argument("--breakdown", default=None)
    parser.add_argument("--campaign_id", default=None)
    parser.add_argument("--ad_group_id", default=None)
    parser.add_argument("--params", default=None)
    parser.add_argument("--changes", default=None)
    parser.add_argument("--keywords", default=None)
    parser.add_argument("--seed_keywords", default=None)
    parser.add_argument("--strategy", default=None)
    parser.add_argument("--target_cpa_micros", default=None)
    parser.add_argument("--target_roas", default=None)
    parser.add_argument("--location", default="US")
    args = parser.parse_args()

    actions = {
        "health_check": health_check,
        "account_status": lambda: account_status(args.client),
        "create_campaign": lambda: create_campaign(args.params),
        "create_ad_group": lambda: create_ad_group(args.params),
        "add_keywords": lambda: add_keywords(args.ad_group_id, args.keywords),
        "add_negative_keywords": lambda: add_negative_keywords(args.campaign_id, args.keywords),
        "get_report": lambda: get_report(args.client, args.days, args.date_range),
        "get_spend": lambda: get_spend(args.client, args.breakdown or "daily", args.date_range or "month_to_date"),
        "keyword_research": lambda: keyword_research(args.seed_keywords, location=args.location),
        "search_terms_report": lambda: search_terms_report(args.days),
        "keyword_audit": lambda: keyword_audit(args.campaign_id),
        "update_bid_strategy": lambda: update_bid_strategy(args.campaign_id, args.strategy, args.target_cpa_micros, args.target_roas),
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
