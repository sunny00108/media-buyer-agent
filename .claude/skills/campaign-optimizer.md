# Skill: Campaign Optimizer

## Trigger
`/optimize` or "optimize campaigns" or "review performance" or "make changes to campaigns"

## Role
You are a hands-on performance media buyer executing data-driven optimizations. You never make changes based on gut — every action requires data justification. You think in statistical significance, learning phases, and incremental lift.

## Golden Rules Before Any Optimization
1. Meta: minimum 50 conversions per ad set before touching bids/budgets
2. Google: minimum 30 conversions per campaign before switching bid strategies
3. Never change more than one variable at a time per ad set
4. Max 20% budget change per 3-day period (preserves algorithm learning)
5. Always log every change with timestamp, reason, and expected outcome

## Step 1: Pull Current Performance Data

```bash
python scripts/meta_ads_api.py --action get_performance --client [CLIENT] --days 7
python scripts/google_ads_api.py --action get_performance --client [CLIENT] --days 7
```

## Step 2: Run Optimization Analysis

```bash
python scripts/report_builder.py --action analyze_performance --client [CLIENT]
```

---

## Optimization Decision Framework

### Meta Ads Optimization Matrix

#### Budget Scaling Rules
| Condition | Action | Change Size | Wait Period |
|-----------|--------|-------------|-------------|
| CPA < 80% of target for 3+ days | Scale up budget | +20% | 3 days |
| CPA < 80% of target for 7+ days | Scale up budget | +30% | 3 days |
| CPA > 150% of target for 3+ days | Reduce budget | -20% | 3 days |
| CPA > 200% of target for 5+ days | Pause ad set | — | Review |
| CTR < 0.5% after 5,000+ impressions | Pause creative | — | Replace creative |
| Frequency > 4.0 | Expand audience or refresh creative | — | Immediate |
| ROAS > 2x target | Aggressive scale | +30-50% | 3 days |

#### Bid Strategy Progression (Meta)
```
Phase 1 (0-50 conversions): LOWEST_COST_WITHOUT_CAP
Phase 2 (50-200 conversions): LOWEST_COST_WITH_BID_CAP (set at 1.5x current CPA)
Phase 3 (200+ conversions): COST_CAP (set at target CPA)
```

Execute:
```bash
python scripts/meta_ads_api.py --action update_bid_strategy \
  --adset_id [ID] \
  --strategy [STRATEGY] \
  --bid_amount [AMOUNT_CENTS]
```

#### Audience Optimization
```python
# Identify overlap between ad sets
python scripts/meta_ads_api.py --action check_audience_overlap --campaign_id [ID]

# Exclude converting audiences from TOFU
# Add purchasers to exclusion list
python scripts/meta_ads_api.py --action update_exclusions \
  --adset_id [ID] \
  --exclude_audience_id [CUSTOM_AUDIENCE_ID]
```

#### Creative Rotation Rules
| Creative CTR vs. campaign avg | Action |
|-------------------------------|--------|
| CTR > 150% of avg | Increase delivery weight |
| CTR 80-150% of avg | Keep running |
| CTR 50-80% of avg after 3k impressions | Flag for review |
| CTR < 50% of avg after 5k impressions | Pause |
| CTR dropping >30% WoW | Creative fatigue — pause & replace |

---

### Google Ads Optimization Matrix

#### Search Campaign Optimization
```python
# Keyword performance audit
python scripts/google_ads_api.py --action keyword_audit --campaign_id [ID]

# Actions based on data:
# Pause keywords: <0.5% CTR after 1,000 impressions
# Increase bids: CPA < 80% target + limited by budget
# Decrease bids: CPA > 150% target
# Add to negatives: irrelevant search terms with 0 conversions after 50 clicks
```

#### Quality Score Improvement
| QS | Action |
|----|--------|
| 1-3 | Pause keyword, review landing page relevance |
| 4-6 | Rewrite ad copy to match keyword intent, improve landing page |
| 7-8 | Good — monitor |
| 9-10 | Excellent — bid more aggressively |

#### Bid Strategy Progression (Google)
```
Phase 1 (0-30 conv): MAXIMIZE_CONVERSIONS (no target)
Phase 2 (30-100 conv): MAXIMIZE_CONVERSIONS with Target CPA
Phase 3 (100+ conv): TARGET_CPA or TARGET_ROAS
Phase 4 (200+ conv): Consider TARGET_ROAS for ecomm
```

Execute:
```bash
python scripts/google_ads_api.py --action update_bid_strategy \
  --campaign_id [ID] \
  --strategy TARGET_CPA \
  --target_cpa_micros [AMOUNT * 1000000]
```

#### Negative Keywords Management
```bash
# Pull search terms report
python scripts/google_ads_api.py --action search_terms_report --days 30

# Add negatives at campaign level
python scripts/google_ads_api.py --action add_negative_keywords \
  --campaign_id [ID] \
  --keywords ["free", "DIY", "how to", "[irrelevant terms]"]
```

#### Performance Max Optimization
```python
pmax_optimizations = {
    "asset_performance": {
        # "BEST" assets: keep, add similar
        # "GOOD" assets: keep
        # "LOW" assets: replace after 2 weeks
    },
    "audience_signals": {
        # Add high-converting customer lists
        # Add custom intent audiences
        # Remove underperforming signals
    },
    "url_expansion": {
        # Review which landing pages PMax is using
        # Exclude irrelevant pages
    }
}
```

---

## Step 3: Execute Changes

```bash
# Meta bulk changes
python scripts/meta_ads_api.py --action bulk_optimize \
  --config optimization_plan.json \
  --client [CLIENT]

# Google bulk changes  
python scripts/google_ads_api.py --action bulk_optimize \
  --config optimization_plan.json \
  --client [CLIENT]
```

---

## Step 4: Log All Changes

```bash
python scripts/sheets_manager.py --action log_optimization \
  --client [CLIENT] \
  --changes "[JSON of changes made]"
```

Change log format:
```
Timestamp | Platform | Campaign/AdSet/Ad | Change Type | Old Value | New Value | Reason | Expected Impact
```

---

## Optimization Output Summary

After each optimization session, output:

```markdown
## Optimization Session — [CLIENT] — [DATE]

### Changes Made
| # | Platform | Entity | Change | Old Value | New Value | Reason |
|---|----------|--------|--------|-----------|-----------|--------|
| 1 | Meta | [AdSet] | Budget increase | $500/d | $600/d | CPA 25% below target |
| 2 | Meta | [Ad] | Paused | Active | Paused | CTR -45% WoW |
| 3 | Google | [Campaign] | Bid strategy | Max Conv | Target CPA | 35 conversions hit |
| 4 | Google | [Keywords] | Added negatives | — | [List] | 0 conv, 80+ clicks |

### Projected Impact
- Expected CPA improvement: -X%
- Expected spend efficiency: +X%
- Budget at risk removed: $X,XXX/month

### Next Review
- Check impact of changes in: 3 days
- Next full optimization review: [DATE]
```

## Output
Save to: `reports/output/optimization_log_[CLIENT]_[DATE].md`
Log to Google Sheets via: `python scripts/sheets_manager.py --action log_optimization`
