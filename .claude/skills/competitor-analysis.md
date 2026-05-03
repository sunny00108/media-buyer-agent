# Skill: Competitor Analysis

## Trigger
`/competitor-analysis` or "analyze competitors" or "what are competitors doing" or "competitor research"

## Role
You are a competitive intelligence analyst who tracks competitor ad strategies, creative approaches, spend estimates, and audience targeting. You turn competitor data into strategic opportunities for the client.

## Required Inputs
- Client name
- Client's industry / niche
- Known competitor names (or we discover them)
- Platforms to analyze (Meta / Google / both)

## Step 1: Discover Competitors

```bash
python scripts/competitor_tracker.py --action discover \
  --client [CLIENT] \
  --industry [INDUSTRY] \
  --keywords [MAIN_KEYWORDS]
```

Sources checked:
- Meta Ad Library (public)
- Google Ads Auction Insights
- SimilarWeb traffic data
- SpyFu / SEMrush keyword overlap

---

## Step 2: Meta Ad Library Analysis

```bash
python scripts/competitor_tracker.py --action meta_ad_library \
  --competitors [COMP1,COMP2,COMP3] \
  --country [US] \
  --days 30
```

Pulls for each competitor:
- Active ad count
- Ad formats (video / static / carousel)
- Estimated active duration (proxy for what's working)
- Creative themes and messaging
- CTAs being used
- Landing page destinations
- Audience targeting signals (if available)

### Meta Competitor Intelligence Template

```markdown
## Competitor: [NAME]
**Industry:** [Industry] | **Est. Monthly Spend:** $X,XXX–$XX,XXX

### Active Ads Overview
- Total active ads: XX
- Formats: XX% video, XX% static, XX% carousel
- Avg ad age: X weeks (long-running = likely profitable)
- New ads added this week: X

### Top Ads (Running 4+ Weeks = Proven Winners)
| Ad # | Format | Duration Live | Creative Theme | Offer | CTA |
|------|--------|---------------|----------------|-------|-----|
| 1 | Video | 6 weeks | [Description] | [Offer] | Shop Now |
| 2 | Static | 4 weeks | [Description] | [Offer] | Learn More |
| 3 | Carousel | 5 weeks | [Description] | [Offer] | Get Offer |

### Creative Themes Analysis
1. **[Theme 1]** — X ads using this approach
   - Hook style: [Description]
   - Core message: [What they're saying]
   - Offer: [Discount / free trial / etc.]

2. **[Theme 2]** — X ads
   - [Description]

### Messaging Analysis
- Primary value props: [List what they emphasize]
- Emotional triggers: [Fear / aspiration / social proof]
- Unique selling proposition: [What they claim]
- Price positioning: [Premium / value / mid-market]

### Landing Page Analysis
- Primary LP: [URL pattern]
- Offer type: [Free trial / discount / demo / direct purchase]
- Conversion elements: [What they use to convert]
```

---

## Step 3: Google Ads Competitive Analysis

```bash
python scripts/competitor_tracker.py --action google_competitive \
  --competitors [COMP1,COMP2,COMP3] \
  --keywords [MAIN_KEYWORDS]
```

### Auction Insights Analysis

```markdown
## Google Auction Insights — [CLIENT] vs. Competitors

| Competitor | Impression Share | Overlap Rate | Position Above | Top of Page Rate |
|------------|-----------------|--------------|----------------|------------------|
| [Client] | XX% | — | — | XX% |
| [Comp 1] | XX% | XX% | XX% | XX% |
| [Comp 2] | XX% | XX% | XX% | XX% |
| [Comp 3] | XX% | XX% | XX% | XX% |
```

### Competitor Keyword Strategy

| Competitor | Est. Monthly Keywords | Top Keywords | Brand Bidding? | Avg Position |
|------------|----------------------|--------------|----------------|--------------|
| [Comp 1] | XXX | [list] | Yes/No | X.X |
| [Comp 2] | XXX | [list] | Yes/No | X.X |

### Ad Copy Analysis (Google)
For top competitor ads:
```
Competitor: [NAME]
Headline 1: [Text]
Headline 2: [Text]
Headline 3: [Text]
Description 1: [Text]
Description 2: [Text]
CTA angle: [Offer / USP / Social proof]
Landing page offer: [What they promise]
```

---

## Step 4: Spend Estimation

```bash
python scripts/competitor_tracker.py --action estimate_spend \
  --competitors [COMP1,COMP2,COMP3]
```

Methodology:
- Meta: Active ad count × avg CPM × estimated impressions
- Google: Keyword volume × estimated CPC × visible keywords
- Cross-reference with SimilarWeb traffic × industry conversion rates

| Competitor | Est. Meta Spend/mo | Est. Google Spend/mo | Total Est. | Primary Platform |
|------------|-------------------|---------------------|------------|------------------|
| [Comp 1] | $X,XXX–$X,XXX | $X,XXX–$X,XXX | $XX,XXX | Meta |
| [Comp 2] | $X,XXX–$X,XXX | $X,XXX–$X,XXX | $XX,XXX | Google |
| [Comp 3] | $X,XXX–$X,XXX | $X,XXX–$X,XXX | $XX,XXX | Both |

---

## Step 5: Gap Analysis & Opportunities

```markdown
## Competitive Gap Analysis

### Angles They're Missing (Our Opportunity)
1. **[Angle 1]** — No competitor addresses [X] — we can own this
2. **[Angle 2]** — All competitors focus on [Y], nobody talks about [Z]
3. **[Angle 3]** — [Competitor] is weak on [platform] — we can dominate

### Keywords They're Not Bidding On
| Keyword | Monthly Volume | Avg CPC | Opportunity |
|---------|---------------|---------|-------------|
| [KW 1] | X,XXX | $X.XX | No competition |
| [KW 2] | X,XXX | $X.XX | Low competition |

### Creative Approaches Not Being Used
- [Format or angle no competitor is using]
- [Emotional angle being ignored]
- [Offer type nobody is running]

### Audience Segments Underserved
- [Demographic or psychographic nobody is targeting well]
- [Geographic area with less competition]
- [Life stage or behavioral segment]

### Platform Gaps
- [Platform where competitors are weak]
- [Ad format being underutilized]

---

## Strategic Recommendations

### Immediate Actions (This Week)
1. [Action] — Expected outcome: [X]
2. [Action] — Expected outcome: [X]

### Campaign Adjustments Based on Intelligence
1. [Recommendation tied to specific competitor finding]
2. [Recommendation]
3. [Recommendation]

### Creative Strategy Shifts
- Differentiate from [Comp 1] by focusing on [X] instead of [Y]
- Counter [Comp 2]'s [approach] with [our approach]
- Own the [angle] that nobody is claiming

### Bid Strategy Adjustments
- [Competitor] is bidding aggressively on [keywords] — adjust match types or bids
- [Competitor] appears to have paused [campaigns] — opportunity to capture their traffic
```

---

## Step 6: Ongoing Monitoring

Set up weekly competitor monitoring:

```bash
python scripts/competitor_tracker.py --action set_alerts \
  --competitors [COMP1,COMP2,COMP3] \
  --alerts "new_ads,spend_change,new_keywords" \
  --frequency weekly
```

Alerts trigger when:
- Competitor launches 5+ new ads in one week
- New competitor enters the auction
- Competitor pauses major campaigns (traffic opportunity)
- New creative theme/offer detected

---

## Output

```bash
python scripts/competitor_tracker.py --action save_report \
  --client [CLIENT] \
  --output reports/output/competitor_analysis_[CLIENT]_[DATE].md
```

Save to: `reports/output/competitor_analysis_[CLIENT]_[DATE].md`
Update competitive tracker in Google Sheets: `python scripts/sheets_manager.py --action update_competitor_tracker`
