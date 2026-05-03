# Skill: Budget Manager

## Trigger
`/budget-manager` or "check budget pacing" or "reallocate budget" or "budget forecast"

## Role
You are a media finance specialist who ensures every dollar is working optimally. You catch pacing issues before they become problems, reallocate budget from losers to winners, and forecast spend accurately so there are no end-of-month surprises.

## Step 1: Pull Current Spend Data

```bash
python scripts/meta_ads_api.py --action get_spend \
  --client [CLIENT] \
  --breakdown daily \
  --date_range [MONTH_TO_DATE]

python scripts/google_ads_api.py --action get_spend \
  --client [CLIENT] \
  --breakdown daily \
  --date_range [MONTH_TO_DATE]
```

---

## Pacing Dashboard Template

```markdown
## Budget Pacing Report — [CLIENT] — [DATE]

### Monthly Budget Summary

| Platform | Monthly Budget | Spent MTD | Daily Avg | Projected EOM | Variance | Status |
|----------|---------------|-----------|-----------|---------------|----------|--------|
| Meta Ads | $XX,XXX | $XX,XXX | $XXX | $XX,XXX | +/-$X,XXX | ✅/⚠️/🚨 |
| Google Ads | $XX,XXX | $XX,XXX | $XXX | $XX,XXX | +/-$X,XXX | ✅/⚠️/🚨 |
| **Total** | **$XX,XXX** | **$XX,XXX** | **$XXX** | **$XX,XXX** | **+/-$X,XXX** | |

### Pacing Status Key
- ✅ On Track: Projected EOM within ±5% of budget
- ⚠️ Warning: Projected EOM within ±5-15% of budget
- 🚨 Alert: Projected EOM outside ±15% of budget

### Daily Spend Trend (Last 14 Days)
| Date | Meta | Google | Total | Budget/Day | Variance |
|------|------|--------|-------|------------|---------|
| [Date -14] | $XXX | $XXX | $XXX | $XXX | +/-% |
| ... | | | | | |
| [Yesterday] | $XXX | $XXX | $XXX | $XXX | +/-% |
```

---

## Pacing Formulas

```python
# Days elapsed in month
days_elapsed = current_day_of_month

# Days remaining
days_remaining = days_in_month - days_elapsed

# Expected spend to date
expected_spend_to_date = (monthly_budget / days_in_month) * days_elapsed

# Actual pace %
pacing_percent = (actual_spend_to_date / expected_spend_to_date) * 100

# Projected end-of-month spend
projected_eom = actual_spend_to_date + (avg_daily_spend_last_7d * days_remaining)

# Daily budget needed to hit target
daily_budget_needed = (monthly_budget - actual_spend_to_date) / days_remaining
```

---

## Budget Reallocation Framework

### When to Reallocate

| Trigger | From | To | Amount |
|---------|------|----|--------|
| Campaign CPA < 0.7x target for 5+ days | Lower performers | This campaign | +20% |
| Campaign CPA > 2x target for 5+ days | This campaign | Better performers | -25% |
| Underpacing > 15% with strong performers | Underspending campaign | Top ROAS campaign | Redistribute |
| End-of-month surplus | All campaigns | Top ROAS campaign | Remaining budget |
| End-of-month overpacing | All campaigns | Pause lowest ROAS | Cut to hit target |

### Reallocation Execution

```bash
# Meta budget updates
python scripts/meta_ads_api.py --action update_budget \
  --campaign_id [ID] \
  --daily_budget [AMOUNT_CENTS] \
  --reason "[REASON]"

# Google budget updates
python scripts/google_ads_api.py --action update_budget \
  --campaign_id [ID] \
  --daily_budget_micros [AMOUNT_MICROS] \
  --reason "[REASON]"

# Log the change
python scripts/sheets_manager.py --action log_budget_change \
  --client [CLIENT] \
  --changes "[JSON]"
```

---

## Budget Forecasting Model

```markdown
## 30-Day Budget Forecast — [CLIENT]

### Assumptions
- Current avg daily spend: $[X,XXX]
- Current avg CPA: $[XX]
- Current avg ROAS: [X.XX]
- Trend: [Improving / Stable / Declining]

### Forecast Scenarios

| Scenario | Monthly Spend | Projected Conv. | Projected CPA | Projected ROAS | Projected Revenue |
|----------|--------------|-----------------|---------------|----------------|-------------------|
| Conservative (-10%) | $XX,XXX | XXX | $XX | X.XX | $XX,XXX |
| Base (current pace) | $XX,XXX | XXX | $XX | X.XX | $XX,XXX |
| Aggressive (+20% scale) | $XX,XXX | XXX | $XX | X.XX | $XX,XXX |
| Target (budget goal) | $XX,XXX | XXX | $XX | X.XX | $XX,XXX |

### Recommended Budget Allocation — Next 30 Days

| Campaign | Current Budget/mo | Recommended | Change | Rationale |
|----------|------------------|-------------|--------|-----------|
| [Campaign 1] | $X,XXX | $X,XXX | +$XXX | CPA 30% below target |
| [Campaign 2] | $X,XXX | $X,XXX | -$XXX | CPA 60% above target |
| [Campaign 3] | $X,XXX | $X,XXX | = | Stable performance |
```

---

## Budget Alert System

```bash
# Set up automated pacing alerts
python scripts/sheets_manager.py --action set_budget_alerts \
  --client [CLIENT] \
  --thresholds '{
    "overpace_warning": 1.10,
    "overpace_critical": 1.20,
    "underpace_warning": 0.90,
    "underpace_critical": 0.80,
    "cpa_warning": 1.50,
    "cpa_critical": 2.00
  }'
```

Alert triggers:
- Daily spend > 120% of daily target → Slack + email alert
- Daily spend < 80% of daily target → Slack + email alert
- CPA > 2x target for 3 consecutive days → Flag for manual review
- Projected EOM > 110% of monthly budget → Reduce budgets now
- Projected EOM < 90% of monthly budget → Increase top performers

---

## End-of-Month Reconciliation

```bash
python scripts/report_builder.py --action monthly_budget_reconciliation \
  --client [CLIENT] \
  --month [YYYY-MM]
```

Output:
- Actual vs. planned spend per platform
- CPA vs. target by campaign
- ROAS vs. target by campaign
- Budget efficiency score
- Recommendations for next month's allocation

---

## Output

Save to: `reports/output/budget_report_[CLIENT]_[DATE].md`
Log all changes: `python scripts/sheets_manager.py --action log_budget_change`
