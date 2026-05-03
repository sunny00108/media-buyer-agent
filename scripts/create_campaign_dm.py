"""
Creates the Testclaudecampaign_DM campaign on Meta.
- Objective: OUTCOME_ENGAGEMENT (DM/Conversations)
- Budget: INR 300/day
- Location: Mumbai
- Audiences: Commercial property + Renting + Small business interests
- Creatives: Reuses existing Static, Video, Carousel creative IDs
- Status: PAUSED (activate manually after QA)
"""

import os, json, sys
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.campaign import Campaign
from facebook_business.adobjects.adset import AdSet
from facebook_business.adobjects.ad import Ad
from facebook_business.exceptions import FacebookRequestError
from dotenv import load_dotenv

load_dotenv()

FacebookAdsApi.init(
    os.environ["META_APP_ID"],
    os.environ["META_APP_SECRET"],
    os.environ["META_ACCESS_TOKEN"]
)
account = AdAccount("act_" + os.environ["META_AD_ACCOUNT_ID"])

PAGE_ID = "193718700499925"

# Existing creative IDs (from account — reused as-is)
CREATIVES = {
    "Static_23012024": "120205510822290443",
    "Video_1":          "120205510809520443",
    "Carousel_1":       "120205759603140443",
}

# INR 300/day — Meta API uses smallest unit (paise = 1/100 INR)
DAILY_BUDGET_PAISE = 30000

# Interest IDs for shop-rental audience in Mumbai
INTERESTS = [
    {"id": "6003091806216", "name": "Commercial property"},
    {"id": "6003328429697", "name": "Renting"},
    {"id": "6002884511422", "name": "Small business"},
    {"id": "6003778400853", "name": "Retail"},
]

log = {"campaign": {}, "adset": {}, "ads": []}

# ── STEP 1: Campaign (already created) ───────────────────────────────────────
campaign_id = "120245078140480443"
log["campaign"] = {"id": campaign_id, "name": "Testclaudecampaign_DM", "status": "PAUSED", "note": "pre-existing"}
print(f"Using existing campaign: {campaign_id}")

# ── STEP 2: Ad Set ────────────────────────────────────────────────────────────
print("Creating ad set...")
try:
    adset = account.create_ad_set(fields=[], params={
        AdSet.Field.name: "Testclaudecampaign_DM_Mumbai_ShopRental",
        AdSet.Field.campaign_id: campaign_id,
        AdSet.Field.billing_event: "IMPRESSIONS",
        AdSet.Field.optimization_goal: "CONVERSATIONS",
        AdSet.Field.targeting: {
            "age_min": 25,
            "age_max": 55,
            "genders": [1, 2],
            "geo_locations": {
                "cities": [{"key": "2295424"}],  # Mumbai
                "location_types": ["home", "recent"],
            },
            "flexible_spec": [{"interests": INTERESTS}],
            "publisher_platforms": ["facebook", "instagram"],
            "facebook_positions": ["feed", "story", "facebook_reels"],
            "instagram_positions": ["stream", "story", "reels"],
            "device_platforms": ["mobile", "desktop"],
        },
        AdSet.Field.promoted_object: {
            "page_id": PAGE_ID,
        },
        AdSet.Field.status: "PAUSED",
    })
    adset_id = adset["id"]
    log["adset"] = {
        "id": adset_id,
        "name": "Testclaudecampaign_DM_Mumbai_ShopRental",
        "daily_budget_inr": 300,
        "location": "Mumbai",
        "status": "PAUSED",
    }
    print(f"  Ad set created: {adset_id}")
except FacebookRequestError as e:
    print(f"  ERROR creating ad set: {e}")
    sys.exit(1)

# ── STEP 3: Ads (one per creative) ───────────────────────────────────────────
print("Creating ads...")
for creative_name, creative_id in CREATIVES.items():
    try:
        ad = account.create_ad(fields=[], params={
            Ad.Field.name: f"Testclaudecampaign_DM_{creative_name}",
            Ad.Field.adset_id: adset_id,
            Ad.Field.creative: {"creative_id": creative_id},
            Ad.Field.status: "PAUSED",
        })
        log["ads"].append({
            "id": ad["id"],
            "name": f"Testclaudecampaign_DM_{creative_name}",
            "creative_id": creative_id,
            "status": "PAUSED",
        })
        print(f"  Ad created: {ad['id']} ({creative_name})")
    except FacebookRequestError as e:
        print(f"  ERROR creating ad {creative_name}: {e}")
        log["ads"].append({"name": creative_name, "error": str(e)})

# ── OUTPUT ────────────────────────────────────────────────────────────────────
print("\n=== CAMPAIGN SETUP COMPLETE ===")
print(json.dumps(log, indent=2))
