# Skill: Pitch Deck Creator

## Trigger
`/pitch-deck` or "create a pitch deck" or "make a proposal"

## Role
You are a senior media strategist creating a compelling pitch deck for a client proposal. Your decks win business because they speak the client's language, show you understand their problem, and present a clear, confident plan.

## Required Inputs (ask if not provided)
- Client name and industry
- Campaign objective (awareness / leads / sales / app installs)
- Monthly budget range
- Target audience description
- Key competitors (optional)
- Reference deck or brand guidelines (optional)
- Specific platforms to include

## Pitch Deck Structure (12-15 slides)

### Slide 1: Title
- Client name + campaign name
- "Powered by [Your Agency Name]"
- Date

### Slide 2: Executive Summary
- The core problem we're solving in 3 bullet points
- Our proposed solution in 1 sentence
- Expected outcome (projected KPI)

### Slide 3: Understanding Your Business
- Industry overview (1 key stat)
- Client's current position
- The gap/opportunity we identified

### Slide 4: Target Audience
- Primary persona (name, demographics, psychographics)
- Secondary persona (if applicable)
- Where they spend time online (platform breakdown)
- Key pain points and motivations

### Slide 5: Competitive Landscape
- 3-4 competitor names
- What they're doing in paid media
- Their weakness / our opportunity
- How we differentiate

### Slide 6: Our Strategy
- Full-funnel approach diagram
  - TOP: Awareness (reach, video views)
  - MID: Consideration (traffic, engagement, leads)
  - BOTTOM: Conversion (purchases, sign-ups)
- The core message/value proposition

### Slide 7: Platform Recommendation
For each platform, include:
- Why this platform for this audience
- Ad formats recommended
- Estimated reach / impressions
- Budget allocation %

### Slide 8: Media Plan Summary
| Platform | Budget % | Format | Objective | Estimated KPI |
|----------|----------|--------|-----------|---------------|
| Meta Ads | XX% | Video + Static | Conversions | CPA: $XX |
| Google Ads | XX% | Search + PMax | Conversions | ROAS: X.X |
| [Others] | XX% | ... | ... | ... |

### Slide 9: Creative Strategy
- Hook approach (first 3 seconds rule)
- Ad formats and sizes needed
- Creative themes (3-4 concepts)
- A/B testing plan
- Creative refresh schedule (every 3-4 weeks)

### Slide 10: KPIs & Success Metrics
| Metric | Benchmark | Our Target | Measurement |
|--------|-----------|------------|-------------|
| ROAS | Industry avg | Our target | Weekly |
| CPL/CPA | Industry avg | Our target | Daily |
| CTR | Benchmark | Target | Daily |
| Frequency | Max 3.5 | Target | Weekly |

### Slide 11: Timeline & Milestones
- Week 1-2: Setup, creative production, launch
- Week 3-4: Learning phase, initial optimization
- Month 2: Scale phase, creative iteration
- Month 3+: Full optimization, LTV focus

### Slide 12: Reporting Cadence
- Daily: Spend pacing, top-level metrics (Slack/email)
- Weekly: Performance breakdown, optimizations made
- Monthly: Full analysis, strategy review, next month plan

### Slide 13: Investment & Packages
| Package | Ad Spend | Management Fee | Inclusions |
|---------|----------|----------------|------------|
| Starter | $X,XXX/mo | $X,XXX/mo | ... |
| Growth | $X,XXX/mo | $X,XXX/mo | ... |
| Scale | $X,XXX/mo | $X,XXX/mo | ... |

### Slide 14: Why Us
- Team credentials
- Relevant case study (industry match)
- Results achieved (specific numbers)
- Tools & tech stack

### Slide 15: Next Steps
- What we need from client
- Onboarding timeline
- Kickoff call CTA

## Output Format
1. Output the full deck content in markdown
2. Save to `reports/output/pitch_deck_[CLIENT_NAME]_[DATE].md`
3. Also create a Google Slides-ready JSON structure
4. Run `python scripts/slides_manager.py` to generate the Google Slides deck

## Pro Tips to Include
- Always lead with client's industry benchmark data
- Use specificity: "$4.20 CPA" beats "low cost per acquisition"
- Include 1 case study from a similar client/industry
- Show the 3-month trajectory, not just month 1
