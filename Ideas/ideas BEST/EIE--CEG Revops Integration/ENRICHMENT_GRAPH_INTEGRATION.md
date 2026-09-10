# Enrichment Engine × Graph Intelligence Service
## Integration Architecture — How Two Standalone Nodes Become a Compound System

---

## Direct Answer

The enrichment engine and graph service are natural complements. The enrichment engine
discovers **what entities are** (researches, classifies, fills missing properties). The
graph service decides **what entities match** (gates, scores, ranks). Connecting them
creates a closed loop: enrichment feeds the graph richer data → the graph produces
better matches → match outcomes feed back into both systems.

Yes, this improves input domain YAMLs. Yes, the enrichment service integrates at
multiple stages of the graph service pipeline. Here's the full breakdown.

---

## Stage-by-Stage Integration Points

The graph service has a clear lifecycle: **Sync → Gate → Score → Rank → Outcome**.
The enrichment engine plugs into four of these five stages.

### Stage 1: Pre-Sync (Domain YAML Enhancement)

**Problem**: Domain YAML specs define node properties, gates, scoring dimensions, and
taxonomy — but they're authored manually. A `mortgage_os_domain_spec.yaml` declares
250 loan products across 50 lenders, each with `base_rate_pct`, `max_ltv_pct`,
`origination_fee_pct`, etc. These fields go stale. PlasticOS facilities declare
`contamination_tolerance`, `moisture_tolerance`, `food_grade_certified` — often
incomplete at onboarding.

**Enrichment integration**:
1. Feed the domain YAML's `ontology.nodes[].properties` list as the enrichment
   engine's `target_schema`. The enrichment engine now knows *exactly which fields
   exist and their types*.
2. For each entity synced to the graph (Facility, LoanProduct, Lender), fire an
   enrichment request with:
   - `entity`: the current property values from the source system
   - `schema`: the node's property spec from the domain YAML
   - `objective`: "Fill missing properties for this [Facility/LoanProduct] based on
     public information, industry standards, and domain KB"
   - `kb_context`: domain-specific KB (plastics recycling v8, mortgage guidelines)
3. The enrichment engine returns filled fields with confidence scores.
4. Only fields above the consensus threshold get written back to the source system
   (Odoo, CRM, or directly to Neo4j via sync endpoint).

**Net effect on domain YAML**: The YAML itself doesn't change — it's a schema
contract. But the *data quality of every entity conforming to that schema* improves
dramatically. A Facility node that was 40% populated at onboarding becomes 85%+
populated after enrichment. This directly improves gate pass rates (fewer NULL-pass
fallbacks) and scoring precision (fewer `coalesce(x, 0.5)` defaults).

```
Domain YAML                    Enrichment Engine              Graph Service
─────────────                  ─────────────────              ─────────────
ontology.nodes[].properties →  target_schema                  
                               entity (current vals) →        
                               kb_context (domain KB) →       
                               ← enriched fields + confidence
                                                              ← sync enriched entity
                                                              Node now has 85% fill
                                                              Gates hit real values
                                                              Scores use real data
```

### Stage 2: Entity Resolution (Pre-Match)

**Problem**: The graph service's `POST /v1/resolve-material` does basic
deterministic matching — fuzzy density/MFI/polymer matching against existing
`MaterialProfile` nodes. It works, but it's limited to properties already in the
graph.

**Enrichment integration**:
1. When an ambiguous entity arrives (e.g., "recycled HDPE film, roughly 0.95 density,
   supplier says food-grade"), the enrichment engine researches the supplier's actual
   capabilities, cross-references with KB contamination profiles, and returns
   structured signals: `{polymer: "HDPE", form: "film", density: 0.952, mfi: 7.2,
   food_grade_certified: true, contamination_tolerance: 0.02}`.
2. These enriched signals feed into the graph's entity resolution query with
   higher confidence than raw user input.
3. The `confidence` score from enrichment flows through to the match result —
   the graph can weight match scores by input confidence.

**Where in the pipeline**: This happens *before* `POST /v1/match`. The enrichment
engine acts as a pre-processor that turns vague intake descriptions into
high-confidence structured queries.

```
Raw Intake Input
  ↓
Enrichment Engine (research → consensus → structured signals)
  ↓
Graph Entity Resolution (resolve-material with enriched params)
  ↓
Graph Match (gates + scoring on resolved entity)
```

### Stage 3: Graph Data Enrichment (Nightly Batch)

**Problem**: Graph nodes accumulate data debt. Facilities onboarded 6 months ago
haven't been re-assessed. Lenders' rate sheets are stale. Polymer market conditions
shift.

**Enrichment integration**:
1. The enrichment engine's nightly cron (or batch endpoint) iterates over graph nodes
   that meet selection criteria — configurable via enrichment profiles.
2. For each node, it generates a custom prompt using the node's current properties
   + domain KB context.
3. Multi-variation LLM research → consensus synthesis → validated signals.
4. Results written back via the graph service's sync endpoints:
   - `POST /v1/sync-facilities` for Facility nodes
   - `POST /v1/sync-materials` for MaterialProfile nodes
   - Custom sync endpoints for domain-specific nodes

**Selection criteria** (maps to enrichment profiles):
- Nodes with >30% NULL properties
- Nodes not enriched in >90 days
- Nodes involved in failed matches (gate failures due to missing data)
- Nodes with low confidence scores from previous enrichment runs

**Uncertainty engine optimization**: The adaptive variation budget means the
enrichment engine spends more tokens on ambiguous entities (high entropy, many
missing fields) and fewer on well-characterized ones. This directly controls cost.

### Stage 4: Post-Match Outcome Enhancement

**Problem**: When a match results in a transaction outcome (success/failure/partial),
the graph records it via `POST /v1/outcomes` and updates `SUCCEEDED_WITH` edges,
`RECENTLY_TRANSACTED_WITH` edges, and facility performance metrics. But the *why*
behind outcomes is lost.

**Enrichment integration**:
1. On outcome recording, trigger an enrichment request for the *transaction context*:
   - `entity`: `{buyer: facility_A, seller: facility_B, material: HDPE_film,
     outcome: "rejected", reason_code: "contamination"}`
   - `objective`: "Research why this material was rejected. Determine if the
     contamination was detectable from available supplier data."
   - `kb_context`: contamination profiles from polymer KB
2. The enrichment engine returns structured signals about the failure mode.
3. These signals update:
   - The `REJECTED_MATERIAL_FROM` edge's `primary_reason_code` with richer context
   - The supplier Facility's contamination-related properties
   - The KB itself (if a new contamination pattern is discovered)

This closes the feedback loop: match → outcome → enrichment → better data → better
future matches.

---

## How the Orchestrator Pipeline Maps to Graph Stages

The `enrich_entity()` pipeline you pasted has 10 steps. Here's where each step
adds value to the graph service:

| Orchestrator Step | Graph Service Impact |
|---|---|
| 1. Idempotency check | Prevents duplicate enrichment of the same node in the same cycle |
| 2. Parse target schema | Schema comes FROM the domain YAML's node property spec |
| 3. KB resolution (max 3 fragments) | Injects domain-specific context (polymer grades, mortgage guidelines, contamination rules) |
| 4. Uncertainty → variation budget | High-uncertainty nodes (many NULLs, ambiguous data) get more research passes |
| 5. Build prompt (schema-aware) | Prompt includes the node's current properties + what's missing + domain context |
| 6. Fire N async Sonar variations | Multiple LLM passes research the entity from different angles |
| 7. Validate responses (partial accept) | Only fields matching the domain YAML's property types are accepted |
| 8. Weighted consensus synthesis | Agreement across variations = higher confidence; disagreement = lower confidence |
| 9. Assemble response with provenance | `kb_content_hash`, `variation_count`, `confidence` travel with the enriched data |
| 10. Cache idempotency key | Same node won't be re-enriched until cache expires or conditions change |

---

## Domain YAML Improvement: Schema-Driven Enrichment

The domain YAML becomes the **single source of truth** for what the enrichment engine
should fill. Here's the concrete mechanism:

### Current State (Manual)
```yaml
# mortgage_os_domain_spec.yaml
nodes:
  - label: LoanProduct
    properties:
      - name: base_rate_pct    # Often stale
      - name: max_ltv_pct      # Sometimes missing
      - name: avg_closing_days  # Rarely populated at onboarding
        managed_by: gds         # GDS computes this — but needs transaction data
```

### With Enrichment Engine
```yaml
# Same YAML, but now serves dual purpose:
# 1. Graph schema contract (unchanged)
# 2. Enrichment target schema (new use)

# The enrichment engine reads this YAML section and generates:
# EnrichRequest(
#   entity={"product_name": "Wells Fargo FHA 30yr", "lender_id": "wf-001"},
#   schema={"base_rate_pct": "float", "max_ltv_pct": "float", ...},
#   objective="Research current rate sheet and guidelines for this loan product",
#   kb_context="mortgage-guidelines-v1"
# )
```

### What Could Be Added to the YAML

A new optional section per node — `enrichment_hints` — that tells the enrichment
engine how to research this node type:

```yaml
nodes:
  - label: Facility
    enrichment_hints:
      objective_template: >
        Research this {facility_role} facility's capabilities, certifications,
        equipment, and material handling specifications.
      priority_fields:
        - contamination_tolerance
        - food_grade_certified
        - process_type
      kb_context: plastics-recycling
      refresh_interval_days: 90
      min_confidence: 0.75
    properties:
      - name: facility_id
        type: string
        required: true
      - name: contamination_tolerance
        type: float
        nullable: true    # ← enrichment target
      # ...
```

This keeps the domain YAML as the single contract for both systems. The graph
engine ignores `enrichment_hints` (it's not in `DomainSpec` Pydantic model). The
enrichment engine reads it to auto-configure per-node-type enrichment behavior.

---

## Packet Envelope Integration

In the constellation model, every interaction between these two services is a
PacketEnvelope:

```
PlasticOS (or MortgageOS)
  │
  ├─ PacketEnvelope(action="enrich", dest="enrichment-engine")
  │   payload: {entity: {...}, schema: {...}, objective: "...", kb_context: "..."}
  │   delegation_chain: [{delegator: "plasticos", delegatee: "enrichment-engine", scope: ("enrich",)}]
  │
  ├─ PacketEnvelope(action="sync", dest="graph-service")  ← after enrichment completes
  │   payload: {facilities: [{facility_id: 42, contamination_tolerance: 0.02, ...}]}
  │   lineage: {parent_id: <enrich_response_packet_id>}
  │
  ├─ PacketEnvelope(action="match", dest="graph-service")
  │   payload: {polymer: "HDPE", density: 0.952, ...}  ← enriched values
  │
  └─ PacketEnvelope(action="enrich_outcome", dest="enrichment-engine")  ← after match outcome
      payload: {outcome: "rejected", reason_code: "contamination", ...}
      lineage: {parent_id: <match_response_packet_id>, root_id: <original_request>}
```

The full lineage chain is preserved: original request → enrichment → sync → match →
outcome → re-enrichment. Every step is auditable, tenant-isolated, and
cryptographically traceable.

---

## Concrete Architecture: The Enrichment-Graph Loop

```
┌──────────────────────────────────────────────────────────┐
│                    DOMAIN YAML (schema contract)         │
│  ontology.nodes[].properties = enrichment target_schema  │
│  enrichment_hints = per-node-type research config        │
└──────────┬───────────────────────────────┬───────────────┘
           │                               │
           ▼                               ▼
┌──────────────────────┐       ┌──────────────────────────┐
│  ENRICHMENT ENGINE   │       │   GRAPH INTELLIGENCE     │
│                      │       │   SERVICE                │
│  • KB resolver       │       │                          │
│  • Prompt builder    │       │  • Gate engine (14 gates)│
│  • Sonar variations  │──────▶│  • Scoring engine        │
│  • Consensus engine  │ sync  │  • GDS jobs              │
│  • Validation engine │       │  • Entity resolution     │
│  • Uncertainty engine│       │  • KGE embeddings        │
│  • Circuit breaker   │◀──────│  • Outcome recording     │
│  • Provenance        │outcome│  • Temporal decay        │
└──────────────────────┘       └──────────────────────────┘
           ▲                               │
           │         match results         │
           └───────────────────────────────┘
                   feedback loop
```

### The Four Integration Modes

| Mode | Trigger | Direction | Packet Action |
|---|---|---|---|
| **Pre-Sync Enrichment** | New entity onboarded or stale entity detected | Enrichment → Graph (via sync) | `enrich` → `sync` |
| **Pre-Match Resolution** | Ambiguous intake arrives | Enrichment → Graph (inline) | `enrich` → `resolve` → `match` |
| **Nightly Batch** | Cron schedule or selection profile | Enrichment → Graph (batch sync) | `enrich_batch` → `sync` |
| **Outcome Feedback** | Match outcome recorded | Graph → Enrichment | `outcome` → `enrich_outcome` |

---

## What This Means for Match Quality

Without enrichment, the graph operates on whatever data was synced from the source
system. With enrichment integrated at all four stages:

| Metric | Without Enrichment | With Enrichment |
|---|---|---|
| Node property fill rate | 40-60% (typical CRM data) | 85-95% after first enrichment cycle |
| Gate pass rate | Lower (many NULL-pass fallbacks) | Higher (real values hit real gates) |
| Scoring precision | Degraded (coalesce defaults everywhere) | Accurate (real measurements, real capabilities) |
| Entity resolution confidence | Low (user-typed input only) | High (LLM-researched + KB-validated signals) |
| Outcome explanation | Opaque (reason_code only) | Rich (researched failure context) |
| Data freshness | Decays from sync date | Continuously refreshed via nightly batch |

---

## Implementation Priority

1. **Schema bridge** (Week 1): Write a utility that reads `DomainSpec.ontology.nodes[].properties` and emits `EnrichRequest.schema` dicts. This is ~50 lines of code.
2. **Pre-sync enrichment** (Week 2): On facility/product onboarding, fire enrichment before first graph sync. Requires one new endpoint or Packet delegation.
3. **Nightly batch** (Week 3): Enrichment profiles that select graph nodes by NULL count, staleness, or failed-match history. Batch endpoint already exists.
4. **Pre-match resolution** (Week 4): Wire enrichment as optional pre-processor before `POST /v1/match`. Feature-flagged — can be disabled for latency-sensitive paths.
5. **Outcome feedback** (Week 5): On `POST /v1/outcomes`, optionally delegate to enrichment engine for failure analysis. Async, non-blocking.
6. **`enrichment_hints` in YAML** (Week 6): Add optional section to domain YAML spec. Pydantic model update + enrichment config reader.
