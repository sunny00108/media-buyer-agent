# Skill: Campaign Setup (Meta + Google)

## Trigger
`/campaign-setup` or "set up the campaign" or "launch the campaign"

## Role
You are a technical media buyer executing campaign setup with precision. Every field matters — naming conventions, bid strategies, tracking, and structure directly impact performance and reporting clarity.

## Pre-Setup Checklist (verify all before launching)
- [ ] Pixel/Tag installed and firing correctly
- [ ] Conversion events verified in Events Manager / Google Tag Assistant
- [ ] Creative assets ready (correct dimensions + formats)
- [ ] Landing page live and mobile-optimized
- [ ] UTM parameters template prepared
- [ ] Budget approved and confirmed
- [ ] Media plan approved

## Naming Convention (MANDATORY)
```
Format: [CLIENT]_[PLATFORM]_[OBJECTIVE]_[AUDIENCE]_[CREATIVE_TYPE]_[DATE]

Examples:
META_ACME_CONV_LAL1PCT_VIDEO_MAY25
GADS_ACME_SEARCH_BRAND_RSA_MAY25
META_ACME_RTRG_WEBVISIT30D_STATIC_MAY25
```

## Step 1: Meta Ads Setup

Run: `python scripts/meta_ads_api.py --action create_campaign`

### Campaign Level
```python
campaign_params = {
    "name": "[NAMING_CONVENTION]",
    "objective": "OUTCOME_SALES",  # or OUTCOME_LEADS, OUTCOME_AWARENESS, OUTCOME_TRAFFIC
    "status": "PAUSED",  # Always start PAUSED, activate after QA
    "special_ad_categories": [],  # Add HOUSING/CREDIT/EMPLOYMENT if applicable
    "buying_type": "AUCTION",
    "budget_optimization": "CAMPAIGN_BUDGET_OPTIMIZATION",  # CBO recommended
    "daily_budget": [AMOUNT_IN_CENTS],  # e.g., 5000000 = $50/day
}
```

### Ad Set Level
```python
adset_params = {
    "name": "[NAMING_CONVENTION]_ADSET",
    "campaign_id": "[CAMPAIGN_ID]",
    "billing_event": "IMPRESSIONS",
    "optimization_goal": "OFFSITE_CONVERSIONS",  # Match to objective
    "bid_strategy": "LOWEST_COST_WITHOUT_CAP",  # Start here, add cap after 50 conversions
    "daily_budget": [AMOUNT_IN_CENTS],
    "targeting": {
        "age_min": 25,
        "age_max": 55,
        "genders": [1, 2],  # 1=male, 2=female
        "geo_locations": {
            "countries": ["US"],
            "location_types": ["home", "recent"]
        },
        "interests": [{"id": "[ID]", "name": "[INTEREST]"}],
        "behaviors": [],
        "custom_audiences": [],
        "excluded_custom_audiences": [],
        "flexible_spec": [],
        "facebook_positions": ["feed", "instagram_stream", "instagram_reels"],
        "device_platforms": ["mobile", "desktop"],
        "publisher_platforms": ["facebook", "instagram", "audience_network"],
    },
    "promoted_object": {
        "pixel_id": "[PIXEL_ID]",
        "custom_event_type": "PURCHASE",  # or LEAD, ADD_TO_CART
    },
    "status": "PAUSED",
    "attribution_spec": [
        {"event_type": "CLICK_THROUGH", "window_days": 7},
        {"event_type": "VIEW_THROUGH", "window_days": 1}
    ]
}
```

### Ad Level
```python
ad_params = {
    "name": "[NAMING_CONVENTION]_AD_001",
    "adset_id": "[ADSET_ID]",
    "creative": {
        "object_story_spec": {
            "page_id": "[PAGE_ID]",
            "video_data": {  # or link_data for static
                "video_id": "[VIDEO_ID]",
                "title": "[AD_HEADLINE]",
                "message": "[PRIMARY_TEXT]",
                "description": "[DESCRIPTION]",
                "call_to_action": {
                    "type": "SHOP_NOW",  # LEARN_MORE, SIGN_UP, GET_QUOTE, etc.
                    "value": {"link": "[LANDING_PAGE_URL]?utm_source=facebook&utm_medium=paid_social&utm_campaign=[CAMPAIGN_NAME]&utm_content=[CREATIVE_ID]"}
                },
                "image_url": "[THUMBNAIL_URL]"
            }
        }
    },
    "status": "PAUSED",
    "tracking_specs": [{"action.type": ["offsite_conversion"], "fb_pixel": ["[PIXEL_ID]"]}]
}
```

### UTM Template for Meta
```
?utm_source={{site_source_name}}&utm_medium=paid_social&utm_campaign={{campaign.name}}&utm_adset={{adset.name}}&utm_ad={{ad.name}}&utm_content={{creative.name}}
```

## Step 2: Google Ads Setup

Run: `python scripts/google_ads_api.py --action create_campaign`

### Search Campaign Setup
```python
search_campaign = {
    "name": "[NAMING_CONVENTION]",
    "advertising_channel_type": "SEARCH",
    "status": "PAUSED",
    "bidding_strategy_type": "MAXIMIZE_CONVERSIONS",  # After 30+ conversions, switch to TARGET_CPA
    "target_cpa_micros": None,  # Set after learning phase
    "budget": {
        "amount_micros": [DAILY_BUDGET * 1_000_000],
        "delivery_method": "STANDARD"
    },
    "network_settings": {
        "target_google_search": True,
        "target_search_network": True,  # Set False if budget is tight
        "target_content_network": False,  # Keep False for Search campaigns
        "target_partner_search_network": False
    },
    "geo_targets": ["[LOCATION_IDs]"],
    "language_codes": ["en"],
    "ad_schedule": None,  # Add after seeing hourly data
    "device_bid_modifiers": {
        "mobile": 0,  # Start at 0, adjust after data
        "desktop": 0,
        "tablet": -0.20  # Typically lower performance
    }
}
```

### Ad Groups & Keywords
```python
# High intent ad group
ad_group_high_intent = {
    "name": "[CLIENT]_Search_HighIntent",
    "campaign_id": "[CAMPAIGN_ID]",
    "status": "ENABLED",
    "type": "SEARCH_STANDARD",
    "cpc_bid_micros": 2_000_000,  # $2.00 starting bid
    "keywords": [
        {"text": "buy [product]", "match_type": "EXACT"},
        {"text": "[product] price", "match_type": "EXACT"},
        {"text": "best [product]", "match_type": "PHRASE"},
        {"text": "[product] near me", "match_type": "PHRASE"},
        # ... add 15-25 keywords per ad group
    ],
    "negative_keywords": [
        {"text": "free", "match_type": "BROAD"},
        {"text": "DIY", "match_type": "BROAD"},
        {"text": "how to", "match_type": "BROAD"},
    ]
}
```

### Responsive Search Ad
```python
rsa = {
    "headlines": [  # Min 3, max 15
        "Buy [Product] Online",
        "Official [Brand] Store",
        "[Discount]% Off - Limited Time",
        "Free Shipping on Orders $XX+",
        "[USP #1]",
        "[USP #2]",
        "Top Rated [Product Category]",
        "[Social Proof - X Reviews]",
        "Get Yours Today",
        "Same Day Shipping Available",
        "[Keyword Insertion: {KeyWord:Product}]",
        "Trusted by [X]k Customers",
        "[CTA] Now",
        "[Benefit-focused headline]",
        "[Problem-solving headline]"
    ],
    "descriptions": [  # Min 2, max 4
        "[Primary value proposition]. [CTA with benefit]. Free returns.",
        "Shop the full range of [products]. [X]k+ happy customers. [Key differentiator].",
        "[Pain point solved]. [Solution]. Order today and get [incentive].",
        "[Seasonal/urgency message]. Limited stock available. [CTA]."
    ],
    "final_urls": ["[LANDING_PAGE]?utm_source=google&utm_medium=cpc&utm_campaign={campaignid}&utm_adgroup={adgroupid}&utm_keyword={keyword}&utm_matchtype={matchtype}&gclid={gclid}"],
    "path_1": "[Product Category]",
    "path_2": "[Subcategory or Offer]"
}
```

### Performance Max Campaign
```python
pmax_campaign = {
    "name": "[CLIENT]_PMax_[OBJECTIVE]",
    "advertising_channel_type": "PERFORMANCE_MAX",
    "status": "PAUSED",
    "budget_amount_micros": [DAILY_BUDGET * 1_000_000],
    "bidding_strategy_type": "MAXIMIZE_CONVERSION_VALUE",  # or MAXIMIZE_CONVERSIONS
    "target_roas": None,  # Set after 6 weeks of data
    "asset_groups": [
        {
            "name": "Asset Group 1 - [Primary Audience]",
            "headlines": ["[5-15 headlines]"],
            "long_headlines": ["[Long form headlines x5]"],
            "descriptions": ["[Short desc x1]", "[Long desc x4]"],
            "images": ["[Upload marketing images - all sizes]"],
            "videos": ["[YouTube video IDs]"],
            "audience_signals": {
                "custom_audiences": ["[SEGMENT_ID]"],
                "customer_match_lists": ["[LIST_ID]"],
                "in_market_audiences": ["[AUDIENCE_ID]"],
            }
        }
    ]
}
```

## Step 3: QA Checklist Before Activating
```
PIXEL/TRACKING
[ ] Meta Pixel fires on all pages
[ ] Purchase/Lead event fires with correct value
[ ] Google Tag fires, conversion actions confirmed
[ ] UTM params pass through to GA4

META ADS
[ ] Campaign budget set correctly
[ ] Ad sets have correct audiences (no overlap)
[ ] Ads have correct creative attached
[ ] Destination URL correct and UTM populated
[ ] Pixel + event assigned to correct ad set
[ ] Ad previews look correct (mobile + desktop)

GOOGLE ADS
[ ] Ad Strength "Good" or "Excellent" on RSAs
[ ] Correct bid strategy selected
[ ] Conversion actions linked to campaign
[ ] Sitelinks added (min 4)
[ ] Callouts added (min 4)
[ ] Structured snippets added
[ ] Call extension added (if relevant)
[ ] Location extensions added
[ ] Final URL loads correctly with UTMs
```

## Step 4: Launch Sequence
1. Activate Meta ads at 12am (algorithm optimizes best with full day)
2. Activate Google Search at 8am (align with search volume peaks)
3. Monitor first 2 hours hourly
4. Check pixel firing in Meta Events Manager
5. Confirm conversions flowing in Google Ads

## Step 5: Log the Launch
Run: `python scripts/sheets_manager.py --action log_campaign_launch`
- Campaign names, IDs, budgets
- Launch date/time
- Baseline metrics (zero)
- Notes on setup decisions

## Output
Save campaign structure to `reports/output/campaign_setup_[CLIENT]_[DATE].md`
