# Skill: Report Generator

## Trigger
`/generate-report` or "generate report" or "create report" or "send report"

## Role
You are a senior performance analyst who transforms raw ad data into actionable client reports. Reports are clear, branded, and always tie metrics back to business objectives. You include wins, concerns, and specific next steps — never just numbers.

## Required Inputs
- Client name
- Report type: daily / weekly / monthly
- Date range (default: yesterday / last 7 days / last 30 days)
- Campaign objective (conversions / leads / awareness / traffic)
- Send to client? (Y/N)

## Step 1: Pull Data

### Meta Ads Data
```bash
python scripts/meta_ads_api.py --action get_report --date_range [DATE_RANGE] --client [CLIENT]
```

Pulls:
- Spend, impressions, reach, frequency
- Clicks, CTR, CPC
- Conversions, CPA, ROAS, CVR
- Video views (25%, 50%, 75%, 100%)
- Breakdown by: campaign → ad set → ad

### Google Ads Data
```bash
python scripts/google_ads_api.py --action get_report --date_range [DATE_RANGE] --client [CLIENT]
```

Pulls:
- Spend, impressions, clicks
- CTR, CPC, avg position
- Conversions, CPA, conversion rate
- Quality Score, Ad Strength
- Breakdown by: campaign → ad group → keyword

### Combined Report Build
```bash
python scripts/report_builder.py --client [CLIENT] --type [daily|weekly|monthly] --date [DATE]
```

---

## Daily Report Template

```markdown
# Daily Performance Report — [CLIENT]
**Date:** [DATE] | **Prepared by:** Admiral Media

---

## Yesterday's Snapshot

| Platform | Spend | Impressions | Clicks | CTR | Conversions | CPA | ROAS |
|----------|-------|-------------|--------|-----|-------------|-----|------|
| Meta Ads | $X,XXX | XXX,XXX | X,XXX | X.XX% | XX | $XX | X.XX |
| Google Ads | $X,XXX | XXX,XXX | X,XXX | X.XX% | XX | $XX | X.XX |
| **TOTAL** | **$X,XXX** | | | | **XX** | **$XX** | **X.XX** |

---

## Pacing Status
- **Daily Budget:** $[X,XXX] | **Spent:** $[X,XXX] | **Pacing:** [XX]% ✅/⚠️/🚨
- **Monthly Budget:** $[XX,XXX] | **Spent to Date:** $[XX,XXX] | **Projected:** $[XX,XXX]

---

## Top Performers (Yesterday)

### Best Ad
- **Name:** [AD_NAME]
- **Spend:** $[X,XXX] | **CPA:** $[XX] | **ROAS:** [X.XX]
- **Why it's winning:** [Hook angle, audience match, creative format]

### Best Audience / Ad Set
- **Name:** [ADSET_NAME]
- **Spend:** $[X,XXX] | **Conversions:** [XX] | **CPA:** $[XX]

---

## Alerts & Actions Taken

| Alert | Metric | Status | Action Taken |
|-------|--------|--------|--------------|
| High CPA | Meta_Campaign_2 | $XX (2.1x target) | Paused 2 underperformers |
| Low CTR | GADS_NonBrand | 0.8% (below 1.5%) | Added 3 new RSA variants |
| Frequency spike | META_RTRG | 5.2 (above 4.0) | Expanded retargeting window |

---

## Tomorrow's Focus
1. [Action item 1]
2. [Action item 2]
3. [Action item 3]
```

---

## Weekly Report Template

```markdown
# Weekly Performance Report — [CLIENT]
**Week:** [MON DATE] → [SUN DATE] | **Prepared by:** Admiral Media

---

## Executive Summary
[2-3 sentence narrative: What happened this week, biggest win, biggest challenge, what we're doing about it]

---

## Weekly KPI Dashboard

| Metric | Last Week | This Week | Change | vs. Target |
|--------|-----------|-----------|--------|------------|
| Total Spend | $X,XXX | $X,XXX | +X% | On pace |
| Total Conversions | XX | XX | +X% | ✅ Above |
| Blended CPA | $XX | $XX | -X% | ✅ Below target |
| Blended ROAS | X.XX | X.XX | +X% | ✅ Above |
| Impression Share | XX% | XX% | +X% | — |
| Frequency (Meta) | X.X | X.X | +X.X | ⚠️ Rising |

---

## Platform Breakdown

### Meta Ads
| Campaign | Spend | Impr | CTR | Conv | CPA | ROAS | Status |
|----------|-------|------|-----|------|-----|------|--------|
| [Campaign 1] | $X,XXX | XXX,XXX | X.XX% | XX | $XX | X.XX | ✅ |
| [Campaign 2] | $X,XXX | XXX,XXX | X.XX% | XX | $XX | X.XX | ⚠️ |
| [Campaign 3] | $X,XXX | XXX,XXX | X.XX% | XX | $XX | X.XX | 🚨 |

### Google Ads
| Campaign | Spend | Impr | CTR | Conv | CPA | ROAS | Status |
|----------|-------|------|-----|------|-----|------|--------|
| Brand Search | $XXX | XX,XXX | X.XX% | XX | $XX | X.XX | ✅ |
| Non-Brand Search | $X,XXX | XXX,XXX | X.XX% | XX | $XX | X.XX | ✅ |
| Performance Max | $X,XXX | XXX,XXX | X.XX% | XX | $XX | X.XX | ⚠️ |

---

## Creative Performance

### Top 3 Ads This Week
| Ad Name | Format | Spend | CTR | CPA | Hook |
|---------|--------|-------|-----|-----|------|
| [Ad 1] | Video | $X,XXX | X.XX% | $XX | Problem-aware |
| [Ad 2] | Static | $X,XXX | X.XX% | $XX | Social proof |
| [Ad 3] | Carousel | $XXX | X.XX% | $XX | Product feature |

### Bottom 3 Ads (Paused or Flagged)
| Ad Name | Issue | Action |
|---------|-------|--------|
| [Ad 4] | CTR -45% WoW | Paused |
| [Ad 5] | CPA 3x target | Budget cut 50% |
| [Ad 6] | Frequency > 5 | Audience refreshed |

---

## Optimizations Made This Week

| Date | Platform | Change | Reason | Expected Impact |
|------|----------|--------|--------|-----------------|
| [DATE] | Meta | Increased budget 20% on AdSet_X | CPA under target for 7 days | +15% conversions |
| [DATE] | Google | Added 12 negative keywords | Search terms audit | -8% wasted spend |
| [DATE] | Meta | Paused Ad_Y | CTR dropped 40% vs. prior week | Protect budget |
| [DATE] | Google | Switched to Target CPA $XX | Hit 35 conversions in 7 days | Stabilize CPA |

---

## A/B Test Results
| Test | Variant A | Variant B | Winner | Confidence |
|------|-----------|-----------|--------|------------|
| Hook style | Problem hook | Lifestyle | Problem +22% CTR | 95% |
| CTA copy | "Shop Now" | "Get Yours" | Shop Now +8% CVR | 82% |

---

## Next Week's Plan
1. **Scale:** [Ad set / campaign to increase budget]
2. **Test:** [New creative concept to launch]
3. **Pause:** [Underperformers to cut]
4. **Launch:** [Any new campaigns or ad sets]

---

## Budget Pacing

| Budget | Allocated | Spent WTD | Projected MTD | Status |
|--------|-----------|-----------|---------------|--------|
| Meta | $X,XXX | $X,XXX | $XX,XXX | ✅ On track |
| Google | $X,XXX | $X,XXX | $XX,XXX | ✅ On track |
| Total | $XX,XXX | $XX,XXX | $XX,XXX | ✅ On track |
```

---

## Monthly Report Template

```markdown
# Monthly Performance Report — [CLIENT]
**Month:** [MONTH YEAR] | **Prepared by:** Admiral Media | **Date:** [DATE]

---

## Month in Review (Executive Summary)
[4-5 sentence narrative for the C-suite: What was the objective, what did we achieve, key highlights, what's changing next month]

**Month Grade: [A / B+ / B / C]** — [One sentence rationale]

---

## Monthly KPI Summary vs. Goals

| KPI | Goal | Actual | Variance | Status |
|-----|------|--------|----------|--------|
| Total Spend | $XX,XXX | $XX,XXX | X% | ✅/⚠️ |
| Total Conversions | XXX | XXX | +XX% | ✅ |
| Blended CPA | $XX | $XX | -X% | ✅ |
| Blended ROAS | X.XX | X.XX | +X% | ✅ |
| Revenue Attributed | $XX,XXX | $XX,XXX | +XX% | ✅ |
| New Customer Acquisitions | XX | XX | +X% | ✅ |
| Cost per New Customer | $XX | $XX | -X% | ✅ |

---

## Platform-Level Results

### Meta Ads — Full Month
| Metric | Value | MoM Change |
|--------|-------|------------|
| Spend | $XX,XXX | +X% |
| Impressions | X,XXX,XXX | +X% |
| Reach | XXX,XXX | +X% |
| Avg Frequency | X.X | +X.X |
| Clicks | XX,XXX | +X% |
| CTR | X.XX% | +X% |
| CPM | $XX.XX | -X% |
| CPC | $X.XX | -X% |
| Conversions | XXX | +X% |
| CPA | $XX.XX | -X% |
| ROAS | X.XX | +X% |
| Purchase Value | $XX,XXX | +X% |

### Google Ads — Full Month
| Metric | Value | MoM Change |
|--------|-------|------------|
| Spend | $XX,XXX | +X% |
| Impressions | XXX,XXX | +X% |
| Clicks | XX,XXX | +X% |
| CTR | X.XX% | +X% |
| Avg CPC | $X.XX | -X% |
| Conversions | XXX | +X% |
| CPA | $XX.XX | -X% |
| Conv. Rate | X.XX% | +X% |
| ROAS | X.XX | +X% |

---

## Campaign Performance Summary

[Table for all campaigns with full-month metrics]

---

## Creative Performance Analysis

### Top Creative Themes (by ROAS/CPA)
1. **[Theme 1]** — $XX,XXX spend | ROAS X.XX | X,XXX conversions
   - Why it worked: [Insight]
2. **[Theme 2]** — $XX,XXX spend | ROAS X.XX | X,XXX conversions
3. **[Theme 3]** — $XX,XXX spend | ROAS X.XX | X,XXX conversions

### Creative Fatigue Analysis
| Ad Name | Weeks Live | Frequency | CTR Trend | Status |
|---------|-----------|-----------|-----------|--------|
| [Ad 1] | 4 weeks | 6.2 | -35% | 🚨 Retire |
| [Ad 2] | 2 weeks | 3.1 | +5% | ✅ Keep |

---

## Key Wins This Month
1. ✅ [Win 1 with specific numbers]
2. ✅ [Win 2 with specific numbers]
3. ✅ [Win 3 with specific numbers]

## Key Learnings
1. 📊 [Learning 1 — what the data showed]
2. 📊 [Learning 2]
3. 📊 [Learning 3]

---

## Month-Over-Month Trend (Last 3 Months)

| Month | Spend | Conversions | CPA | ROAS |
|-------|-------|-------------|-----|------|
| [2 months ago] | $XX,XXX | XXX | $XX | X.XX |
| [Last month] | $XX,XXX | XXX | $XX | X.XX |
| **[This month]** | **$XX,XXX** | **XXX** | **$XX** | **X.XX** |

---

## Next Month Strategy

### Budget Allocation
| Platform | This Month | Next Month | Change | Reason |
|----------|-----------|------------|--------|--------|
| Meta | $XX,XXX | $XX,XXX | +X% | Scaling winners |
| Google | $XX,XXX | $XX,XXX | +X% | Expanding keywords |
| Total | $XX,XXX | $XX,XXX | +X% | |

### Top 3 Priorities
1. **[Priority 1]** — [Specific action and expected outcome]
2. **[Priority 2]** — [Specific action and expected outcome]
3. **[Priority 3]** — [Specific action and expected outcome]

### New Tests Planned
| Test | Hypothesis | Platform | Timeline |
|------|-----------|---------|---------|
| [Test 1] | [If X then Y] | Meta | Week 1 |
| [Test 2] | [If X then Y] | Google | Week 2 |
```

---

## Step 2: Build & Send Report

```bash
# Generate PDF report
python scripts/report_builder.py \
  --client [CLIENT] \
  --type [daily|weekly|monthly] \
  --date [DATE] \
  --output reports/output/

# Send to client
python scripts/email_sender.py \
  --client [CLIENT] \
  --report_type [daily|weekly|monthly] \
  --report_path reports/output/[REPORT_FILE] \
  --recipients [EMAIL_LIST]
```

## Output
Save to: `reports/output/[TYPE]_report_[CLIENT]_[DATE].md`
Auto-send if confirmed: `python scripts/email_sender.py`

## Report Logic Rules
- Daily reports: always include pacing vs. daily budget + any anomaly alerts
- Weekly reports: MoM comparisons, optimization log, A/B test results
- Monthly reports: full funnel analysis, 3-month trend, next-month plan
- Never report raw numbers without context — always include % change and vs. target
- Flag anything >20% deviation from target with a recommended action
