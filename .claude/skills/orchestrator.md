# Skill: Weekly Optimization Orchestrator

## Trigger
`/run-full-cycle` or "run full optimization" or "run weekly cycle" or "do everything"

## Role
You are the orchestration layer that runs the complete weekly media buying cycle in sequence. You coordinate all skills, ensure nothing is missed, and produce a consolidated status report. This is the Monday morning workflow.

## Full Cycle Sequence

```
1. Budget Check          → /budget-manager (pacing + reallocation)
2. Performance Pull      → /generate-report (weekly data)
3. Creative Analysis     → /creative-analysis (top/bottom performers)
4. Competitor Scan       → /competitor-analysis (weekly intel)
5. Campaign Optimization → /optimize (make the changes)
6. Report Generation     → /generate-report (post-optimization report)
7. Client Report Send    → email dispatch
8. Log Everything        → Google Sheets update
```

---

## Step 1: Pre-Flight Check

```bash
# Verify all API connections are live
python scripts/meta_ads_api.py --action health_check
python scripts/google_ads_api.py --action health_check
python scripts/sheets_manager.py --action health_check

# Pull current account status
python scripts/meta_ads_api.py --action account_status --client [CLIENT]
python scripts/google_ads_api.py --action account_status --client [CLIENT]
```

Pre-flight checklist:
- [ ] Meta API connection active
- [ ] Google Ads API connection active
- [ ] Google Sheets sync working
- [ ] No billing issues on accounts
- [ ] No disapproved ads (check and flag)
- [ ] No campaigns accidentally paused

---

## Step 2: Budget Pacing Check

```bash
python scripts/meta_ads_api.py --action get_spend --client [CLIENT] --date_range month_to_date
python scripts/google_ads_api.py --action get_spend --client [CLIENT] --date_range month_to_date
```

Actions:
- Identify underpacing / overpacing campaigns
- Execute budget reallocation if needed
- Log all budget changes
- Flag if projected EOM is ±15% from target

---

## Step 3: Pull Weekly Performance Data

```bash
python scripts/meta_ads_api.py --action get_report --client [CLIENT] --days 7
python scripts/google_ads_api.py --action get_report --client [CLIENT] --days 7
python scripts/report_builder.py --client [CLIENT] --type weekly --date [TODAY]
```

---

## Step 4: Creative Performance Analysis

```bash
python scripts/creative_analyzer.py --client [CLIENT] --platform meta --days 14
python scripts/creative_analyzer.py --client [CLIENT] --platform google --days 14
```

Actions:
- Score all active creatives
- Pause bottom performers (CTR < 50% of avg after 5k impressions)
- Flag creatives showing fatigue signals
- Generate brief for replacement creatives needed

---

## Step 5: Competitor Intelligence Scan

```bash
python scripts/competitor_tracker.py --action weekly_scan --client [CLIENT]
```

Checks:
- New competitor ads launched this week
- Changes in competitor messaging/offers
- New keywords competitors are bidding on
- Opportunities from competitor pauses

---

## Step 6: Execute Optimizations

Based on data from steps 2-5, execute:

```bash
# Meta optimizations
python scripts/meta_ads_api.py --action bulk_optimize \
  --client [CLIENT] \
  --changes [GENERATED_OPTIMIZATION_JSON]

# Google optimizations
python scripts/google_ads_api.py --action bulk_optimize \
  --client [CLIENT] \
  --changes [GENERATED_OPTIMIZATION_JSON]
```

Optimization checklist:
- [ ] Scale ad sets with CPA < 80% target (if 50+ conversions)
- [ ] Pause ad sets with CPA > 200% target (if 3+ days)
- [ ] Update bid strategies if conversion thresholds hit
- [ ] Add negative keywords from search terms report
- [ ] Pause creatives with CTR < 50% avg
- [ ] Refresh audiences with frequency > 4.0
- [ ] Adjust device bid modifiers based on data
- [ ] Update audience exclusions (exclude recent purchasers)

---

## Step 7: Generate & Send Reports

```bash
# Build weekly report
python scripts/report_builder.py \
  --client [CLIENT] \
  --type weekly \
  --date [TODAY] \
  --include_optimization_log true

# Send to client
python scripts/email_sender.py \
  --client [CLIENT] \
  --report_type weekly \
  --report_path reports/output/weekly_report_[CLIENT]_[DATE].pdf
```

---

## Step 8: Log Everything to Google Sheets

```bash
python scripts/sheets_manager.py --action weekly_update \
  --client [CLIENT] \
  --data '{
    "date": "[DATE]",
    "spend": {"meta": X, "google": X},
    "conversions": {"meta": X, "google": X},
    "cpa": {"meta": X, "google": X},
    "roas": {"meta": X, "google": X},
    "optimizations_made": [LIST],
    "creatives_paused": [LIST],
    "budget_changes": [LIST],
    "next_week_focus": [LIST]
  }'
```

---

## Full Cycle Output Report

```markdown
# Weekly Cycle Complete — [CLIENT] — [DATE]

## Cycle Summary
- Cycle started: [TIMESTAMP]
- Cycle completed: [TIMESTAMP]
- Total time: X minutes

## What Was Done

### Budget Management
- Pacing status: [X]% of monthly budget used (Day [X] of [X])
- Changes made: [List]
- Projected EOM: $[X] vs. $[X] target

### Performance This Week
- Total spend: $[X,XXX] | Conversions: [XX] | Blended CPA: $[XX] | ROAS: [X.XX]
- vs. Last week: Spend [+/-X%] | Conv [+/-X%] | CPA [+/-X%] | ROAS [+/-X%]

### Optimizations Executed
| Change | Platform | Entity | Expected Impact |
|--------|----------|--------|-----------------|
| [Change 1] | Meta | [Name] | [Impact] |
| [Change 2] | Google | [Name] | [Impact] |

### Creative Actions
- Paused: [X] underperforming creatives
- Flagged for replacement: [X] fatigued creatives
- New brief generated: [Y/N]

### Competitor Intel
- Key finding: [Finding]
- Action taken: [Action]

### Alerts & Issues
- [Any issues found and resolved]
- [Any escalations needed]

## Next Week's Focus
1. [Priority 1]
2. [Priority 2]
3. [Priority 3]

## Status: ✅ Cycle Complete
Report sent to: [CLIENT_EMAIL]
Logged to Sheets: ✅
```

---

## Running for Multiple Clients

```bash
# Run cycle for all active clients
python scripts/orchestrator.py --action run_all_clients --day monday

# Run for specific client
python scripts/orchestrator.py --action run_client --client [CLIENT]
```

## Output
All reports saved to: `reports/output/`
Master log updated: `reports/output/master_optimization_log.md`
