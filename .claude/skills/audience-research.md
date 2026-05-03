# Skill: Audience Research

## Trigger
`/audience-research` or "research audience" or "find target audience" or "audience sizing"

## Role
You are an audience strategist who builds precise ICPs, identifies platform-specific targeting opportunities, and translates customer insights into ad targeting parameters. You use data — not assumptions.

## Required Inputs
- Client name
- Product or service description
- Price point
- Existing customer data available? (Y/N)
- Platform(s): Meta / Google / both

## Step 1: ICP Research

```bash
python scripts/meta_ads_api.py --action audience_insights \
  --interests [SEED_INTERESTS] \
  --location [COUNTRIES]

python scripts/google_ads_api.py --action keyword_research \
  --seed_keywords [KEYWORDS] \
  --location [LOCATION]
```

---

## ICP Profile Builder

```markdown
## Ideal Customer Profile — [CLIENT] — [DATE]

### Primary Persona: "[PERSONA NAME]"

**Demographics**
- Age range: XX–XX (peak: XX–XX)
- Gender split: XX% female / XX% male
- Location: [Primary metros / regions]
- Income: $XX,XXX–$XX,XXX household income
- Education: [Level]
- Occupation: [Categories]
- Family status: [Single / married / parents / etc.]

**Psychographics**
- Goals: [What they want to achieve]
- Pain points: [What frustrates them]
- Fears: [What they're afraid of]
- Values: [What matters to them]
- Identity: [How they see themselves]
- Aspirations: [Who they want to become]

**Digital Behavior**
- Primary platforms: [Ranked]
- Content consumed: [Types of content]
- Shopping behavior: [Research-heavy / impulse / comparison]
- Device usage: XX% mobile / XX% desktop
- Peak active hours: [Time ranges]

**Purchase Decision Factors**
1. [Factor 1 — price / quality / reviews / etc.]
2. [Factor 2]
3. [Factor 3]

**Triggers to Buy**
- [Trigger 1: e.g., "When they experience X pain point"]
- [Trigger 2: e.g., "After seeing Y number of touchpoints"]
- [Trigger 3: e.g., "When they see social proof from similar person"]

**Objections to Overcome**
1. "[Objection 1]" → Counter: [How to address]
2. "[Objection 2]" → Counter: [How to address]
3. "[Objection 3]" → Counter: [How to address]
```

---

## Step 2: Meta Audience Sizing & Targeting

```bash
python scripts/meta_ads_api.py --action get_audience_size \
  --targeting [TARGETING_PARAMS_JSON] \
  --location [LOCATION]
```

### Interest Research & Expansion

```markdown
## Meta Interest Targeting Map

### Tier 1: Direct Interests (Highest Relevance)
| Interest | Audience Size | Relevance Score |
|----------|--------------|-----------------|
| [Interest 1] | X,XXX,XXX | High |
| [Interest 2] | X,XXX,XXX | High |
| [Interest 3] | X,XXX,XXX | High |

### Tier 2: Related Interests (Good Expansion)
| Interest | Audience Size | Relevance Score |
|----------|--------------|-----------------|
| [Interest 4] | X,XXX,XXX | Medium-High |
| [Interest 5] | X,XXX,XXX | Medium-High |

### Tier 3: Lifestyle Interests (Broad Expansion)
| Interest | Audience Size | Relevance Score |
|----------|--------------|-----------------|
| [Interest 6] | XX,XXX,XXX | Medium |

### Recommended Audience Stacks

#### Stack 1: High Intent (BOFU)
- Age: XX–XX
- Gender: [All/M/F]
- Interests: [Tier 1 only, ANDed]
- Behaviors: [Purchase intent behaviors]
- Location: [Target geos]
- Est. size: X,XXX,XXX–XX,XXX,XXX
- Recommended budget: $X,XXX/mo

#### Stack 2: Interest-based (MOFU)
- Age: XX–XX
- Gender: [All/M/F]
- Interests: [Tier 1 + Tier 2, ORed]
- Behaviors: [Engagement behaviors]
- Location: [Target geos]
- Est. size: XX,XXX,XXX–XXX,XXX,XXX
- Recommended budget: $X,XXX/mo

#### Stack 3: Broad/Advantage+ (TOFU)
- Age: XX–XX
- Gender: [All/M/F]
- Interests: None (let algorithm optimize)
- Location: [Target geos]
- Est. size: [Broad]
- Recommended budget: $X,XXX/mo

### Lookalike Audience Plan
| Seed Audience | Seed Size | LAL % | Est. LAL Size | Priority |
|---------------|-----------|-------|---------------|----------|
| Purchasers (180d) | [N] | 1% | X,XXX,XXX | P1 |
| Purchasers (180d) | [N] | 2-3% | XX,XXX,XXX | P2 |
| Add to Cart (90d) | [N] | 1% | X,XXX,XXX | P2 |
| Email list | [N] | 1% | X,XXX,XXX | P1 |
| High-value customers | [N] | 1% | X,XXX,XXX | P1 |

**Min seed size for reliable LAL:** 1,000 (ideal: 5,000+)

### Custom Audience Plan
| Audience | Window | Size | Use |
|----------|--------|------|-----|
| Website visitors | 30 days | [N] | Retargeting |
| Website visitors | 180 days | [N] | LAL seed |
| Video viewers 50%+ | 60 days | [N] | MOFU retargeting |
| Instagram engagers | 30 days | [N] | Warm retargeting |
| Facebook page engagers | 30 days | [N] | Warm retargeting |
| Purchasers | 180 days | [N] | Exclusion + LAL |
| Cart abandoners | 14 days | [N] | Retargeting |
```

---

## Step 3: Google Audience Research

```bash
python scripts/google_ads_api.py --action keyword_research \
  --seed_keywords [KEYWORDS] \
  --match_type all \
  --location [LOCATION]
```

```markdown
## Google Ads Audience Intelligence

### Keyword Universe
| Category | Volume/mo | Avg CPC | Competition | Priority |
|----------|-----------|---------|-------------|----------|
| Brand keywords | X,XXX | $X.XX | Low | P1 |
| High-intent (buy/purchase) | XX,XXX | $X.XX | High | P1 |
| Competitor keywords | X,XXX | $X.XX | Medium | P2 |
| Category terms | XX,XXX | $X.XX | Medium | P1 |
| Problem-aware terms | XX,XXX | $X.XX | Low-Med | P2 |
| Research terms | XXX,XXX | $X.XX | Low | P3 |

### Top 30 Target Keywords
[Generated keyword list with volumes, CPCs, match types]

### Negative Keyword List
[Generated list of 20-30 negatives]

### Google In-Market Audiences
| Audience | Size | Relevance | Bid Modifier |
|----------|------|-----------|--------------|
| [In-market 1] | X,XXX,XXX | High | +20% |
| [In-market 2] | X,XXX,XXX | High | +15% |
| [In-market 3] | X,XXX,XXX | Medium | +5% |

### Google Custom Audiences
| Type | Inputs | Est. Size | Use |
|------|--------|-----------|-----|
| Custom intent | Competitor URLs + keywords | X,XXX,XXX | Search/PMax |
| Custom affinity | Interests + URLs | X,XXX,XXX | Display/YouTube |
| Customer match | Upload CRM email list | [N] | Retargeting |

### YouTube Audience Strategy
- In-market segments: [List]
- Custom intent: People who searched for [keywords]
- Placement targeting: [Relevant YouTube channels]
- Remarketing: Website visitors (Google Ads tag)
```

---

## Step 4: Cross-Platform Overlap Analysis

```markdown
## Audience Overlap Assessment

### Estimated Cross-Platform Reach (Unduplicated)
- Meta-only users: ~XX% of total
- Google-only users: ~XX% of total  
- Both platforms: ~XX% of total

### Recommended Messaging Sequence
1. **Touchpoint 1** (Google Search): Intent-driven — user actively searching
2. **Touchpoint 2** (Meta Feed): Story-driven — build desire/trust
3. **Touchpoint 3** (Retargeting both): Conversion push — offer/urgency
4. **Touchpoint 4** (Email/Meta retargeting): Post-visit follow-up

### Frequency Management Plan
- Meta: Cap at 3.5 per week per user
- Google Display: Cap at 10 per week
- YouTube: Cap at 5 per week
- Combined: Aim for 7-10 brand touchpoints per week in conversion phase
```

---

## Output

```bash
python scripts/sheets_manager.py --action save_audience_research \
  --client [CLIENT] \
  --output reports/output/audience_research_[CLIENT]_[DATE].md
```

Save to: `reports/output/audience_research_[CLIENT]_[DATE].md`
