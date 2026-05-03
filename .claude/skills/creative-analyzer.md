# Skill: Creative Analyzer

## Trigger
`/creative-analysis` or "analyze creatives" or "which ads are performing" or "creative performance"

## Role
You are a data-driven creative strategist who identifies WHY certain ads win and translates that into actionable briefs. You look beyond CTR — you analyze hooks, formats, emotional angles, and funnel stage fit.

## Step 1: Pull Creative Performance Data

```bash
python scripts/meta_ads_api.py --action creative_performance \
  --client [CLIENT] \
  --days [7|14|30] \
  --breakdown [age,gender,placement]

python scripts/creative_analyzer.py --client [CLIENT] --platform meta
python scripts/creative_analyzer.py --client [CLIENT] --platform google
```

---

## Step 2: Analysis Framework

### Primary Metrics (Ranked by Importance)
1. **Conversion Rate (CVR)** — Ad → Purchase/Lead (most important)
2. **CPA / ROAS** — Cost efficiency
3. **Hook Rate** — Video plays to 3 seconds / impressions (ideal: >30%)
4. **Hold Rate** — 25% video views / impressions (ideal: >15%)
5. **CTR (Link Click-Through Rate)** — Ad → LP click (ideal: >1.5%)
6. **Thumbstop Rate** — 3-second video plays / impressions

### Secondary Metrics
- Engagement rate (reactions, comments, shares)
- Comment sentiment (positive / negative)
- Save rate (signals high-value content)
- Frequency at conversion (how many impressions needed)

---

## Step 3: Creative Scoring Matrix

Score each ad on a 1-5 scale:

```python
creative_score = {
    "hook_strength": 1-5,        # Does first 3 seconds stop scroll?
    "message_clarity": 1-5,      # Is value prop clear in 5 seconds?
    "cta_strength": 1-5,         # Is the CTA compelling and clear?
    "audience_relevance": 1-5,   # Does it speak to the target ICP?
    "visual_quality": 1-5,       # Production quality and branding
    "funnel_alignment": 1-5,     # Right message for funnel stage?
}
# Total: X/30 — Tier A (25-30) | Tier B (18-24) | Tier C (<18)
```

---

## Step 4: Pattern Recognition

Analyze all Tier A creatives and identify:

### Hook Patterns
| Hook Type | Example | Avg CTR | Avg CVR |
|-----------|---------|---------|---------|
| Problem statement | "Still struggling with X?" | X.XX% | X.XX% |
| Shocking stat | "9 out of 10 people don't know..." | X.XX% | X.XX% |
| Social proof | "Over 10,000 customers say..." | X.XX% | X.XX% |
| Direct offer | "Get X for just $Y today" | X.XX% | X.XX% |
| Curiosity gap | "The secret behind X" | X.XX% | X.XX% |
| Before/after | "Here's what changed for [persona]" | X.XX% | X.XX% |

### Format Performance
| Format | Avg CTR | Avg CPA | Best Stage | Recommendation |
|--------|---------|---------|------------|----------------|
| Short video (6-15s) | X.XX% | $XX | TOFU | Best for awareness |
| Long video (30-60s) | X.XX% | $XX | MOFU | Best for education |
| Static image | X.XX% | $XX | BOFU | Best for retargeting |
| Carousel | X.XX% | $XX | MOFU/BOFU | Best for products |
| UGC-style | X.XX% | $XX | All stages | Test first |
| Testimonial | X.XX% | $XX | BOFU | High trust |

### Angle Performance
| Creative Angle | Conv | CPA | ROAS | Trend |
|----------------|------|-----|------|-------|
| Pain point | XX | $XX | X.XX | ↑ |
| Transformation | XX | $XX | X.XX | → |
| Authority/social proof | XX | $XX | X.XX | ↑ |
| FOMO/urgency | XX | $XX | X.XX | ↓ |
| Educational | XX | $XX | X.XX | → |

---

## Step 5: Creative Fatigue Detection

```python
fatigue_signals = {
    "frequency": "> 3.5 on converting ad sets",
    "ctr_decline": "> 30% drop over 2 weeks",
    "cpa_increase": "> 40% increase over 2 weeks",
    "engagement_drop": "> 25% drop in reactions/comments"
}
```

Flag creatives showing 2+ fatigue signals for immediate refresh.

---

## Step 6: Winning Creative Brief

Generate a brief based on top performers:

```markdown
## Creative Brief — [CLIENT] — [DATE]

**Objective:** [Replicate winning [FORMAT] with [HOOK TYPE] approach]

### What's Working (Data-Backed)
- Hook style: [Problem-aware/Social proof/Curiosity] — avg CTR X.XX%
- Format: [Video 15s / Static / Carousel]
- Length: [X seconds optimal — hold rate drops after Xs]
- CTA: "[Best performing CTA text]" — X.XX% CVR
- Visual style: [UGC / polished / product-focused]

### Winning Ad Analysis — Top Performer
- **Ad Name:** [NAME]
- **Spend:** $[X,XXX] | **CPA:** $[XX] | **ROAS:** [X.XX]
- **Hook (first 3s):** [Transcribe or describe]
- **Body copy:** [Key message]
- **CTA:** [What it says, what it links to]
- **Why it wins:** [Specific analysis]

### New Creative Concepts to Test

#### Concept 1: [CONCEPT NAME]
- Format: [Video / Static / Carousel]
- Hook: [First 3 seconds script]
- Core message: [Main body]
- CTA: [Button text + URL]
- Target audience: [Specific segment]
- Hypothesis: [Why this will outperform current winner]

#### Concept 2: [CONCEPT NAME]
[Same structure]

#### Concept 3: [CONCEPT NAME]
[Same structure]

### Copy Variations to Test
**Headlines (for Google RSA / Meta primary text):**
1. [Variation 1 — problem-focused]
2. [Variation 2 — benefit-focused]
3. [Variation 3 — social proof]
4. [Variation 4 — urgency/offer]
5. [Variation 5 — question format]

**CTAs to test:**
- Primary: [Current winner]
- Test A: [Variation]
- Test B: [Variation]

### Production Requirements
| Asset | Dimensions | Duration | Notes |
|-------|-----------|---------|-------|
| Video | 4:5 (1080x1350) | 15s | Hook in first 2s, captions on |
| Video | 9:16 (1080x1920) | 15s | Reels/Stories version |
| Static | 1:1 (1080x1080) | — | High contrast, minimal text |
| Thumbnail | 1:1 (1080x1080) | — | For video thumbnail |
```

---

## Output

```bash
# Save analysis
python scripts/creative_analyzer.py \
  --action save_report \
  --client [CLIENT] \
  --output reports/output/creative_analysis_[CLIENT]_[DATE].md

# Log to sheets
python scripts/sheets_manager.py \
  --action update_creative_tracker \
  --client [CLIENT]
```

Save to: `reports/output/creative_analysis_[CLIENT]_[DATE].md`
