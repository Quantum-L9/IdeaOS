# RevOpsOS Domain Spec v1.0.0
## AI-Native Revenue Operations Microservice Constellation

---

## Thesis

Every company wants AI in their revenue pipeline. None of them have AI-ready data.
The RevOps software market is projected to hit $10.25B by 2033 (CAGR 13.5%), and
the #1 blocker is data quality — not tooling. 84% of technical leaders say their
data foundations can't support AI strategies. The companies deploying AI on dirty
data get "confidently wrong outputs at scale" which is worse than no AI at all.

You've already built the two hardest pieces:
1. **Entity Enrichment Engine** — makes data AI-ready (Layer 2)
2. **Graph Cognitive Engine** — runs deterministic analysis on AI-ready data (Layer 3)

RevOpsOS wraps these in a constellation of microservices where **every service feeds
every other service**. The enrichment engine makes data useable for scoring. Scoring
results feed back into enrichment priorities. Routing decisions create outcome data.
Outcome data trains the forecasting model. Forecasting gaps trigger enrichment for
under-characterized entities. The system converges.

---

## Architecture: The Constellation

```
                         ┌──────────────────┐
                         │   REVOPSOS API   │
                         │  Single Ingress  │
                         │  /api/v1/*       │
                         └────────┬─────────┘
                                  │
              Universal Adapter Layer (Odoo, SF, HubSpot, Pipedrive)
                                  │
        ┌─────────┬───────┬───────┼───────┬────────┬─────────┐
        │         │       │       │       │        │         │
   ┌────┴───┐ ┌───┴──┐ ┌──┴──┐ ┌─┴──┐ ┌──┴──┐ ┌──┴──┐ ┌───┴────┐
   │ENRICH  │ │SCORE │ │ROUTE│ │FORE│ │SIGNAL│ │HEALTH│ │HANDOFF │
   │ENGINE  │ │ENGINE│ │ENGINE│ │CAST│ │CAPTURE│ │MONITOR│ │ENGINE │
   │        │ │      │ │     │ │    │ │      │ │      │ │       │
   │(EXISTS)│ │(NEW) │ │(NEW)│ │(NEW)│ │(NEW) │ │(NEW) │ │(NEW)  │
   └───┬────┘ └──┬───┘ └──┬──┘ └─┬──┘ └──┬───┘ └──┬───┘ └───┬───┘
       │         │        │      │       │        │         │
       └─────────┴────────┴──────┴───────┴────────┴─────────┘
                              │
                    ┌─────────┴──────────┐
                    │  GRAPH COGNITIVE   │
                    │  ENGINE (EXISTS)   │
                    │  Neo4j + GDS + KGE │
                    └────────────────────┘
```

---

## The 8 Microservices

### Service 1: ENRICH — Entity Enrichment Engine ✅ EXISTS
**Status**: Built. FastAPI. Deployed.

What it does:
- Schema discovery (what fields SHOULD exist)
- Multi-variation LLM research with consensus synthesis
- Domain KB injection for targeted prompts
- Deterministic inference (grade/tier/rule engines)
- Enrichment-inference convergence loop
- Provenance chain per field

Feeds:
- → SCORE: enriched fields enable lead/deal scoring
- → ROUTE: enriched fields determine routing rules
- → FORECAST: enriched fields improve forecast accuracy
- → GRAPH: enriched entities sync as nodes with full properties
- → HEALTH: enrichment confidence scores feed data health metrics

Fed by:
- ← SCORE: low-confidence scores trigger re-enrichment
- ← HEALTH: data quality gaps trigger targeted enrichment
- ← SIGNAL: new signals create enrichment targets
- ← FORECAST: forecast uncertainty per deal triggers entity re-enrichment

---

### Service 2: GRAPH — Graph Cognitive Engine ✅ EXISTS
**Status**: Built. FastAPI + Neo4j 5.x + GDS. Deployed.

What it does:
- 14 WHERE gates for candidate filtering
- 4 scoring dimensions (structural, geo, reinforcement, community)
- Temporal decay on all signals
- Transaction outcome feedback loops
- Entity resolution
- Community detection (Louvain)
- KGE embeddings (Phase 4)

Feeds:
- → SCORE: graph match scores are a scoring dimension
- → ROUTE: graph match rankings determine routing priority
- → FORECAST: community/cluster signals inform forecast models
- → ENRICH: graph topology gaps trigger enrichment (entity has edges but missing properties)

Fed by:
- ← ENRICH: enriched entities sync as graph nodes
- ← SIGNAL: transaction signals create/update edges
- ← ROUTE: routing outcomes feed RESULTEDIN edges
- ← HANDOFF: handoff success/failure feeds outcome edges

---

### Service 3: SCORE — Lead & Deal Scoring Engine 🆕
**Problem**: Every company scores leads differently. Most use arbitrary point systems
in their CRM that nobody trusts. Existing tools (MadKudu, 6sense, Demandbase)
are black boxes with no domain intelligence.

What it does:
- **Multi-dimensional scoring**: Not a single number. Separate scores for
  fit (does this entity match our ICP?), intent (are they showing buying signals?),
  engagement (have they interacted?), readiness (are they ready to transact?).
- **Domain-aware ICP matching**: Uses enriched fields from ENRICH to score
  domain-specific fit. A plastics recycler's ICP includes contamination_tolerance,
  process_types, equipment — not just company_size and industry.
- **Graph-informed scoring**: Pulls graph match scores from GRAPH as a scoring
  dimension. Entities that match well in the graph topology score higher.
- **Explainable scores**: Every score comes with a breakdown showing which
  fields contributed, which were missing, and the confidence of each input.
- **Score decay**: Scores decay over time if the entity isn't re-enriched
  or re-engaged. Configurable half-lives per dimension.

```yaml
service: revopsos-score-engine
stack: FastAPI, PostgreSQL, PgVector
models:
  ScoringProfile:
    dimensions: [fit, intent, engagement, readiness, graph_affinity]
    weights: {fit: 0.30, intent: 0.25, engagement: 0.20, readiness: 0.15, graph_affinity: 0.10}
    decay_half_lives: {fit: 180d, intent: 14d, engagement: 30d, readiness: 7d, graph_affinity: 90d}
  ScoreRecord:
    entity_id: str
    dimension_scores: dict[str, float]  # per-dimension 0.0-1.0
    composite_score: float
    confidence: float
    field_contributions: dict[str, float]  # which enriched fields contributed
    missing_fields: list[str]  # what we didn't have
    scored_at: datetime
    decay_rate: float
    provenance: {enrichment_run_id, graph_match_id, signal_ids}

endpoints:
  POST /api/v1/score:
    input: {entity_id, entity_fields, scoring_profile_id}
    output: ScoreRecord
  POST /api/v1/score/batch:
    input: {entity_ids[], scoring_profile_id}
    output: ScoreRecord[]
  GET /api/v1/score/{entity_id}/explain:
    output: {dimension_breakdown, field_contributions, missing_fields, recommendations}
  POST /api/v1/score/profile:
    input: ScoringProfile (customer defines their ICP weights)
```

Feeds:
- → ROUTE: scores determine routing priority and assignment
- → FORECAST: score distribution feeds pipeline forecast model
- → ENRICH: missing_fields list triggers targeted enrichment
- → HEALTH: score confidence feeds data health metrics

Fed by:
- ← ENRICH: enriched fields are scoring inputs
- ← GRAPH: graph match scores are a scoring dimension
- ← SIGNAL: engagement/intent signals update engagement + readiness scores

---

### Service 4: ROUTE — Intelligent Lead & Deal Router 🆕
**Problem**: Lead routing is the #1 RevOps headache. Rules-based routing is brittle,
constantly breaks, and can't incorporate real-time signals. Current tools (LeanData,
Chili Piper) are CRM-specific and have zero domain intelligence.

What it does:
- **Multi-signal routing**: Routes based on score (from SCORE), graph match
  (from GRAPH), territory, rep capacity, historical conversion rate, and
  domain-specific rules.
- **Capacity-aware assignment**: Tracks rep workload in real-time. Won't
  overload a rep even if they're the best match.
- **SLA enforcement**: Configurable response-time SLAs per segment. Escalation
  triggers if SLA is at risk.
- **Round-robin with intelligence**: Not dumb round-robin. Weighted assignment
  based on rep-entity affinity (has this rep successfully closed similar entities?).
- **Routing outcome tracking**: Every routing decision records the outcome.
  This feeds back into GRAPH (outcome edges) and SCORE (conversion rate per
  routing rule).

```yaml
service: revopsos-route-engine
stack: FastAPI, PostgreSQL, Redis (queue)
models:
  RoutingRule:
    name: str
    conditions: list[Condition]  # score_threshold, territory, segment, entity_type
    assignment_strategy: enum[round_robin, weighted, best_match, capacity_first]
    sla_minutes: int
    escalation_chain: list[str]
    fallback_rule_id: str
  RoutingDecision:
    entity_id: str
    assigned_to: str  # rep/team
    rule_applied: str
    score_at_route: float
    routed_at: datetime
    sla_deadline: datetime
    outcome: enum[accepted, rejected, expired, converted, lost] | null
    outcome_at: datetime | null

endpoints:
  POST /api/v1/route:
    input: {entity_id, score_record, context}
    output: RoutingDecision
  POST /api/v1/route/rules:
    input: RoutingRule
  GET /api/v1/route/{decision_id}/outcome:
    output: RoutingDecision with outcome
  POST /api/v1/route/{decision_id}/outcome:
    input: {outcome, metadata}
    triggers: → GRAPH outcome edge, → SCORE feedback, → FORECAST pipeline update
```

Feeds:
- → GRAPH: routing outcomes create RESULTEDIN edges
- → SCORE: conversion rates per routing rule feed scoring model
- → FORECAST: routing velocity feeds pipeline forecast
- → SIGNAL: routing events are signals

Fed by:
- ← SCORE: scores determine routing priority
- ← GRAPH: graph match rankings inform best-match assignment
- ← SIGNAL: capacity signals from CRM

---

### Service 5: FORECAST — Pipeline & Revenue Forecasting Engine 🆕
**Problem**: Sales forecasting is "point-in-time judgment layered over incomplete data."
Clari and Gong do this well for enterprise but are $100K+/year, opaque, and have
no domain intelligence. Mid-market has nothing.

What it does:
- **Adaptive forecasting**: Continuously retrains on recent outcomes. Not
  quarterly forecast calls from spreadsheet submissions.
- **Multi-signal pipeline model**: Combines score decay curves (from SCORE),
  routing velocity (from ROUTE), engagement signals (from SIGNAL), enrichment
  confidence (from ENRICH), and graph topology signals (from GRAPH).
- **Deal-level risk scoring**: Each deal gets a risk score based on: days since
  last activity, score trajectory (improving or degrading?), missing enrichment
  fields, engagement drop-off.
- **Segment-level forecasting**: Forecasts per segment, territory, rep, product
  line. Compares AI forecast vs. rep-submitted forecast.
- **Enrichment-triggered reforecast**: When ENRICH fills missing fields on a
  deal's associated entities, the forecast model re-evaluates that deal
  automatically.

```yaml
service: revopsos-forecast-engine
stack: FastAPI, PostgreSQL, scikit-learn/lightgbm
models:
  ForecastModel:
    model_type: enum[weighted_pipeline, ml_adaptive, ensemble]
    features: [composite_score, score_velocity, days_in_stage, enrichment_confidence,
               engagement_recency, graph_affinity, routing_velocity, rep_win_rate]
    retrain_cadence: daily
    holdout_window: 90d
  DealForecast:
    deal_id: str
    close_probability: float
    expected_value: float  # amount * probability
    risk_score: float
    risk_factors: list[str]  # ["no activity 14d", "score declining", "2 fields missing"]
    forecast_at: datetime
    model_version: str
  PipelineForecast:
    segment: str
    period: str  # "2026-Q1"
    ai_forecast: float
    rep_forecast: float | null
    weighted_pipeline: float
    deals: list[DealForecast]
    confidence_interval: [float, float]

endpoints:
  GET /api/v1/forecast/pipeline:
    params: {segment, period, rep_id}
    output: PipelineForecast
  GET /api/v1/forecast/deal/{deal_id}:
    output: DealForecast
  GET /api/v1/forecast/risk:
    output: list[DealForecast] sorted by risk_score desc
  POST /api/v1/forecast/retrain:
    triggers: model retrain from latest outcomes
```

Feeds:
- → ENRICH: high-risk deals with missing fields trigger targeted enrichment
- → SCORE: forecast model feature importance informs scoring weight tuning
- → ROUTE: forecast-informed capacity planning

Fed by:
- ← SCORE: score trajectories are forecast features
- ← ROUTE: routing velocity and outcomes are forecast features
- ← SIGNAL: engagement signals are forecast features
- ← ENRICH: enrichment confidence is a forecast feature

---

### Service 6: SIGNAL — Engagement & Intent Signal Capture 🆕
**Problem**: Engagement data is scattered across email, CRM, website, calls.
Nobody aggregates it into a unified signal stream that other services can consume.
People.ai does activity capture but it's enterprise-only and doesn't feed
domain-specific systems.

What it does:
- **Universal signal ingestion**: Webhook receivers for email opens/clicks,
  website visits, CRM field changes, call transcripts, form submissions,
  meeting bookings, proposal views, contract opens.
- **Signal normalization**: Every signal becomes a standardized event:
  `{entity_id, signal_type, signal_value, source, timestamp, confidence}`.
- **Signal aggregation**: Per-entity engagement score computed from recent
  signals with configurable decay. Intent score computed from signal patterns
  (multiple stakeholders viewing pricing page = high intent).
- **Signal broadcasting**: Publishes normalized signals to all other services
  via event bus (Redis Streams or NATS). SCORE, ROUTE, FORECAST, ENRICH all
  subscribe.

```yaml
service: revopsos-signal-capture
stack: FastAPI, PostgreSQL, Redis Streams
models:
  Signal:
    signal_id: uuid
    entity_id: str
    signal_type: enum[email_open, email_click, page_view, form_submit,
                      meeting_booked, call_completed, proposal_viewed,
                      contract_opened, crm_field_changed, deal_stage_changed]
    signal_value: any  # page URL, field name, call duration, etc.
    source: str  # hubspot, salesforce, website, outreach
    timestamp: datetime
    confidence: float
  EntitySignalProfile:
    entity_id: str
    engagement_score: float  # rolling 30d decay-weighted
    intent_score: float  # pattern-based (multi-stakeholder, pricing page, etc.)
    last_signal_at: datetime
    signal_count_30d: int
    signal_velocity: float  # signals/day trend

endpoints:
  POST /api/v1/signals/ingest:
    input: Signal | list[Signal]
    triggers: broadcast to event bus
  GET /api/v1/signals/{entity_id}/profile:
    output: EntitySignalProfile
  POST /api/v1/signals/webhooks/{source}:
    input: source-specific webhook payload
    output: normalized Signal
```

Feeds:
- → SCORE: engagement + intent scores are scoring dimensions
- → FORECAST: signal velocity is a forecast feature
- → ENRICH: new entities from signals trigger enrichment
- → GRAPH: transaction signals create/update edges
- → HEALTH: signal coverage feeds data health metrics

Fed by:
- ← CRM webhooks, email platform webhooks, website tracking, call platforms

---

### Service 7: HEALTH — Data Health Monitor 🆕
**Problem**: "84% of technical leaders say their data foundations can't support AI."
Nobody knows WHICH data is bad, HOW bad it is, or WHAT to fix first.
This is the service that makes everything else trustworthy.

What it does:
- **Per-entity health score**: Completeness (% fields filled), freshness
  (time since last enrichment), confidence (avg enrichment confidence across
  fields), consistency (do enriched values agree with CRM values?).
- **Per-field health metrics**: Fill rate across all entities, confidence
  distribution, staleness distribution, value distribution (detect outliers).
- **Health-triggered enrichment**: When an entity's health score drops below
  threshold (fields go stale, confidence decays), automatically queues it for
  re-enrichment via ENRICH.
- **Dashboard metrics**: Overall CRM health score, field-level fill rates,
  enrichment coverage, score confidence distribution, graph coverage (% entities
  synced to graph).
- **AI readiness score**: Composite metric that answers "is my data good enough
  to trust AI decisions?" Based on field completeness, freshness, confidence,
  and consistency across the entity base.

```yaml
service: revopsos-health-monitor
stack: FastAPI, PostgreSQL
models:
  EntityHealth:
    entity_id: str
    completeness: float  # % fields filled
    freshness: float  # decay from last enrichment
    confidence: float  # avg field confidence
    consistency: float  # enriched vs CRM agreement
    composite_health: float
    last_assessed: datetime
    recommended_actions: list[str]  # ["re-enrich", "verify phone", "stale industry"]
  FieldHealth:
    field_name: str
    fill_rate: float
    avg_confidence: float
    staleness_p50: float  # median days since last update
    outlier_count: int
  CRMHealth:
    total_entities: int
    ai_readiness_score: float  # 0.0-1.0
    field_health: list[FieldHealth]
    enrichment_coverage: float
    graph_coverage: float
    entities_below_threshold: int

endpoints:
  GET /api/v1/health/entity/{entity_id}:
    output: EntityHealth
  GET /api/v1/health/crm:
    output: CRMHealth
  GET /api/v1/health/fields:
    output: list[FieldHealth]
  POST /api/v1/health/assess:
    triggers: full CRM health assessment → queues re-enrichment for stale entities
```

Feeds:
- → ENRICH: stale/low-confidence entities queued for re-enrichment
- → SCORE: health score is a meta-confidence on scoring (low health = low trust in score)
- → FORECAST: CRM-wide AI readiness score gates forecast confidence

Fed by:
- ← ENRICH: enrichment confidence per field
- ← SCORE: score confidence distribution
- ← SIGNAL: signal coverage per entity
- ← GRAPH: graph sync coverage

---

### Service 8: HANDOFF — Sales-to-CS & Stage Transition Engine 🆕
**Problem**: Handoffs between teams (SDR→AE, AE→CS, marketing→sales) lose context,
drop deals, and create terrible customer experiences. Current tools generate
templated summaries from CRM fields. None of them have enriched domain intelligence
or graph context.

What it does:
- **Context-rich handoff documents**: Auto-generated from enriched entity data
  (ENRICH), scoring breakdown (SCORE), graph relationships (GRAPH), signal
  history (SIGNAL), and deal forecast (FORECAST). Not a CRM field dump —
  a synthesized narrative with domain intelligence.
- **Stage transition automation**: When a deal moves stages, HANDOFF:
  1. Generates the handoff doc
  2. Triggers routing to the next owner (via ROUTE)
  3. Updates the forecast (via FORECAST)
  4. Records the transition as a signal (via SIGNAL)
  5. Creates a graph edge for the transition
- **Handoff success tracking**: Did the receiving rep/team act on the handoff?
  Did the deal progress or stall after handoff? This outcome feeds back into
  ROUTE (which reps handle handoffs well?) and GRAPH (transition outcome edges).

```yaml
service: revopsos-handoff-engine
stack: FastAPI, PostgreSQL
models:
  HandoffDocument:
    handoff_id: uuid
    deal_id: str
    from_owner: str
    to_owner: str
    transition_type: enum[sdr_to_ae, ae_to_cs, marketing_to_sales, renewal, escalation]
    entity_summary:  # from ENRICH
      enriched_fields: dict
      enrichment_confidence: float
      discovered_fields: list[str]
    score_summary:  # from SCORE
      composite_score: float
      dimension_breakdown: dict
      risk_factors: list[str]
    graph_context:  # from GRAPH
      match_rank: int
      community_id: int
      related_entities: list[str]
    signal_summary:  # from SIGNAL
      engagement_score: float
      intent_score: float
      key_signals: list[Signal]  # last 10 meaningful signals
    forecast_context:  # from FORECAST
      close_probability: float
      expected_value: float
      risk_score: float
    generated_narrative: str  # LLM-synthesized summary of all the above
    created_at: datetime
    acknowledged_at: datetime | null
    outcome: enum[progressed, stalled, lost, converted] | null

endpoints:
  POST /api/v1/handoff:
    input: {deal_id, from_owner, to_owner, transition_type}
    output: HandoffDocument
    triggers: → ROUTE (reassignment), → SIGNAL (transition event), → GRAPH (edge)
  GET /api/v1/handoff/{handoff_id}:
    output: HandoffDocument
  POST /api/v1/handoff/{handoff_id}/outcome:
    input: {outcome, metadata}
    triggers: → GRAPH (outcome edge), → ROUTE (rep performance), → FORECAST (update)
```

---

## The Feedback Web

Every service feeds every other service. This is what makes it a constellation,
not a stack of point tools:

```
                    ENRICH
                   ╱  │  ╲
                  ╱   │   ╲
               SCORE──┼──HEALTH
                │╲    │   ╱│
                │ ╲   │  ╱ │
                │  GRAPH   │
                │ ╱   │  ╲ │
                │╱    │   ╲│
              ROUTE───┼──FORECAST
                  ╲   │   ╱
                   ╲  │  ╱
                   SIGNAL
                      │
                   HANDOFF
```

| From → To | What Flows |
|---|---|
| ENRICH → SCORE | Enriched fields enable domain-specific scoring |
| ENRICH → GRAPH | Enriched entities sync as graph nodes |
| ENRICH → FORECAST | Enrichment confidence is a forecast feature |
| ENRICH → HEALTH | Field confidence feeds health metrics |
| SCORE → ROUTE | Scores determine routing priority |
| SCORE → FORECAST | Score trajectories are forecast features |
| SCORE → ENRICH | Missing fields trigger re-enrichment |
| ROUTE → GRAPH | Routing outcomes create feedback edges |
| ROUTE → FORECAST | Routing velocity feeds forecast model |
| ROUTE → SIGNAL | Routing events are signals |
| FORECAST → ENRICH | High-risk deals with gaps trigger enrichment |
| FORECAST → ROUTE | Forecast-informed capacity planning |
| SIGNAL → SCORE | Engagement/intent update scoring |
| SIGNAL → FORECAST | Signal velocity is a forecast feature |
| SIGNAL → ENRICH | New entities trigger enrichment |
| SIGNAL → GRAPH | Transaction signals update edges |
| HEALTH → ENRICH | Stale entities queued for re-enrichment |
| HEALTH → SCORE | Health gates score confidence |
| HEALTH → FORECAST | AI readiness gates forecast confidence |
| HANDOFF → GRAPH | Transition outcomes create edges |
| HANDOFF → ROUTE | Handoff success informs rep assignment |
| HANDOFF → SIGNAL | Transitions are signals |
| HANDOFF → FORECAST | Post-handoff outcomes update forecasts |
| GRAPH → SCORE | Graph affinity is a scoring dimension |
| GRAPH → ROUTE | Graph match rankings inform routing |
| GRAPH → FORECAST | Community/cluster signals inform forecasts |

**26 feedback loops across 8 services.**

---

## How It Replaces the Existing Stack

| RevOps Function | Current Tools | RevOpsOS Service | Why Ours Wins |
|---|---|---|---|
| Data enrichment | Clay, Apollo, ZoomInfo, Clearbit | ENRICH | Schema discovery + domain KB + consensus + inference loop |
| Lead/deal scoring | MadKudu, 6sense, HubSpot native | SCORE | Domain-aware ICP + graph affinity + explainable + decay |
| Lead routing | LeanData, Chili Piper, CRM native | ROUTE | Multi-signal + capacity-aware + outcome tracking + graph-informed |
| Forecasting | Clari, Gong, Forecastio | FORECAST | Enrichment-aware + graph-informed + accessible at mid-market price |
| Activity capture | People.ai, Gong | SIGNAL | Open webhook model + feeds all other services + not enterprise-only |
| Data quality | Openprise, manual audits | HEALTH | AI readiness score + auto-triggers enrichment + field-level diagnostics |
| Handoff/context | Dooly, Scratchpad, manual | HANDOFF | Synthesizes from all 7 other services + tracks outcomes |
| Entity matching | Nothing comparable | GRAPH | 14-gate cognitive engine + temporal decay + KGE. Unique. |

---

## Deployment Architecture

```yaml
infrastructure:
  ingress: single API gateway (Kong / Traefik)
  services:
    enrich:   {replicas: 2, cpu: 2, mem: 4GB, db: PostgreSQL, ext: Perplexity API}
    graph:    {replicas: 1, cpu: 4, mem: 16GB, db: Neo4j Enterprise + GDS}
    score:    {replicas: 2, cpu: 1, mem: 2GB, db: PostgreSQL + PgVector}
    route:    {replicas: 2, cpu: 1, mem: 2GB, db: PostgreSQL, queue: Redis}
    forecast: {replicas: 1, cpu: 2, mem: 4GB, db: PostgreSQL, ml: scikit-learn}
    signal:   {replicas: 2, cpu: 1, mem: 2GB, db: PostgreSQL, bus: Redis Streams}
    health:   {replicas: 1, cpu: 1, mem: 1GB, db: PostgreSQL}
    handoff:  {replicas: 1, cpu: 1, mem: 2GB, db: PostgreSQL, ext: LLM API}

  event_bus: Redis Streams (SIGNAL publishes, all services subscribe)
  iac: Terraform (AWS) or Pulumi
  containers: Docker Compose (dev) → Kubernetes (prod)
  multi_tenant: tenant_id on every request, row-level isolation in PostgreSQL,
                separate Neo4j databases per tenant (or label-based isolation)

  total_infrastructure:
    dev:  ~$200/mo (single node, all services)
    prod: ~$800-1500/mo per tenant (managed PostgreSQL + Neo4j Aura + Redis)
```

---

## The Consulting → Implementation Pipeline

### Direction 1: Consulting → Implementation

```
WEEK 1-2: AI READINESS ASSESSMENT (free or $2K)
├── Run HEALTH against their CRM
├── Generate AI Readiness Score
├── Field-level gap analysis
├── Schema Discovery Report (from ENRICH, 1 pass)
└── Deliverable: "Your data is 34% AI-ready. Here's what's missing."
    → 90% of companies score <50%. This is the wake-up call.

WEEK 3-6: DATA FOUNDATION ($10K-25K implementation)
├── Deploy ENRICH against their full entity base
├── Run enrichment-inference convergence loop
├── Discover + fill + derive missing fields
├── Deploy HEALTH for continuous monitoring
└── Deliverable: "Your data is now 87% AI-ready. Here's what we added."
    → This is the hardest step. Nobody else does it. Recurring $2-5K/mo.

WEEK 7-10: INTELLIGENCE LAYER ($15K-30K implementation)
├── Deploy SCORE with customer's ICP definition
├── Deploy ROUTE with their territory/assignment rules
├── Deploy SIGNAL with their CRM + email + website webhooks
├── Connect GRAPH for entity matching
└── Deliverable: "Your leads are scored, routed, and matched. Here's the dashboard."
    → Recurring $5-10K/mo.

WEEK 11-14: AUTONOMOUS OPERATIONS ($10K-20K implementation)
├── Deploy FORECAST with historical deal data
├── Deploy HANDOFF for stage transitions
├── Connect all 26 feedback loops
├── Tune decay rates, thresholds, weights
└── Deliverable: "Your revenue pipeline is now AI-native. It self-corrects."
    → Recurring $10-20K/mo.
```

### Direction 2: Self-Serve AI-Enabled RevOps Suite

```
TIER 0: FREE
└── AI Readiness Assessment (HEALTH scan + schema discovery report)
    → Conversion engine. Shows them what they're missing.

TIER 1: $500-2K/mo — DATA FOUNDATION
├── ENRICH (nightly enrichment of known fields)
├── HEALTH (continuous monitoring)
└── "Your data stays AI-ready."

TIER 2: $2K-5K/mo — INTELLIGENCE
├── Everything in Tier 1
├── SCORE (domain-aware scoring)
├── SIGNAL (engagement capture)
├── Schema discovery + inference loop
└── "Your leads are scored with domain intelligence."

TIER 3: $5K-10K/mo — OPERATIONS
├── Everything in Tier 2
├── ROUTE (intelligent routing)
├── FORECAST (adaptive pipeline forecasting)
└── "Your pipeline manages itself."

TIER 4: $10K-25K/mo — AUTONOMOUS
├── Everything in Tier 3
├── HANDOFF (context-rich transitions)
├── GRAPH (full cognitive engine)
├── All 26 feedback loops active
└── "Your revenue operation is a self-correcting AI system."
```

---

## Build Sequence

| Phase | Service | Weeks | Dependencies | Why This Order |
|---|---|---|---|---|
| 0 | ENRICH (exists) | Done | — | Already built. Ship it. |
| 0 | GRAPH (exists) | Done | — | Already built. Ship it. |
| 1 | HEALTH | 2 | ENRICH | Lowest complexity. Immediate consulting value. AI Readiness Assessment is the trojan horse. |
| 2 | SCORE | 3 | ENRICH, GRAPH | Second-highest customer demand. "Score my leads" is the universal ask. |
| 3 | SIGNAL | 2 | — | Webhook receivers are simple. Feeds SCORE immediately. |
| 4 | ROUTE | 3 | SCORE, SIGNAL | Needs scoring + signals to route intelligently. |
| 5 | FORECAST | 4 | SCORE, SIGNAL, ROUTE | Needs outcome data from routing + scoring trajectories. |
| 6 | HANDOFF | 2 | All above | Synthesizes from everything. Last to build, highest per-deal value. |

**Total: ~16 weeks from today to full constellation.**
ENRICH and GRAPH already exist, so the real build is 6 services in 16 weeks.

---

## Competitive Moat

The RevOps tool market is a $3.45B → $10.25B market full of point solutions that
don't talk to each other. Companies stitch together 5-10 tools and get fragmented
data, contradictory AI outputs, and no feedback loops.

RevOpsOS is the first system where:
1. **Every service feeds every other service** (26 loops, not 0)
2. **Domain intelligence is native** (KB-driven enrichment, not generic firmographics)
3. **The data foundation is built-in** (ENRICH + HEALTH, not assumed)
4. **Analysis is deterministic** (graph gates + inference rules, not black-box ML)
5. **Everything has provenance** (audit trail from enrichment through scoring through routing through outcome)
6. **It starts with data quality** (not bolted on after — it's service #1)

Nobody in the market offers #1-#6 together. They can't, because they'd have to
build a consensus enrichment engine, a domain KB framework, a graph cognitive
engine, AND integrate them with scoring/routing/forecasting from scratch.

You've already built the two hardest pieces. The other 6 are straightforward
FastAPI microservices that consume and produce structured data. The value is
in the constellation, not any individual service.
