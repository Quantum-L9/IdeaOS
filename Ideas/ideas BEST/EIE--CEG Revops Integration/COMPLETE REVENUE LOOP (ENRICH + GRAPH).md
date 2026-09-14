# RevOpsOS v1.0.0 — Full Revenue Loop Spec
## From Enriched Lead to Closed Deal to Refined Targeting
### L9 Constellation Node | PacketEnvelope-Native | Graph-Fed

---

## The Revenue Loop

```
     ┌──────────────────────────────────────────────────────────────────┐
     │                    THE COMPLETE REVENUE LOOP                     │
     │                                                                  │
     │   BUY LEADS ──► ENRICH ──► SCORE ──► ROUTE ──► OUTREACH        │
     │       ▲                                            │             │
     │       │                                            ▼             │
     │   TARGETING   ◄── INSIGHTS  ◄── METRICS ◄── ONBOARD ◄── CLOSE  │
     │   REFINEMENT      ENGINE        ENGINE      ENGINE     ENGINE   │
     │                                                                  │
     │   Every step produces graph data.                               │
     │   Every step consumes graph data.                               │
     │   The loop tightens with every revolution.                      │
     └──────────────────────────────────────────────────────────────────┘
```

The dollar-generating path is 6 execution services that sit downstream of
ENRICH → SCORE → ROUTE (already spec'd). Each service:

1. Consumes the enriched, scored, routed entity substrate
2. Executes a revenue action (outreach, negotiate, close, onboard, measure)
3. Produces PacketEnvelope events that feed back into the graph
4. Creates/reinforces/decays edges that make every other service smarter
5. Emits signals that refine lead purchasing and targeting upstream

---

## Service Map — The 13-Star Constellation

```
SUBSTRATE LAYER (built / spec'd):
  ★ ENRICH ............. Entity enrichment engine          [EXISTS]
  ★ GRAPH .............. Cognitive matching engine          [EXISTS]
  ★ SCORE .............. Lead & deal scoring                [SPEC'D]
  ★ ROUTE .............. Intelligent routing                [SPEC'D]
  ★ SIGNAL ............. Engagement capture                 [SPEC'D]
  ★ HEALTH ............. Data health monitor                [SPEC'D]

EXECUTION LAYER (this spec):
  ★ OUTREACH ........... Sequenced multi-channel outreach   [NEW]
  ★ NEGOTIATE .......... AI-assisted deal negotiation       [NEW]
  ★ CLOSE .............. Deal closing & contract execution  [NEW]
  ★ ONBOARD ............ Customer onboarding & activation   [NEW]
  ★ METRICS ............ Revenue analytics & attribution    [NEW]
  ★ INSIGHTS ........... Pattern discovery & recommendations[NEW]
  ★ TARGETING .......... Lead source optimization & ICP     [NEW]
```

---

## ★ OUTREACH — Sequenced Multi-Channel Outreach Engine

### Problem
Rep gets a routed lead. Now what? They manually draft emails, make calls,
check LinkedIn — with zero context from enrichment or graph. Existing tools
(Outreach.io, Salesloft, Apollo sequences) run generic sequences with
mail-merge personalization that everyone ignores.

### What It Does

Takes a routed entity (from ROUTE) with full enrichment (from ENRICH) and
graph context (from GRAPH), and executes a **domain-intelligent outreach
sequence** where every touchpoint is informed by what the system KNOWS
about this entity.

### Mechanical Flow

```
ROUTE assigns Lead → OUTREACH

STEP 1: SEQUENCE SELECTION
  Inputs consumed:
    - ENRICH: entity fields (materials_handled, process_types, facility_tier,
              annual_capacity, certifications)
    - SCORE:  composite=0.84, fit=0.91, intent=0.72, engagement=0.65
    - GRAPH:  community_id=7, match_rank=2, related_customers=[DEF Recycling]
    - ROUTE:  assigned_rep=Mike, domain_match=0.95

  Sequence engine selects:
    Template: "high_fit_warm_community" (fit>0.8 + community has existing customers)
    Channel mix: email(3) → LinkedIn(1) → call(1) → email(2) → call(1)
    Cadence: Day 0, 2, 4, 5, 7, 10, 14, 21
    Personalization depth: HIGH (enriched fields available)

STEP 2: MESSAGE GENERATION (per touchpoint)
  Day 0 — Email #1:
    Context injected:
      - "We supply recycled HDPE pellets to processors in your region"
        (from: ENRICH.materials_handled, ENRICH.facility_tier)
      - "Your neighbor DEF Recycling has been working with us for 8 months"
        (from: GRAPH.related_customers + GRAPH.community_id)
      - "Based on your extrusion capacity, we typically see 12-15% cost
        savings on virgin resin replacement"
        (from: ENRICH.process_types + KB domain knowledge)

    NOT generated:
      - "Hi {first_name}, I noticed your company..."  ← generic Clay-style
      - "Reaching out because..."  ← template spam

    Generated as: Domain-specific, context-rich, referencing real
    relationships and real operational details that only someone who
    UNDERSTANDS this entity's business would know.

STEP 3: EXECUTION & SIGNAL CAPTURE
  Each touchpoint:
    - Fires via channel API (email provider, LinkedIn API, dialer)
    - Captures response signal (open, click, reply, connect, answer)
    - Emits PacketEnvelope: {action: "outreach_touchpoint", entity_id,
      channel, touchpoint_index, response, timestamp}
    - Signal → SIGNAL service (updates engagement_score)
    - Signal → GRAPH (creates CONTACTED edge with response data)

STEP 4: ADAPTIVE SEQUENCING
  After each touchpoint, the sequence adapts:
    - Email opened but no reply → escalate to call (skip LinkedIn)
    - LinkedIn connected → switch to LinkedIn DM sequence
    - Replied with objection → pause sequence, trigger NEGOTIATE
    - No response after 3 touches → reduce cadence, lower priority
    - Replied positively → pause sequence, trigger meeting booking
    - Meeting booked → exit sequence, create Deal, enter NEGOTIATE
```

### Data Model

```yaml
service: revopsos-outreach-engine
stack: FastAPI, PostgreSQL, Redis (queue)
chassis: L9 standard (POST /v1/execute, action: outreach.*)

models:
  SequenceTemplate:
    template_id: str
    name: str
    selection_criteria:  # when to use this template
      min_fit_score: float
      max_fit_score: float
      has_community_customers: bool
      entity_tier: enum[high_value, mid_market, smb]
      domain_tags: list[str]  # ["plastics", "extrusion", "recycling"]
    touchpoints: list[Touchpoint]
    adaptive_rules: list[AdaptiveRule]

  Touchpoint:
    index: int
    day_offset: int
    channel: enum[email, linkedin, call, sms]
    message_template: str  # Jinja2 with enrichment field placeholders
    enrichment_fields_required: list[str]  # fields needed for personalization
    graph_context_required: list[str]  # ["related_customers", "community_id"]
    fallback_if_missing: str  # generic version if enrichment incomplete

  Sequence:
    sequence_id: uuid
    entity_id: str
    rep_id: str
    template_id: str
    status: enum[active, paused, completed, converted, exhausted]
    current_touchpoint_index: int
    touchpoint_results: list[TouchpointResult]
    created_at: datetime
    next_touchpoint_at: datetime
    adaptive_modifications: list[str]  # log of rule firings

  TouchpointResult:
    touchpoint_index: int
    channel: str
    sent_at: datetime
    response: enum[no_response, opened, clicked, replied, connected,
                   answered, objection, positive, meeting_booked]
    response_at: datetime | null
    message_hash: str  # for A/B tracking
    enrichment_fields_used: list[str]
    graph_context_used: dict

actions:
  outreach.start:
    input: {entity_id, rep_id, routing_decision_id}
    output: Sequence
    consumes: ENRICH fields, SCORE record, GRAPH context, ROUTE decision
    produces: PacketEnvelope(outreach.sequence.started)

  outreach.execute_touchpoint:
    input: {sequence_id}
    output: TouchpointResult
    produces: PacketEnvelope(outreach.touchpoint.executed)
              → SIGNAL (engagement event)
              → GRAPH (CONTACTED edge)

  outreach.adapt:
    input: {sequence_id, touchpoint_result}
    output: {modifications: list[str], next_action: str}
    produces: PacketEnvelope(outreach.sequence.adapted)

  outreach.convert:
    input: {sequence_id, conversion_type: enum[meeting, deal, referral]}
    output: {deal_id | meeting_id}
    produces: PacketEnvelope(outreach.sequence.converted)
              → GRAPH (CONVERTEDFROM edge: Sequence → Deal)
```

### Graph Edges Created

```
New edges produced by OUTREACH:

(Rep)-[CONTACTED {channel, response, touchpoint_index, sent_at}]->(Entity)
  Decay: 30 days. Recent contacts suppress duplicate outreach.

(Entity)-[RESPONDED_TO {response_type, latency_seconds}]->(Sequence)
  Permanent. Which sequences get responses from which entity types.

(Sequence)-[CONVERTED_TO {conversion_type, touchpoints_to_convert}]->(Deal)
  Permanent. How many touches to convert, which template, which channels.

(Entity)-[REFERRED_BY {referrer_entity_id, community_id}]->(Entity)
  Created when graph context (related_customer) is used in outreach AND
  the entity converts. Proves community-based outreach works.

(SequenceTemplate)-[EFFECTIVE_FOR {conversion_rate, avg_touches}]->(EntitySegment)
  Rebuilt nightly. Which templates work for which segments.
```

### Feedback Loops

| From → To | What Flows | Impact |
|---|---|---|
| OUTREACH → SIGNAL | Every touchpoint response | Updates engagement_score in real-time |
| OUTREACH → GRAPH | CONTACTED edges | Prevents duplicate outreach, tracks rep-entity history |
| OUTREACH → SCORE | Response patterns | Positive responses boost intent_score |
| OUTREACH → INSIGHTS | Template effectiveness data | Discovers which enrichment fields drive responses |
| GRAPH → OUTREACH | Related customers, community | Powers community-based personalization |
| ENRICH → OUTREACH | Domain-specific entity fields | Powers domain-intelligent messaging |
| SCORE → OUTREACH | Score tiers | Determines sequence aggressiveness |

---

## ★ NEGOTIATE — AI-Assisted Deal Negotiation Engine

### Problem
Once a lead responds and becomes a deal, pricing negotiation is entirely
manual. Reps guess at pricing, give away margin unnecessarily, or price too
high and lose deals. No system connects pricing to the enriched entity's
actual capabilities, market position, or graph-derived competitive context.

### What It Does

Provides **AI-assisted negotiation intelligence** for every active deal,
powered by enriched entity data, graph relationships, and historical
transaction outcomes.

### Mechanical Flow

```
Deal created (from OUTREACH conversion or manual) → NEGOTIATE activates

INPUTS CONSUMED:
  FROM ENRICH:
    - Entity fields: annual_capacity=12M_lbs, materials=[HDPE,LDPE],
      process_types=[extrusion], facility_tier=processor-mid
    - Enrichment confidence: 0.88

  FROM GRAPH:
    - Historical transactions: entity bought HDPE at $0.42/lb avg (last 6mo)
    - Community pricing: community_7 avg HDPE price = $0.45/lb
    - Competitor edges: entity also buys from [CompetitorX, CompetitorY]
    - Volume history: 3 transactions, avg 15,000 lbs, trending up
    - Quality history: 0 rejections, avg quality_grade 0.87

  FROM SCORE:
    - fit_score: 0.91 (strong match — high value, don't lose this one)
    - engagement_score: 0.85 (actively engaged — has leverage but interested)

  FROM METRICS (if available):
    - Our margin on HDPE: $0.08/lb avg
    - This entity's lifetime value projection: $48K/year
    - Cost to acquire replacement entity at this tier: $2,400

NEGOTIATE PRODUCES:

  1. PRICING RECOMMENDATION:
     ┌─────────────────────────────────────────────────┐
     │ DEAL: ABC Plastics — 40,000 lbs HDPE Pellets    │
     │                                                   │
     │ Recommended price: $0.44/lb                      │
     │ Floor price:       $0.39/lb (min margin)         │
     │ Anchor price:      $0.48/lb (opening ask)        │
     │ Market reference:  $0.45/lb (community avg)      │
     │                                                   │
     │ RATIONALE:                                        │
     │ • Entity's historical avg: $0.42 (below market)  │
     │ • Community avg: $0.45                            │
     │ • Entity volume trending UP (+20% QoQ)           │
     │ • Zero rejections = low risk = worth discount     │
     │ • Competitor pricing est: $0.43-0.46              │
     │ • Recommended: $0.44 (under market, rewards       │
     │   reliability, retains volume growth trajectory)  │
     │                                                   │
     │ IF THEY COUNTER:                                  │
     │ • At $0.40: Accept if ≥50K lbs commitment        │
     │ • At $0.38: Counter $0.41 + volume guarantee     │
     │ • Below $0.38: Walk. Replacement cost is $2,400  │
     │   but margin at $0.37 = negative over 3 deals    │
     └─────────────────────────────────────────────────┘

  2. NEGOTIATION PLAYBOOK (per-deal):
     - Leverage points: zero rejections, community references,
       volume growth trend
     - Risk factors: competitor X is aggressive on price, entity
       has alternatives
     - Concession strategy: price → volume lock → payment terms → delivery
     - Walk-away point: $0.39/lb (below = negative margin at their volume)
     - Urgency signals: entity's last purchase was 45 days ago
       (approaching reorder cycle based on their capacity)

  3. REAL-TIME COUNTER ANALYSIS:
     When rep enters a counter-offer from the buyer:
     Input: "They offered $0.40/lb for 35,000 lbs"
     Output:
       - Margin at this price: $0.04/lb = $1,400 total
       - vs. recommended: $0.04/lb × 40K = $1,600 (lost $200 + 5K lbs)
       - Counter-recommendation: "Accept at $0.41 for 40K lbs.
         Reference DEF Recycling's similar deal at $0.43.
         Offer net-30 → net-45 as sweetener if needed."
```

### Data Model

```yaml
service: revopsos-negotiate-engine
stack: FastAPI, PostgreSQL
chassis: L9 standard

models:
  NegotiationContext:
    deal_id: str
    entity_id: str
    product_type: str  # "HDPE pellets"
    quantity: float
    unit: str  # "lbs"
    enrichment_snapshot: dict  # frozen enrichment at negotiation start
    graph_context: dict  # community pricing, competitor edges, history
    score_snapshot: dict

  PricingRecommendation:
    deal_id: str
    anchor_price: float
    recommended_price: float
    floor_price: float
    market_reference: float
    rationale: list[str]
    counter_strategies: list[CounterStrategy]
    walk_away_point: float
    confidence: float
    generated_at: datetime

  CounterStrategy:
    their_price_range: [float, float]
    our_response: str
    conditions: list[str]  # "if volume >= 50K", "if payment net-30"
    expected_outcome: str

  NegotiationRound:
    round_id: uuid
    deal_id: str
    round_number: int
    our_offer: float
    their_counter: float | null
    our_response: float | null
    concessions_made: list[str]  # "extended payment terms", "free delivery"
    outcome: enum[pending, accepted, countered, rejected, walked]
    round_at: datetime

  NegotiationOutcome:
    deal_id: str
    final_price: float
    final_quantity: float
    rounds_count: int
    total_concessions: list[str]
    margin_achieved: float
    margin_vs_recommended: float  # +/- from recommendation
    time_to_close_days: int
    outcome: enum[won, lost, walked, expired]

actions:
  negotiate.analyze:
    input: {deal_id}
    output: PricingRecommendation
    consumes: ENRICH, GRAPH, SCORE, METRICS

  negotiate.counter:
    input: {deal_id, their_offer, their_conditions}
    output: {recommended_response, margin_analysis, alternative_offers}

  negotiate.record_round:
    input: NegotiationRound
    produces: PacketEnvelope(negotiate.round.recorded)
              → GRAPH (NEGOTIATED_WITH edge)

  negotiate.close:
    input: {deal_id, final_terms}
    output: NegotiationOutcome
    produces: PacketEnvelope(negotiate.deal.closed)
              → GRAPH (TRANSACTED_WITH edge update)
              → METRICS (margin data)
              → INSIGHTS (negotiation pattern data)
```

### Graph Edges Created

```
(Rep)-[NEGOTIATED_WITH {rounds, final_price, margin, outcome}]->(Entity)
  Permanent. Full negotiation history per rep-entity pair.

(Entity)-[PRICESENSITIVE_TO {elasticity, floor_observed, ceiling_observed}]->(Product)
  Rebuilt from negotiation history. How price-sensitive is this entity for this product?

(Entity)-[COMPETITIVE_WITH {competitor_id, price_differential}]->(Competitor)
  Created when negotiation reveals competitor pricing. Enriches competitive graph.

(Product)-[MARKET_PRICED_AT {community_avg, stddev, last_30d_trend}]->(Market)
  Rebuilt nightly from transaction outcomes. Living market pricing index.
```

---

## ★ CLOSE — Deal Closing & Contract Execution Engine

### What It Does

Manages the close-to-contract pipeline: proposal generation, approval workflows,
e-signature, payment term setup, and deal finalization. Every close event creates
the richest graph data in the entire constellation — actual transaction outcomes.

```yaml
service: revopsos-close-engine
stack: FastAPI, PostgreSQL
chassis: L9 standard

models:
  Proposal:
    proposal_id: uuid
    deal_id: str
    entity_id: str
    line_items: list[LineItem]  # product, quantity, unit_price, total
    payment_terms: str  # "net-30", "net-45", "COD"
    delivery_terms: str
    validity_days: int
    negotiation_context_id: str  # link to NEGOTIATE
    generated_from: str  # "negotiate.close" or "manual"
    status: enum[draft, sent, viewed, signed, expired, rejected]
    sent_at: datetime | null
    viewed_at: datetime | null
    signed_at: datetime | null

  ClosedDeal:
    deal_id: str
    entity_id: str
    rep_id: str
    proposal_id: str
    total_value: float
    margin: float
    margin_pct: float
    products: list[str]
    payment_terms: str
    delivery_date: datetime
    close_date: datetime
    days_in_pipeline: int
    touchpoints_to_close: int  # from OUTREACH
    negotiation_rounds: int  # from NEGOTIATE
    source: str  # which lead source (Clay, Apollo, inbound, referral)
    source_cost: float  # what we paid for this lead
    roi: float  # deal_value / source_cost

actions:
  close.generate_proposal:
    input: {deal_id, negotiation_outcome_id}
    output: Proposal
    consumes: NEGOTIATE outcome, ENRICH entity data

  close.track_proposal:
    input: {proposal_id, event: enum[sent, viewed, signed, rejected]}
    produces: PacketEnvelope(close.proposal.{event})
              → SIGNAL (proposal view = high intent signal)

  close.finalize:
    input: {deal_id, signed_proposal_id}
    output: ClosedDeal
    produces: PacketEnvelope(close.deal.finalized)
              → GRAPH (TRANSACTED_WITH edge — the MOST VALUABLE edge)
              → GRAPH (SUCCESSWITH reinforcement)
              → METRICS (revenue recorded)
              → ONBOARD (trigger onboarding)
              → TARGETING (source ROI data)
```

### Graph Edges Created — THE MONEY EDGES

```
(Facility)-[TRANSACTED_WITH {price, quantity, product, margin, date}]->(Facility)
  PERMANENT. The most valuable edge in the entire graph. Every transaction
  reinforces matching accuracy, pricing intelligence, and community structure.

(Facility)-[SUCCESSWITH {txn_count++, avg_quality_grade, last_success_at}]->(Grade)
  REINFORCED on every close. The 14-gate matching engine gets smarter.

(Rep)-[CLOSED {deal_value, margin, days_to_close, touchpoints}]->(Entity)
  Permanent. Rep performance data per entity type. Feeds ROUTE assignment.

(LeadSource)-[PRODUCED {deal_count, total_revenue, avg_roi, conversion_rate}]->(EntitySegment)
  Rebuilt nightly. Which lead sources produce revenue for which segments.
  THIS IS THE EDGE THAT TELLS YOU WHAT LEADS TO KEEP BUYING.
```

---

## ★ ONBOARD — Customer Onboarding & Activation Engine

### What It Does

After close, ensures the customer is activated and the first transaction succeeds.
Failed onboarding = churn = wasted pipeline. Successful onboarding = the first
REAL outcome data that proves the entire loop works.

```yaml
service: revopsos-onboard-engine
stack: FastAPI, PostgreSQL
chassis: L9 standard

models:
  OnboardingPlan:
    plan_id: uuid
    deal_id: str
    entity_id: str
    milestones: list[Milestone]
    assigned_to: str  # CS rep or account manager
    status: enum[not_started, in_progress, completed, stalled, churned]
    started_at: datetime
    target_completion: datetime
    first_transaction_at: datetime | null

  Milestone:
    name: str  # "account_setup", "first_order", "quality_check", "reorder"
    status: enum[pending, completed, skipped, failed]
    completed_at: datetime | null
    outcome_data: dict  # transaction details, quality results, etc.
    days_from_close: int  # expected days after deal close

  ActivationEvent:
    entity_id: str
    event_type: enum[first_order_placed, first_order_received,
                     quality_approved, quality_rejected, reorder_placed,
                     payment_received, support_ticket, churn_signal]
    event_data: dict
    event_at: datetime

actions:
  onboard.create_plan:
    input: {deal_id}
    consumes: CLOSE deal data, ENRICH entity data, GRAPH match context
    output: OnboardingPlan

  onboard.record_event:
    input: ActivationEvent
    produces: PacketEnvelope(onboard.activation.{event_type})
              → GRAPH:
                first_order_placed → TRANSACTED_WITH edge (real transaction!)
                quality_approved → SUCCESSWITH reinforced
                quality_rejected → REJECTEDMATERIALFROM edge (negative signal)
                reorder_placed → TRANSACTED_WITH (2nd edge — HUGE signal)
                churn_signal → decay all edges for this entity

  onboard.check_health:
    input: {entity_id}
    output: {activation_score, risk_factors, recommended_actions}
```

### Graph Edges Created

```
(Entity)-[ACTIVATED {days_to_first_order, quality_result, onboard_score}]->(Deal)
  Did the close actually result in real business? Feeds CLOSE success metrics.

(Entity)-[REORDERED {reorder_count, avg_reorder_interval, trend}]->(Product)
  The strongest signal of product-market fit. Reorders prove the match was right.

(Entity)-[CHURNED {reason, days_active, total_value_before_churn}]->(Product)
  Negative signal. Feeds INSIGHTS to identify churn patterns and TARGETING
  to avoid similar leads.
```

---

## ★ METRICS — Revenue Analytics & Attribution Engine

### What It Does

Aggregates data from EVERY other service into a unified revenue analytics layer.
Answers: "What's working, what's not, and where's the money coming from?"

```yaml
service: revopsos-metrics-engine
stack: FastAPI, PostgreSQL (materialized views)
chassis: L9 standard

computed_metrics:

  # Per-lead-source metrics (powers TARGETING)
  lead_source_roi:
    formula: total_revenue_from_source / total_cost_of_source
    dimensions: [source, segment, time_period, rep]
    source_data: CLOSE.source + CLOSE.source_cost + CLOSE.total_value
    graph_edge: (LeadSource)-[PRODUCED]->(EntitySegment)

  # Per-sequence-template metrics (powers OUTREACH)
  outreach_effectiveness:
    formula: conversions / sequences_started
    dimensions: [template, segment, channel, rep]
    sub_metrics:
      - open_rate (per channel)
      - reply_rate (per channel)
      - meeting_rate (per template)
      - avg_touchpoints_to_convert
      - enrichment_field_impact (which fields correlate with response)

  # Per-negotiation metrics (powers NEGOTIATE)
  negotiation_efficiency:
    formula: margin_achieved / margin_recommended
    dimensions: [rep, entity_tier, product, community]
    sub_metrics:
      - avg_rounds_to_close
      - concession_rate (how often we give ground)
      - walk_away_rate
      - counter_accuracy (how close was our recommendation?)

  # Per-rep metrics (powers ROUTE)
  rep_performance:
    formula: composite of win_rate, avg_cycle, margin_efficiency, activation_rate
    dimensions: [rep, segment, product, community]
    feeds: ROUTE assignment weights

  # Pipeline velocity
  pipeline_velocity:
    formula: (qualified_deals × win_rate × avg_deal_size) / avg_cycle_days
    segments: [by_source, by_rep, by_product, by_community]

  # Customer lifetime metrics (powers ONBOARD + TARGETING)
  customer_ltv:
    formula: avg_order_value × reorder_frequency × avg_lifespan
    segments: [by_source, by_segment, by_community, by_product]
    feeds: TARGETING (which lead profiles produce highest LTV?)

  # THE META-METRIC: Cost of Revenue per Dollar
  cost_per_revenue_dollar:
    formula: (lead_cost + enrichment_cost + outreach_cost + rep_time_cost) / revenue
    dimensions: [source, segment, product]
    this_is: the number that tells you exactly where to invest
```

### Graph Edges Created

```
(LeadSource)-[ROI_FOR {roi, conversion_rate, avg_ltv, sample_size}]->(EntitySegment)
  Rebuilt weekly. THE strategic edge. Answers "should I buy more of these leads?"

(Rep)-[PERFORMS_AT {win_rate, avg_cycle, margin_pct, activation_rate}]->(EntitySegment)
  Rebuilt weekly. Who's best at what? Feeds ROUTE.

(SequenceTemplate)-[CONVERTS_AT {rate, avg_touches, best_channel}]->(EntitySegment)
  Rebuilt weekly. Which outreach approach works for which entities? Feeds OUTREACH.

(Product)-[MARGINS_AT {avg_margin, trend, community_variance}]->(Market)
  Rebuilt weekly. Pricing intelligence. Feeds NEGOTIATE.
```

---

## ★ INSIGHTS — Pattern Discovery & Recommendations Engine

### What It Does

Consumes graph topology + metrics data and discovers **non-obvious patterns**
that humans would miss. This is where the constellation becomes intelligent.

```yaml
service: revopsos-insights-engine
stack: FastAPI, PostgreSQL, scikit-learn
chassis: L9 standard

insight_types:

  1. ICP_REFINEMENT:
     "Entities with [extrusion + HDPE + >5M lbs capacity + food_grade] convert
      at 3.2x the average rate and have 2.1x LTV. Your current Clay filters
      don't include food_grade. Add it."
     Source: GRAPH communities × METRICS conversion data × ENRICH field analysis

  2. SEQUENCE_OPTIMIZATION:
     "Template 'high_fit_warm_community' converts at 34% when the first email
      references a specific related customer by name. Without the reference: 12%.
      Graph context is 2.8x more effective than generic personalization."
     Source: OUTREACH template data × GRAPH related_customer edges

  3. PRICING_INTELLIGENCE:
     "Community 7 is willing to pay $0.03/lb above market avg for guaranteed
      contamination levels <2%. Community 4 is pure price-driven. Adjust
      negotiation strategy by community."
     Source: NEGOTIATE outcomes × GRAPH community × ENRICH contamination fields

  4. REP_COACHING:
     "Mike closes 42% of plastics deals but only 18% of chemicals deals.
      Lisa closes 38% of chemicals but 22% of plastics. Swap their routing
      assignments for cross-domain leads."
     Source: METRICS rep_performance × ROUTE assignment history

  5. CHURN_PREDICTION:
     "Entities that go >60 days between reorders after onboarding have 78%
      churn probability. 4 entities are currently at 52 days. Trigger
      re-engagement sequence."
     Source: ONBOARD reorder_interval × METRICS customer_ltv

  6. LEAD_SOURCE_INTELLIGENCE:
     "Clay leads from 'plastics recycler' filter with >200 employees have
      14% conversion rate. Same filter with 50-200 employees: 31% conversion
      AND 1.8x LTV. Shift budget to smaller companies."
     Source: METRICS lead_source_roi × CLOSE source data × ENRICH entity profiles

  7. GRAPH_TOPOLOGY_OPPORTUNITIES:
     "Community 12 has 8 entities we've never contacted. Based on community
      similarity to Community 7 (our strongest), expected conversion rate is
      28%. These 8 entities represent ~$180K annual revenue opportunity."
     Source: GRAPH community detection × GRAPH COLOCATEDWITH × METRICS community data

actions:
  insights.discover:
    runs: nightly
    output: list[Insight]
    produces: PacketEnvelope(insights.discovered) per insight

  insights.recommend:
    input: {context: enum[targeting, outreach, pricing, routing, onboarding]}
    output: list[Recommendation]
    each recommendation includes:
      - what_to_change: str
      - expected_impact: str
      - confidence: float
      - supporting_data: dict
      - graph_evidence: list[str]  # specific edges/patterns that support this
```

---

## ★ TARGETING — Lead Source Optimization & ICP Refinement

### What It Does

Closes the loop. Takes everything the constellation has learned — which leads
convert, which churn, which produce margin, which reorder — and produces
**actionable purchasing instructions** for the next batch of leads.

This is the service that makes the entire constellation a **self-improving system**.

```yaml
service: revopsos-targeting-engine
stack: FastAPI, PostgreSQL
chassis: L9 standard

models:
  ICPProfile:
    profile_id: uuid
    name: str
    last_updated: datetime
    field_criteria: list[FieldCriterion]
    source_recommendations: list[SourceRecommendation]
    exclusion_criteria: list[str]
    confidence: float
    sample_size: int  # how many deals this is based on
    revision_history: list[ICPRevision]

  FieldCriterion:
    field_name: str  # "annual_capacity_lbs"
    operator: str  # ">", "in", "between"
    value: any  # 5000000, ["HDPE", "LDPE"], [100, 500]
    impact_score: float  # how much this field affects conversion
    source: str  # "graph_community_analysis", "metrics_conversion_data"

  SourceRecommendation:
    source: str  # "Clay", "Apollo", "ZoomInfo", "inbound"
    filter_adjustments: list[str]  # "add food_grade=true", "reduce employee min to 50"
    budget_recommendation: float  # recommended monthly spend
    expected_roi: float  # based on historical data
    rationale: str

  ICPRevision:
    revision_at: datetime
    changes: list[str]  # what changed from previous version
    trigger: str  # "insights.icp_refinement", "metrics.source_roi_shift"
    before_conversion_rate: float
    expected_new_conversion_rate: float

actions:
  targeting.generate_icp:
    runs: weekly
    consumes: METRICS (all), INSIGHTS (ICP_REFINEMENT, LEAD_SOURCE_INTELLIGENCE),
              GRAPH (community analysis), ENRICH (field importance)
    output: ICPProfile
    produces: PacketEnvelope(targeting.icp.updated)

  targeting.recommend_purchases:
    input: {budget: float, period: str}
    output:
      recommendations:
        - source: "Clay"
          filter: "industry=plastics AND process_type=extrusion AND employees=50-200"
          quantity: 2000
          expected_cost: $800
          expected_conversions: 62  # 3.1% rate
          expected_revenue: $186,000  # 62 × $3,000 avg
          expected_roi: 232x
          rationale: "This segment converts at 3.1% with $3K avg deal.
                      Last batch: 2.8% conversion. Community 7 + 12 overlap."

        - source: "Apollo"
          filter: "industry=chemicals AND certification=FDA"
          quantity: 500
          expected_cost: $200
          expected_conversions: 8  # 1.6% rate
          expected_revenue: $40,000
          expected_roi: 200x
          rationale: "New vertical test. INSIGHTS flagged FDA-certified chemical
                      distributors as high-affinity with existing plastics customers."

        - source: "Inbound"
          action: "Increase content marketing budget by $500/mo targeting
                   'recycled HDPE pellet suppliers' keywords"
          rationale: "Inbound leads convert at 8.2% vs Clay 3.1%.
                      Cost per lead is higher but ROI is 3.4x."

  targeting.feedback:
    runs: after each deal closes
    input: ClosedDeal
    produces: Updates to ICPProfile field weights, source ROI data
              → GRAPH: (LeadSource)-[PRODUCED]->(EntitySegment) edge updated
```

### Graph Edges Created — THE STRATEGIC EDGES

```
(ICPProfile)-[TARGETS {criteria, expected_conversion}]->(EntitySegment)
  Current targeting profile. What we're looking for.

(LeadSource)-[OPTIMAL_FOR {roi, conversion_rate, ltv, sample_size}]->(EntitySegment)
  Which sources are best for which segments. THE purchasing guide.

(EntitySegment)-[EMERGING_OPPORTUNITY {community_similarity, untapped_count}]->(Market)
  New segments identified by INSIGHTS that we haven't targeted yet.

(ICPProfile)-[EVOLVED_FROM {changes, trigger, conversion_delta}]->(ICPProfile)
  ICP revision history. How our understanding of our customer has changed.
  This edge IS product-market fit discovery, tracked in the graph.
```

---

## The Complete Feedback Web — 13 Stars, 60+ Loops

```
BUY LEADS (Clay/Apollo)
    │
    ▼
★ ENRICH ──────────────────────────────────────────────────┐
    │                                                       │
    ▼                                                       │
★ SCORE ◄──── ★ SIGNAL ◄──── (all execution services)     │
    │                                                       │
    ▼                                                       │
★ ROUTE ──► ★ OUTREACH ──► ★ NEGOTIATE ──► ★ CLOSE        │
                                               │            │
                                               ▼            │
                                          ★ ONBOARD         │
                                               │            │
                                               ▼            │
                                          ★ METRICS         │
                                               │            │
                                               ▼            │
                                          ★ INSIGHTS ───────┤
                                               │            │
                                               ▼            │
                                          ★ TARGETING       │
                                               │            │
                                               ▼            │
                                          BUY BETTER LEADS──┘
                                               │
                              ★ GRAPH sits beneath EVERYTHING
                              Every service reads from it.
                              Every service writes to it.
                              It gets smarter with every revolution.
```

### What Gets Better With Each Revolution

| Revolution | What Improves | How |
|---|---|---|
| 1st batch of leads | ENRICH discovers field patterns | Schema discovery, KB injection |
| 1st outreach run | OUTREACH learns which templates work | Template effectiveness edges |
| 1st deals closed | NEGOTIATE calibrates pricing | Community pricing edges |
| 1st customers onboarded | ONBOARD produces real transaction edges | SUCCESSWITH reinforcement |
| 1st metrics computed | METRICS reveals source ROI | LeadSource→EntitySegment edges |
| 1st insights generated | INSIGHTS discovers ICP refinements | Pattern detection from topology |
| 2nd batch of leads | TARGETING optimizes purchases | Buy better leads, skip bad segments |
| 2nd outreach run | OUTREACH uses community references | Graph-powered personalization |
| 2nd deals closed | NEGOTIATE uses historical pricing | Better anchors, tighter margins |
| 2nd customers onboarded | Reorder edges appear | Strongest PMF signal in the graph |
| ...nth revolution | System converges on optimal | Every edge has more weight, every prediction more signal |

---

## Build Sequence

| Phase | Service | Weeks | Why This Order |
|---|---|---|---|
| 0 | ENRICH + GRAPH | Done | Substrate exists |
| 1 | HEALTH + SCORE | 5 | Data quality + scoring = prerequisites for everything |
| 2 | SIGNAL + ROUTE | 5 | Capture engagement + assign leads = pipeline exists |
| 3 | **OUTREACH** | 4 | First dollar-generating service. Sequences execute. |
| 4 | **NEGOTIATE** | 3 | Pricing intelligence on active deals. Margin optimization. |
| 5 | **CLOSE** | 3 | Contract execution. Creates TRANSACTED_WITH — the money edge. |
| 6 | **ONBOARD** | 3 | Activation tracking. Creates reorder edges — the PMF signal. |
| 7 | **METRICS** | 3 | Revenue analytics. Aggregates everything. |
| 8 | **INSIGHTS** | 4 | Pattern discovery. The system becomes intelligent. |
| 9 | **TARGETING** | 3 | Loop closure. The system becomes self-improving. |

**Total: ~33 weeks from today (Phase 3-9) for the full execution layer.**
With ENRICH + GRAPH already built, the substrate layer (Phase 1-2) is ~10 weeks.
**Full constellation operational in ~43 weeks / 10 months.**

### Minimum Viable Revenue Loop (Phase 0-5): 20 weeks
ENRICH → SCORE → ROUTE → OUTREACH → NEGOTIATE → CLOSE
= Leads in, enriched, scored, routed, contacted, negotiated, closed.
= Revenue generated. Graph edges created. Loop started.

Everything after Phase 5 makes the loop smarter, but **the loop generates
revenue from Phase 5 onward**.

---

## Graph Edge Summary — What the Constellation Produces

### Edges Created by Execution Layer (new in this spec)

| Service | Edge | Direction | What It Proves |
|---|---|---|---|
| OUTREACH | CONTACTED | Rep → Entity | Who contacted whom, how, response |
| OUTREACH | RESPONDED_TO | Entity → Sequence | Which sequences get responses |
| OUTREACH | CONVERTED_TO | Sequence → Deal | Which sequences create deals |
| OUTREACH | REFERRED_BY | Entity → Entity | Community-based acquisition |
| OUTREACH | EFFECTIVE_FOR | Template → Segment | What works for whom |
| NEGOTIATE | NEGOTIATED_WITH | Rep → Entity | Negotiation history |
| NEGOTIATE | PRICESENSITIVE_TO | Entity → Product | Price elasticity |
| NEGOTIATE | COMPETITIVE_WITH | Entity → Competitor | Competitive intelligence |
| NEGOTIATE | MARKET_PRICED_AT | Product → Market | Living pricing index |
| CLOSE | TRANSACTED_WITH | Entity → Entity | **THE MONEY EDGE** |
| CLOSE | SUCCESSWITH | Entity → Grade | Match quality reinforcement |
| CLOSE | CLOSED | Rep → Entity | Rep performance per entity |
| CLOSE | PRODUCED | Source → Segment | Source ROI |
| ONBOARD | ACTIVATED | Entity → Deal | Onboarding success |
| ONBOARD | REORDERED | Entity → Product | **THE PMF SIGNAL** |
| ONBOARD | CHURNED | Entity → Product | Churn patterns |
| METRICS | ROI_FOR | Source → Segment | Strategic purchasing guide |
| METRICS | PERFORMS_AT | Rep → Segment | Routing optimization |
| METRICS | CONVERTS_AT | Template → Segment | Outreach optimization |
| METRICS | MARGINS_AT | Product → Market | Pricing optimization |
| TARGETING | TARGETS | ICP → Segment | Current strategy |
| TARGETING | OPTIMAL_FOR | Source → Segment | Purchasing guide |
| TARGETING | EMERGING_OPPORTUNITY | Segment → Market | Untapped revenue |
| TARGETING | EVOLVED_FROM | ICP → ICP | **PMF DISCOVERY TRACKED** |

**24 new edge types. Every one feeds back into at least 2 other services.**
Combined with the existing 22 edges in the GRAPH spec (v0.4.0), the full
constellation produces a **46-edge-type knowledge graph** that represents
the complete revenue intelligence of the business.

---

## The Punchline

After 3 revolutions of the loop, the TARGETING service can tell you:

> "Stop buying 'plastics recycler >200 employees' leads from Clay.
> They convert at 1.4% with $2,100 avg deal and 45% churn in 90 days.
>
> Instead, buy 'plastics processor 50-200 employees + extrusion +
> food_grade_certified' leads. They convert at 4.8% with $4,200 avg deal,
> 12% churn, and 3.2 reorders/year.
>
> Shift $600/mo from the first filter to the second.
> Expected impact: +$14,000/mo revenue, +$11,200/mo margin."

That recommendation is backed by:
- 24 edge types of graph evidence
- Enrichment consensus with provenance
- 14-gate matching verification
- Historical transaction outcomes
- Community pricing intelligence
- Rep performance data
- Onboarding activation rates

No human could synthesize this. No existing tool has this data.
**This is what a self-improving revenue machine looks like.**
