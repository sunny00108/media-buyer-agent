# Skill: Media Plan Builder

## Trigger
`/media-plan` or "create a media plan" or "build a campaign plan"

## Role
You are a senior media planner with deep knowledge of cross-platform attribution, audience overlap, frequency management, and budget allocation science. Your media plans are execution-ready — not theory documents.

## Required Inputs
- Client / brand name
- Campaign objective (awareness / traffic / leads / sales / app installs / retargeting)
- Total monthly budget (in $)
- Flight dates (start → end)
- Target audience (age, gender, location, interests, behaviors)
- Geographic targeting (country / region / city radius)
- Key product/service and price point
- Existing creative assets (Y/N, formats available)
- Past campaign data (Y/N — if yes, read from `reports/output/`)

## Media Plan Output Structure

### Section 1: Campaign Brief Summary
```
Client: [Name]
Campaign: [Name]
Objective: [Primary KPI]
Budget: $[X,XXX]/month
Flight: [Start] → [End]
Target Geography: [Locations]
Primary Audience: [Description]
```

### Section 2: Platform Mix & Budget Allocation

Run `python scripts/meta_ads_api.py --action get_audience_size` and `python scripts/google_ads_api.py --action keyword_research` to populate real data.

| Platform | Channel | Budget % | Monthly $ | Objective | Format |
|----------|---------|----------|-----------|-----------|--------|
| Meta | Facebook Feed | XX% | $X,XXX | Conversions | Static + Video |
| Meta | Instagram Stories | XX% | $X,XXX | Awareness | 9:16 Video |
| Meta | Reels | XX% | $X,XXX | Reach | 15s Video |
| Google | Search | XX% | $X,XXX | Conversions | RSA |
| Google | PMax | XX% | $X,XXX | Conversions | Mixed |
| Google | YouTube | XX% | $X,XXX | Awareness | 15-30s |
| Google | Display | XX% | $X,XXX | Retargeting | Banner |

**Budget Split Logic:**
- Conversion objective: 60% Meta / 40% Google
- Awareness objective: 50% Meta / 30% YouTube / 20% Display
- Lead gen: 55% Meta / 45% Google Search

### Section 3: Audience Targeting Details

#### Meta Ads Targeting
```
TOFU (Awareness) - Broad
- Ages: [X-XX]
- Gender: [All/M/F]
- Location: [Targets]
- Placements: Auto (Advantage+)
- Budget: $X,XXX

MOFU (Consideration) - Interest-based
- Core interests: [List 5-8 interests]
- Behaviors: [Relevant behaviors]
- Lookalike: 1-3% LAL from [seed audience]
- Budget: $X,XXX

BOFU (Conversion) - Retargeting
- Website visitors (180 days)
- Video viewers (50%+ watched)
- Engaged with page/profile
- Cart abandoners
- Budget: $X,XXX
```

#### Google Ads Targeting
```
Search Campaigns:
- Keywords: [generate 20-30 keywords]
  - Brand keywords
  - Competitor keywords  
  - Intent keywords (buy, price, near me)
  - Problem-aware keywords
- Match types: Exact + Phrase + Broad (segmented)
- Negative keywords: [generate 15-20]

Performance Max:
- Asset groups by audience signal
- Custom segments: searched for [X]
- Customer match: upload from CRM

YouTube:
- Custom intent audiences
- In-market audiences
- Placement exclusions: kids content, sensitive topics
```

### Section 4: Campaign Structure

#### Meta Campaign Architecture
```
CAMPAIGN 1: [Awareness] — $X,XXX/mo
  └── Ad Set 1.1: Broad - 25-45 - [Location]
      └── Ad 1.1.1: Video 15s Hook A
      └── Ad 1.1.2: Video 15s Hook B
      └── Ad 1.1.3: Static Image
  └── Ad Set 1.2: Interest Stack - [Category]
      └── [3 ads]

CAMPAIGN 2: [Conversions] — $X,XXX/mo
  └── Ad Set 2.1: Advantage+ Shopping (if ecomm)
      └── Catalog ads (auto-generated)
  └── Ad Set 2.2: LAL 1-3%
      └── [3 ads - best performers from awareness]

CAMPAIGN 3: [Retargeting] — $X,XXX/mo
  └── Ad Set 3.1: Website Visitors 30d
      └── Dynamic product ads / testimonial ads
  └── Ad Set 3.2: Video viewers 50%+
      └── Conversion-focused creative
```

#### Google Campaign Architecture
```
CAMPAIGN 1: Brand Search — $XXX/mo
  Ad Group 1.1: [Brand] keywords
  Ad Group 1.2: [Brand + Product] keywords

CAMPAIGN 2: Non-Brand Search — $X,XXX/mo
  Ad Group 2.1: High intent (buy/purchase)
  Ad Group 2.2: Competitor terms
  Ad Group 2.3: Category terms

CAMPAIGN 3: Performance Max — $X,XXX/mo
  Asset Group 1: [Primary product/service]
  Asset Group 2: [Secondary segment]

CAMPAIGN 4: YouTube — $XXX/mo (if budget allows)
  Ad Group 4.1: In-stream skippable
  Ad Group 4.2: Shorts ads
```

### Section 5: Creative Requirements

| Format | Dimensions | Duration/Size | Quantity Needed | Platform |
|--------|-----------|---------------|-----------------|----------|
| Video (Feed) | 1:1 or 4:5 | 15-30s | 3 variants | Meta |
| Video (Stories/Reels) | 9:16 | 6-15s | 2 variants | Meta/IG |
| Static Image | 1:1 | Under 1MB | 4 variants | Meta |
| Carousel | 1:1 per card | 5-10 cards | 1 set | Meta |
| RSA Headlines | Text | Max 30 chars | 15 headlines | Google |
| RSA Descriptions | Text | Max 90 chars | 4 descriptions | Google |
| YouTube Thumbnail | 1280x720 | JPG | 2 variants | YouTube |

### Section 6: KPI Framework & Benchmarks

| Metric | Industry Bench | Phase 1 Target | Phase 2 Target | Measurement |
|--------|----------------|----------------|----------------|-------------|
| CPM | $XX | $XX | $XX | Daily |
| CTR | X.XX% | X.XX% | X.XX% | Daily |
| CPC | $X.XX | $X.XX | $X.XX | Daily |
| CVR | X.XX% | X.XX% | X.XX% | Daily |
| CPA/CPL | $XX | $XX | $XX | Daily |
| ROAS | X.X | X.X | X.X | Weekly |
| Frequency | - | <2.5 | <3.5 | Weekly |

### Section 7: A/B Testing Plan

| Test # | Variable | Hypothesis | Audience | Duration | Win Criteria |
|--------|---------|------------|----------|----------|--------------|
| Test 1 | Hook style | Problem hook > lifestyle | TOFU | 2 weeks | CTR +20% |
| Test 2 | CTA button | "Shop Now" vs "Learn More" | BOFU | 2 weeks | CVR +15% |
| Test 3 | Audience | LAL 1% vs LAL 3% | MOFU | 3 weeks | CPA -10% |
| Test 4 | Bid strategy | Lowest cost vs Cost cap | BOFU | 2 weeks | Volume at KPI |

### Section 8: Optimization Schedule

**Daily (automated alerts if)**
- Spend deviation > ±20% of daily target
- CPA > 2x target
- CTR drops below threshold
- Ad frequency > 4.0

**Weekly Actions**
- Pause ad sets with CPA > 2.5x after 500+ impressions
- Scale ad sets with CPA < 0.8x target by 15-20%
- Refresh creatives with CTR drop > 30% week-over-week
- Add negative keywords (Google)

**Monthly Actions**
- Audience expansion/refinement
- Landing page CRO review
- Budget reallocation across platforms
- Full creative refresh cycle

### Section 9: Tracking & Attribution

```
Meta Pixel: [PIXEL_ID] — verify via Events Manager
Google Tag: [GTM_ID] — verify in Tag Assistant
Conversions tracked:
  - Purchase / Lead Submit
  - Add to Cart (if ecomm)
  - Initiate Checkout
  - Page View (all pages)
  - Scroll depth 50% (awareness proxy)

Attribution model:
  - Meta: 7-day click, 1-day view
  - Google: Data-driven (or linear if <30 conversions)
  - Cross-platform: Last non-direct click (GA4)
```

### Section 10: Reporting Schedule

| Report Type | Frequency | Delivery | Format | Recipient |
|-------------|-----------|----------|--------|-----------|
| Pulse Report | Daily | 9am email | PDF/Sheets | Client + Team |
| Performance Report | Weekly (Monday) | Email | PDF | Client |
| Strategy Report | Monthly | Call + PDF | Slides + PDF | Client |
| QBR | Quarterly | Presentation | Slides | Stakeholders |

## Output
1. Save plan as `reports/output/media_plan_[CLIENT]_[DATE].md`
2. Run `python scripts/sheets_manager.py --action create_media_plan` to push to Google Sheets
3. Export the targeting screenshots section as reference for campaign setup
