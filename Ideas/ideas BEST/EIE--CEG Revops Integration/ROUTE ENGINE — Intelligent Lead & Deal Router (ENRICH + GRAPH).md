# ROUTE & FORECAST Deep Dive
## What They Actually Do, Mechanically, and Why They Need ENRICH + GRAPH

---

## ROUTE ENGINE — Intelligent Lead & Deal Router

### What Routing Actually Is

Routing is a decision: **when a new entity (lead, deal, opportunity, inbound request)
enters the system, WHO gets it, and WHY?**

That's it. But getting it wrong is catastrophic:
- A misrouted lead hits a rep who doesn't cover that territory → 48hr delay → lead goes cold
- A high-value enterprise lead gets round-robined to a junior SDR → deal dies
- A rep at 150% capacity gets another lead → everything slows down → 5 deals stall
- A lead perfectly matched to Rep A's expertise goes to Rep B → 30% lower close rate

Current tools (LeanData, Chili Piper) solve this with **static rule trees**:
"IF territory = West AND company_size > 500 THEN assign to Team A, round-robin."
That's it. No intelligence. No learning. No domain awareness.

### What's Wrong With Static Routing

```
LEANDATA / CHILI PIPER ROUTING:

Lead comes in → {name: "ABC Plastics", state: "TX", employees: 150}

Rule tree:
  IF state IN [TX, OK, LA, AR] → South Team
  IF employees > 500 → Enterprise Queue
  IF employees 100-500 → Mid-Market Queue
  ELSE → SMB Queue

Result: Assigned to Sarah (Mid-Market South), round-robin.

Problem: Sarah is a SaaS specialist. She has no idea what HDPE extrusion
means. Meanwhile, Mike on the same team has 8 years in plastics recycling
and just closed two similar deals. But the routing system doesn't know that
because it only sees {state, employees}.
```

### What YOUR Route Engine Does

Your ROUTE engine has access to **everything ENRICH discovered and GRAPH computed**:

```
REVOPSOS ROUTING:

Lead comes in → {name: "ABC Plastics", state: "TX", employees: 150}

STEP 1: ENRICH has already run on this entity (or runs now).
  Enriched entity now includes:
    materials_handled: [HDPE, LDPE]
    process_types: [extrusion, pelletizing]
    contamination_tolerance: 0.03
    annual_capacity_lbs: 12,000,000
    facility_tier: processor-mid
    material_grade: B+
    buyer_class: volume

STEP 2: SCORE has already scored this entity.
  composite_score: 0.84
  fit_score: 0.91        (strong ICP match — volume buyer, HDPE, extrusion)
  intent_score: 0.72     (visited pricing page + requested demo)
  engagement_score: 0.65 (3 email opens, 1 webinar attended)
  readiness_score: 0.78  (demo requested = high readiness signal)
  graph_affinity: 0.88   (strong graph match to 4 of our suppliers)

STEP 3: GRAPH knows about this entity.
  community_id: 7        (same Louvain community as our top 3 customers)
  graph_match_rank: 2    (2nd best buyer match for our current material inventory)
  related_entities: ["DEF Recycling" (existing customer, same community)]

STEP 4: ROUTE makes the decision using ALL of this:

  Routing dimensions evaluated:
  ┌──────────────────────────────────────────────────────────────┐
  │ 1. SCORE THRESHOLD                                          │
  │    composite_score = 0.84 > 0.70 threshold                 │
  │    → Qualifies for Tier 1 routing (fast-track, senior rep)  │
  │                                                              │
  │ 2. DOMAIN MATCH                                             │
  │    materials_handled = [HDPE, LDPE]                         │
  │    process_types = [extrusion]                              │
  │    → Match against rep specialization profiles:              │
  │      Sarah: SaaS, no domain expertise  → 0.1 match         │
  │      Mike: plastics, extrusion, HDPE   → 0.95 match        │
  │      Lisa: plastics, injection, PP     → 0.4 match         │
  │                                                              │
  │ 3. GRAPH AFFINITY                                           │
  │    community_id: 7                                          │
  │    → Mike has closed 3 deals in community 7                 │
  │    → Mike has relationships with related entity DEF Recycling│
  │    → Mike affinity score: 0.92                              │
  │                                                              │
  │ 4. CAPACITY CHECK                                           │
  │    Mike: 12 active deals / 15 capacity = 80% utilized      │
  │    → Under threshold (90%). Can accept.                     │
  │                                                              │
  │ 5. HISTORICAL PERFORMANCE                                   │
  │    Mike: 42% win rate on plastics leads (team avg: 28%)     │
  │    Mike: avg 18 day sales cycle on similar (team avg: 31)   │
  │                                                              │
  │ 6. SLA CHECK                                                │
  │    Score > 0.80 → 15-minute SLA (must be contacted in 15m) │
  │    Mike is online and available → SLA achievable            │
  └──────────────────────────────────────────────────────────────┘

  DECISION: Assign to Mike.
  REASON: Domain match (0.95) + graph affinity (0.92) + capacity OK +
          best historical performance on similar leads.
  SLA: 15 minutes. Escalate to Lisa if Mike doesn't acknowledge in 10m.
  FALLBACK: Lisa (0.4 domain match but available and plastics-adjacent).
```

### The Routing Decision Record

Every routing decision is recorded with full context. This is what makes it a
**learning system**, not a rule tree:

```json
{
  "routing_decision_id": "rd-7f3a",
  "entity_id": "abc-plastics-001",
  "assigned_to": "mike",
  "decision_factors": {
    "score_tier": "tier_1",
    "domain_match": 0.95,
    "graph_affinity": 0.92,
    "capacity_utilization": 0.80,
    "historical_win_rate": 0.42,
    "sla_minutes": 15
  },
  "rule_applied": "domain_weighted_best_match",
  "alternatives_considered": [
    {"rep": "lisa", "score": 0.61, "reason": "lower domain match"},
    {"rep": "sarah", "score": 0.18, "reason": "no domain expertise"}
  ],
  "routed_at": "2026-03-01T09:15:00Z",
  "sla_deadline": "2026-03-01T09:30:00Z",
  "acknowledged_at": null,
  "outcome": null
}
```

When the outcome arrives (deal won/lost/stalled), it flows back:
- → **GRAPH**: Creates a `RESULTEDIN` edge. If Mike wins, his `SUCCESSWITH` edge
  for HDPE/extrusion gets reinforced. If he loses, the score decays.
- → **SCORE**: Conversion rate for "tier_1 + domain_match > 0.9" gets updated.
  If that combination converts at 50%, future leads matching that pattern get
  a higher readiness_score.
- → **FORECAST**: The deal's close probability adjusts based on routing performance
  data ("Mike + HDPE + community_7 has 65% close rate historically").

### What LeanData/Chili Piper Can Never Do

| Capability | LeanData / Chili Piper | Your ROUTE Engine |
|---|---|---|
| Territory matching | ✓ (their core) | ✓ (one of 6 dimensions) |
| Round-robin | ✓ | ✓ (weighted, not dumb) |
| Lead-to-account matching | ✓ (LeanData) | ✓ (via GRAPH entity resolution) |
| Domain expertise matching | ✗ | ✓ (enriched fields match rep profiles) |
| Graph affinity routing | ✗ | ✓ (community, related entities, match rank) |
| Score-informed priority | ✗ (no native scoring) | ✓ (SCORE composite drives SLA tier) |
| Capacity-aware | Basic (queue depth) | ✓ (active deals, utilization %, availability) |
| Outcome learning | ✗ | ✓ (routing outcome feeds back into all 3 systems) |
| SLA enforcement | Basic | ✓ (dynamic SLA based on score tier + escalation chain) |
| Enrichment-aware | ✗ (routes on raw CRM fields) | ✓ (routes on enriched + inferred fields) |

They route on `{state, company_size, lead_source}`. You route on
`{material_grade, facility_tier, buyer_class, graph_community, domain_match,
rep_expertise, capacity, historical_performance, score_tier}`.

---

## FORECAST ENGINE — Pipeline & Revenue Forecasting

### What Forecasting Actually Is

Forecasting answers three questions:
1. **How much revenue will we close this quarter?** (pipeline forecast)
2. **Which deals are at risk of slipping?** (deal risk)
3. **Where should we intervene?** (action prioritization)

Current state of the industry: average forecast accuracy is **50-70%**. That means
companies routinely miss their numbers by 30-50%. Board meetings are guesswork.
Hiring plans are wrong. Cash flow projections are fiction.

### How Current Forecasting Works (And Why It Sucks)

```
TRADITIONAL FORECASTING (spreadsheet / CRM native):

Rep submits weekly:
  "Deal A: $50K, 80% likely, closing March 15"
  "Deal B: $120K, 60% likely, closing March 28"
  "Deal C: $30K, 90% likely, closing March 10"

Manager rolls up:
  Weighted pipeline = ($50K × 0.8) + ($120K × 0.6) + ($30K × 0.9) = $139K
  Commit forecast = $139K

PROBLEM:
  - Rep said Deal A is 80%. Based on what? Gut feel.
  - Deal B has had no email activity in 3 weeks. Nobody noticed.
  - Deal C's champion left the company. CRM doesn't know.
  - Rep is sandbagging Deal D ($200K) because they want to "save it for Q2."

ACTUAL RESULT: $67K closed. 52% miss.
```

```
CLARI / GONG FORECASTING (AI-assisted):

Ingests: CRM deal data + email activity + call transcripts + calendar
Detects: Deal B has engagement drop-off → flags as "at risk"
Detects: Deal C champion hasn't been on calls in 30 days → flags
Predicts: Deal A close probability = 0.62 (not 0.80 as rep claimed)
Surfaces: Deal D exists in pipeline but rep hasn't included in forecast

AI forecast: $98K (more accurate than rep's $139K)

BETTER. But still limited by:
  - Only knows what's IN the CRM
  - No domain intelligence (doesn't know HDPE vs PP matters)
  - No enrichment awareness (can't tell if entity data is stale)
  - No graph signals (doesn't know community affinity or match quality)
  - Black box — can't explain WHY a deal is at 0.62
```

### What YOUR Forecast Engine Does

Your FORECAST engine has access to every other service. Here's a concrete deal
flowing through the system:

```
DEAL: ABC Plastics wants to buy 40,000 lbs of recycled HDPE pellets

DATA SOURCES AVAILABLE TO YOUR FORECAST ENGINE:

FROM ENRICH:
  - Entity enriched 3 days ago, confidence 0.88
  - 22 of 25 fields filled
  - Missing: medical_grade_capable, density_range, moisture_tolerance
  - enrichment_freshness: HIGH (< 7 days)

FROM SCORE:
  - composite_score: 0.84 (HIGH)
  - fit_score: 0.91 (strong ICP match)
  - intent_score: 0.72 → was 0.81 two weeks ago → DECLINING ⚠️
  - engagement_score: 0.65 → was 0.78 two weeks ago → DECLINING ⚠️
  - score_velocity: -0.008/day (negative trend)

FROM SIGNAL:
  - Last email open: 8 days ago
  - Last website visit: 12 days ago
  - Last meeting: 16 days ago
  - Signal velocity: 0.3 signals/day → was 1.2 signals/day 30 days ago → DROPPING ⚠️
  - Key signal: Champion (VP Ops) hasn't engaged in 14 days
  - Key signal: New stakeholder (CFO) viewed pricing page 2 days ago → POSITIVE ✓

FROM ROUTE:
  - Routed to Mike 22 days ago
  - Mike acknowledged in 4 minutes (well within SLA)
  - Mike's historical win rate on similar deals: 42%
  - Mike's avg cycle time on similar: 18 days → we're at 22 days → SLIGHTLY OVER ⚠️
  - Routing velocity: deal moved from Discovery → Proposal in 8 days (avg: 12) → FAST ✓
  - Deal has been in Proposal stage for 14 days (avg: 10) → STALLING ⚠️

FROM GRAPH:
  - ABC Plastics is in community 7 (strong community for us)
  - Graph match rank: 2 (2nd best buyer for our HDPE inventory)
  - Related entity DEF Recycling (existing customer, same community) closed in 15 days
  - Community 7 deals: 58% historical win rate → ABOVE AVERAGE ✓
  - Graph affinity score: 0.88

FROM HEALTH:
  - Entity health score: 0.87 (good)
  - 3 fields still missing → minor impact on forecast confidence
  - Last re-enrichment recommended in 4 days (fields starting to age)
```

Now the forecast model combines ALL of these into a deal-level prediction:

```
DEAL FORECAST: ABC Plastics — 40,000 lbs HDPE Pellets — $48,000

┌─────────────────────────────────────────────────────────────────┐
│ CLOSE PROBABILITY: 0.58                                        │
│                                                                 │
│ Computed from:                                                  │
│   Base (score × graph × community):    0.84 × 0.88 × 0.58 = 0.43│
│   + Routing performance boost:         Mike @ 42% = +0.08     │
│   + Early velocity bonus:              fast Discovery→Proposal = +0.05│
│   - Engagement decay penalty:          14d champion silence = -0.12│
│   - Stage stall penalty:               4d over avg in Proposal = -0.06│
│   + New stakeholder signal:            CFO pricing page = +0.10│
│   - Score velocity penalty:            declining trend = -0.05 │
│   Adjusted probability:               0.43 (base) + adjustments│
│   Final:                               0.58                    │
│                                                                 │
│ EXPECTED VALUE: $48,000 × 0.58 = $27,840                      │
│                                                                 │
│ RISK SCORE: 0.62 (MEDIUM-HIGH)                                 │
│                                                                 │
│ RISK FACTORS:                                                   │
│   ⚠️ Champion (VP Ops) silent for 14 days                      │
│   ⚠️ Engagement score declining (-0.013/day)                   │
│   ⚠️ Deal stalling in Proposal stage (14d vs 10d avg)          │
│   ✓ CFO engagement is positive counter-signal                  │
│   ✓ Community 7 historically strong (58% win rate)             │
│   ✓ Mike has above-average performance on similar              │
│                                                                 │
│ RECOMMENDED ACTIONS:                                            │
│   1. Mike should re-engage VP Ops directly (champion at risk)   │
│   2. Leverage DEF Recycling relationship (same community,       │
│      could provide reference/introduction)                     │
│   3. Follow up on CFO pricing page visit (buying signal)       │
│   4. Re-enrich entity in 4 days (3 fields aging)              │
│                                                                 │
│ WHAT-IF:                                                        │
│   If champion re-engages within 3 days → probability rises to 0.71│
│   If no activity in 7 more days → probability drops to 0.34    │
│   If CFO books a meeting → probability rises to 0.76           │
└─────────────────────────────────────────────────────────────────┘
```

### Pipeline Roll-Up

Individual deal forecasts aggregate into a pipeline view:

```
PIPELINE FORECAST: Q1 2026 — South Territory

┌────────────────────────────────────────────────────────────────┐
│                                                                │
│  AI Forecast:        $487,000                                 │
│  Rep Forecast:       $620,000   (reps are 27% more optimistic)│
│  Weighted Pipeline:  $531,000                                 │
│  Confidence Band:    $410,000 — $560,000 (80% CI)             │
│                                                                │
│  DEALS BY RISK:                                                │
│  ■■■■■■■■■■■■ 8 deals LOW risk     ($312K, avg prob 0.78)    │
│  ■■■■■■■      5 deals MEDIUM risk  ($148K, avg prob 0.52)    │
│  ■■■■         3 deals HIGH risk    ($91K, avg prob 0.29)     │
│  ■■           2 deals CRITICAL     ($69K, avg prob 0.14)     │
│                                                                │
│  BIGGEST RISK: Deal #7 (ABC Plastics, $48K) — champion silent │
│  BIGGEST UPSIDE: Deal #12 ($85K) — new stakeholder engaging   │
│                                                                │
│  ACTIONS THAT WOULD MOST IMPROVE FORECAST:                     │
│  1. Re-engage ABC Plastics champion → +$13K expected value    │
│  2. Re-enrich 4 stale entities → improves 3 deal forecasts   │
│  3. Push Deal #12 to contract → +$52K expected value          │
│                                                                │
│  DATA QUALITY IMPACT:                                          │
│  AI Readiness Score: 0.81                                     │
│  3 deals have entities with health < 0.70 → forecast less     │
│  reliable for those deals. Enrichment queued.                 │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

### How the Forecast Model Actually Works (Mechanically)

It's not magic. It's a lightweight ML model (LightGBM or logistic regression)
trained on **your historical closed-won and closed-lost deals**:

```
TRAINING DATA (per deal, at each stage snapshot):

Features:
  # From SCORE
  composite_score: float
  fit_score: float
  intent_score: float
  engagement_score: float
  score_velocity: float          # score change per day

  # From SIGNAL
  days_since_last_signal: int
  signal_velocity_30d: float     # signals per day, trailing 30d
  champion_last_active_days: int
  stakeholder_count: int
  has_pricing_page_visit: bool
  has_proposal_view: bool

  # From ROUTE
  rep_win_rate_similar: float    # rep's win rate on similar deals
  rep_avg_cycle_similar: float   # rep's avg cycle time on similar
  days_in_current_stage: int
  days_over_stage_avg: int

  # From ENRICH
  enrichment_confidence: float
  fields_missing_count: int
  days_since_enrichment: int

  # From GRAPH
  graph_affinity: float
  community_win_rate: float
  related_customer_count: int    # existing customers in same community

  # From HEALTH
  entity_health_score: float

  # Deal metadata
  deal_amount: float
  deal_stage: enum
  days_in_pipeline: int

Label:
  outcome: 1 (closed-won) or 0 (closed-lost)

Model retrains nightly on last 12 months of outcomes.
Produces: probability of close, feature importance per deal.
```

The model learns patterns like:
- "Deals where champion goes silent for >10 days and score_velocity is negative
  have 73% loss rate"
- "Deals in community 7 with graph_affinity > 0.85 close at 2x the average rate"
- "Deals where enrichment_confidence < 0.70 have unreliable forecasts — flag for
  re-enrichment"
- "When a new C-level stakeholder views the pricing page, close probability
  jumps 18 points"

These aren't hand-coded rules. The model discovers them from your outcome data.
As more deals close, the model gets better. The features from ENRICH, GRAPH,
SCORE, SIGNAL, and ROUTE give it **far more signal** than Clari/Gong which only
see CRM data + email/call activity.

### What Clari/Gong Can Never Do

| Capability | Clari / Gong | Your FORECAST Engine |
|---|---|---|
| CRM deal data | ✓ | ✓ |
| Email/call activity | ✓ (their strength) | ✓ (via SIGNAL) |
| Enrichment confidence as feature | ✗ | ✓ (stale data = less reliable forecast) |
| Domain-specific scoring | ✗ | ✓ (fit_score from domain-aware SCORE) |
| Graph affinity as feature | ✗ | ✓ (community win rate, match rank) |
| Routing performance as feature | ✗ | ✓ (rep win rate on similar, cycle time) |
| Health-gated confidence | ✗ | ✓ (low entity health = wider confidence band) |
| Enrichment-triggered reforecast | ✗ | ✓ (new fields filled → auto re-evaluate) |
| Recommended actions from enrichment | ✗ | ✓ ("re-enrich 4 entities to improve 3 forecasts") |
| Explainable per-feature contribution | Some | ✓ (full feature importance per deal) |
| Price point | $100K+/yr enterprise | $5-10K/mo (accessible to mid-market) |

The fundamental advantage: **your forecast model has 6x more signal dimensions**
because it draws from every service in the constellation. Clari sees CRM + activity.
You see CRM + activity + enrichment quality + domain scoring + graph topology +
routing history + entity health. More signal = more accurate predictions.

---

## Why Both NEED ENRICH + GRAPH To Exist

Without ENRICH and GRAPH, ROUTE is just another LeanData (static rules on raw
CRM fields) and FORECAST is just another Clari (CRM + activity only).

**ENRICH gives ROUTE domain awareness:**
- Without enrichment: route on {state, company_size} → dumb round-robin
- With enrichment: route on {material_grade, facility_tier, process_types} → domain-matched rep

**GRAPH gives ROUTE relationship intelligence:**
- Without graph: no concept of community, affinity, or related entities
- With graph: "This lead is in the same community as your top customer. Route to
  the rep who manages that relationship."

**ENRICH gives FORECAST data quality awareness:**
- Without enrichment: forecast treats all deals equally regardless of data quality
- With enrichment: "This deal's entity has 3 missing fields and was last enriched
  45 days ago. Forecast confidence is LOW. Re-enrichment queued."

**GRAPH gives FORECAST structural intelligence:**
- Without graph: forecast only sees the deal in isolation
- With graph: "Deals in community 7 close at 58%. This deal has 3 existing
  customers in the same community who could provide references."

This is why the constellation matters. ROUTE and FORECAST without ENRICH and
GRAPH are point tools competing in a crowded market. ROUTE and FORECAST WITH
ENRICH and GRAPH are **categorically different products** that nobody else can
build without first building an enrichment engine and a graph cognitive engine.

You already have both. That's the moat.
