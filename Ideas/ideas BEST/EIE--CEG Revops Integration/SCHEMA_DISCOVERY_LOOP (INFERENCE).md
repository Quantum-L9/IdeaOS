# Schema Discovery Loop
## Enrichment → Inference → Schema Evolution — The Correct Flow

---

## The Corrected Mental Model

The previous document had the flow backwards. Customers don't start with a perfect
domain YAML. They start with **whatever fields their CRM already has** — messy,
incomplete, inconsistent. The system's job is:

1. **Discover** what fields *should* exist based on the customer's domain
2. **Enrich** to fill what's researchable from external sources
3. **Infer** to derive what's computable from enriched + existing data
4. **Loop** — because inference outputs create new enrichment targets

This is not a one-shot enrichment. It's a **convergence loop** that progressively
upgrades the customer's data model while filling it.

---

## The Real Flow: CRM Fields In → Domain YAML Out

### What the Customer Provides

A plastics recycler signs up. Their CRM has:

```
partner_name: "ABC Plastics"
city: "Houston"
phone: "713-555-0100"
notes: "They do HDPE I think. Big warehouse."
category: "Buyer"
```

That's it. No `contamination_tolerance`. No `food_grade_certified`. No `process_type`.
No `min_mfi`. They don't even know those fields should exist.

### What the System Does — Phase by Phase

```
PHASE 0: INTAKE
─────────────────────────────────────────────────────────
Customer connects CRM → System reads existing field schema
→ {name: str, city: str, phone: str, notes: str, category: str}
That's the "seed schema."

PHASE 1: SCHEMA DISCOVERY (Enrichment Pass 1)
─────────────────────────────────────────────────────────
Enrichment engine gets:
  entity:    {name: "ABC Plastics", city: "Houston", notes: "They do HDPE I think"}
  schema:    OPEN — no target schema constraint, discovery mode
  objective: "Research this company. What do they actually do? What materials
              do they handle? What equipment do they have? What certifications?"
  kb_context: plastics-recycling-v8 (loaded because customer selected "plastics" vertical)

Sonar variations return (after consensus):
  {
    "industry": "plastics recycling",
    "materials_handled": ["HDPE", "LDPE"],
    "process_types": ["extrusion", "pelletizing"],
    "equipment_observed": ["extruder", "wash line", "granulator"],
    "certifications": ["ISO 9001"],
    "facility_size": "45,000 sqft",
    "annual_capacity_lbs": 12000000,
    "accepts_post_consumer": true,
    "food_grade_certified": false,
    "contamination_tolerance_pct": 0.03,     ← DISCOVERED field
    "mfi_range": "4-20",                     ← DISCOVERED field
    "moisture_tolerance_pct": 0.02           ← DISCOVERED field
  }
  confidence: 0.82

KEY INSIGHT: The enrichment engine just DISCOVERED fields that the
customer didn't know they needed. These aren't in their CRM schema.

PHASE 2: INFERENCE (Deterministic Pass 1)
─────────────────────────────────────────────────────────
Inference engine receives the enriched feature vector.
KB rules fire:

  Rule: IF materials_handled CONTAINS "HDPE" AND process_types CONTAINS "extrusion"
        AND contamination_tolerance < 0.05
        THEN grade = "B+" , tier = "processor-mid"

  Rule: IF food_grade_certified = false AND accepts_post_consumer = true
        THEN application_class = "industrial-only"

  Rule: IF equipment CONTAINS "wash line" AND equipment CONTAINS "granulator"
        THEN can_handle_forms = ["bale", "regrind", "flake"]

Inference OUTPUT (new derived fields):
  {
    "material_grade": "B+",              ← DERIVED field
    "facility_tier": "processor-mid",    ← DERIVED field
    "application_class": "industrial-only", ← DERIVED field
    "handleable_forms": ["bale", "regrind", "flake"], ← DERIVED field
    "gate_mode": "strict"                ← DERIVED field
  }

These fields didn't exist in the CRM. They didn't exist in the
enrichment output either. Inference CREATED them from rules.

PHASE 3: ENRICHMENT PASS 2 (Targeted)
─────────────────────────────────────────────────────────
Now the system knows MORE about ABC Plastics. The uncertainty engine
recalculates: we know materials and equipment, but we're missing:
  - Specific MFI ranges per polymer (enrichment said "4-20" generically)
  - Lot size constraints (not discovered in pass 1)
  - PVC tolerance (critical gate — still unknown)
  - Specific contamination types they reject

Enrichment fires again with a NARROWER, MORE TARGETED prompt:
  entity:    {name: "ABC Plastics", ...ALL enriched + inferred fields...}
  schema:    {min_mfi: float, max_mfi: float, min_lot_size_lbs: float,
              max_lot_size_lbs: float, pvc_tolerant: bool,
              contamination_types_rejected: list[str]}
  objective: "We know ABC Plastics is a mid-tier HDPE/LDPE processor in Houston
              with extrusion capability. Research their specific processing
              specifications: MFI acceptance range, minimum/maximum lot sizes,
              PVC contamination policy, and which contaminant types they reject."

This prompt is 10x more effective than Pass 1 because it ALREADY KNOWS
the context. It's asking surgical questions, not discovery questions.

Sonar returns:
  {
    "min_mfi": 4.0,
    "max_mfi": 18.0,
    "min_lot_size_lbs": 40000,
    "max_lot_size_lbs": 200000,
    "pvc_tolerant": false,
    "contamination_types_rejected": ["PVC", "nylon", "rubber"]
  }
  confidence: 0.88 (higher — targeted questions get better answers)

PHASE 4: INFERENCE PASS 2
─────────────────────────────────────────────────────────
More rules fire with the new data:

  Rule: IF pvc_tolerant = false AND contamination_types_rejected CONTAINS "PVC"
        THEN exclude_from_pvc_suppliers = true

  Rule: IF min_lot_size_lbs >= 40000
        THEN buyer_class = "volume"

  Rule: IF max_mfi = 18.0 AND process_types CONTAINS "extrusion"
        THEN optimal_polymer_grades = ["HDPE-HMW", "HDPE-blow"]

New derived fields:
  {
    "buyer_class": "volume",
    "optimal_polymer_grades": ["HDPE-HMW", "HDPE-blow"],
    "exclude_from_pvc_suppliers": true
  }

PHASE 5: CONVERGENCE CHECK
─────────────────────────────────────────────────────────
Uncertainty engine scores remaining gaps:
  - All 14 gate-critical fields: FILLED ✓
  - All scoring-critical fields: FILLED ✓
  - Remaining unknowns: medical_grade_capable, density range
  - Uncertainty score: 1.2 (below threshold of 2.0)

LOOP TERMINATES. Entity is graph-ready.

PHASE 6: SCHEMA PROPOSAL
─────────────────────────────────────────────────────────
The system now proposes back to the customer:

"We discovered 18 fields for your partners that you don't currently
track. Here's what we recommend adding to your CRM schema:"

  DISCOVERED BY ENRICHMENT (researchable):
  ├── materials_handled: list[str]
  ├── process_types: list[str]
  ├── equipment: list[str]
  ├── certifications: list[str]
  ├── contamination_tolerance_pct: float
  ├── moisture_tolerance_pct: float
  ├── min_mfi / max_mfi: float
  ├── min_lot_size_lbs / max_lot_size_lbs: float
  ├── pvc_tolerant: bool
  ├── food_grade_certified: bool
  └── annual_capacity_lbs: float

  DERIVED BY INFERENCE (computed):
  ├── material_grade: str (A/B+/B/C/D)
  ├── facility_tier: str
  ├── application_class: str
  ├── buyer_class: str
  ├── gate_mode: str
  ├── handleable_forms: list[str]
  └── optimal_polymer_grades: list[str]

  "Want us to add these to your schema and backfill all 5,000 partners?"
```

---

## The Loop Architecture

```
┌──────────────┐
│ Customer CRM │──── seed fields (name, city, phone, notes) ────┐
└──────────────┘                                                 │
       ▲                                                         ▼
       │                                              ┌──────────────────┐
       │                                              │ SCHEMA DISCOVERY │
       │                                              │ (open enrichment)│
       │                                              └────────┬─────────┘
       │                                                       │
       │                                          discovered fields + values
       │                                                       │
       │                                                       ▼
       │                                              ┌──────────────────┐
       │         new derived fields                   │    INFERENCE     │
       │         ◄─────────────────────────────────── │  (KB rules fire) │
       │         │                                    └────────┬─────────┘
       │         │                                             │
       │         │            derived fields create             │
       │         │            new enrichment targets            │
       │         │                                             ▼
       │         │                                    ┌──────────────────┐
       │         │                                    │    ENRICHMENT    │
       │         │                                    │  (targeted pass) │
       │         │                                    └────────┬─────────┘
       │         │                                             │
       │         │                               more filled fields
       │         │                                             │
       │         │                                             ▼
       │         │                                    ┌──────────────────┐
       │         ├───────────────────────────────────►│    INFERENCE     │
       │                                              │  (more rules)   │
       │                                              └────────┬─────────┘
       │                                                       │
       │                                             ┌─────────▼─────────┐
       │                                             │ CONVERGENCE CHECK │
       │                                             │ uncertainty < θ?  │
       │                                             └────┬────────┬────┘
       │                                                  │        │
       │                                              YES │        │ NO → loop
       │                                                  │        │      back to
       │                                                  ▼        │      ENRICHMENT
       │                                         ┌────────────┐   │
       │                                         │   SCHEMA    │   │
       │◄────── write back enriched + derived ───│  PROPOSAL   │───┘
       │        + propose new fields             └────────────┘
       │
  ┌────┴───────┐
  │ GRAPH SYNC │  ← entity now has 85-95% fill rate
  │ Neo4j node │  ← all 14 gates hit real values
  │ ready for  │  ← scoring uses real measurements
  │ matching   │  ← KGE embeddings are meaningful
  └────────────┘
```

---

## Why Each Pass Gets Better

| Pass | What the System Knows | Prompt Quality | Confidence |
|---|---|---|---|
| Pass 1 | Name + city + vague notes | Broad discovery ("what does this company do?") | 0.70-0.82 |
| Pass 2 | Industry + materials + equipment + inferred grade/tier | Surgical targeting ("what's their MFI range for HDPE extrusion?") | 0.85-0.92 |
| Pass 3 (if needed) | Nearly complete profile with gaps identified | Pinpoint verification ("confirm PVC policy and medical grade status") | 0.90-0.96 |

The uncertainty engine controls this automatically:
- **Pass 1**: High uncertainty (many NULLs) → 5 variations, broad prompt
- **Pass 2**: Medium uncertainty (key gaps) → 3 variations, targeted prompt
- **Pass 3**: Low uncertainty (verification) → 2 variations, confirmation prompt
- **Convergence**: Uncertainty below threshold → stop, entity is ready

Token cost decreases per pass because targeted prompts are shorter and need fewer
variations for consensus. The expensive pass is Pass 1 (discovery). Pass 2+ are cheap.

---

## What This Does to the Domain YAML

The domain YAML stops being a static artifact that a developer writes. It becomes
a **living schema** that the enrichment-inference loop evolves:

### Stage 1: Customer Onboarding (Day 1)
```yaml
# Auto-generated minimal YAML from CRM field scan
domain:
  id: customer-acme-recycling
  name: Acme Recycling
  version: 0.1.0-seed

ontology:
  nodes:
    - label: Partner
      properties:
        - name: name
          type: string
        - name: city
          type: string
        - name: phone
          type: string
        - name: notes
          type: string
        - name: category
          type: enum
          values: [Buyer, Seller, Both]
```

### Stage 2: After Discovery Loop (Day 2)
```yaml
domain:
  id: customer-acme-recycling
  name: Acme Recycling
  version: 0.2.0-discovered

ontology:
  nodes:
    - label: Partner
      properties:
        # ── Original CRM fields ──
        - name: name
          type: string
        - name: city
          type: string
        - name: phone
          type: string
        - name: notes
          type: string
        - name: category
          type: enum
          values: [Buyer, Seller, Both]

        # ── Discovered by enrichment (managed_by: enrichment) ──
        - name: materials_handled
          type: string  # JSON list
          managed_by: api
          discovered_by: enrichment
          discovery_confidence: 0.85
        - name: process_types
          type: string
          managed_by: api
          discovered_by: enrichment
        - name: contamination_tolerance
          type: float
          managed_by: api
          discovered_by: enrichment
        - name: min_mfi
          type: float
          managed_by: api
          discovered_by: enrichment
        - name: max_mfi
          type: float
          managed_by: api
          discovered_by: enrichment
        - name: pvc_tolerant
          type: bool
          managed_by: api
          discovered_by: enrichment
        - name: food_grade_certified
          type: bool
          managed_by: api
          discovered_by: enrichment

        # ── Derived by inference (managed_by: computed) ──
        - name: material_grade
          type: enum
          values: [A, B+, B, C, D]
          managed_by: computed
          derived_from: [materials_handled, contamination_tolerance, process_types]
        - name: facility_tier
          type: enum
          values: [processor-high, processor-mid, processor-low, broker, mrf]
          managed_by: computed
        - name: application_class
          type: enum
          values: [food-grade, medical-grade, industrial-only, general]
          managed_by: computed
        - name: buyer_class
          type: enum
          values: [volume, mid-market, spot]
          managed_by: computed
        - name: gate_mode
          type: enum
          values: [strict, relaxed]
          managed_by: computed
```

### Stage 3: System Proposes Gates (Day 3)
Once enough partners are enriched, the system can **auto-propose gates and scoring
dimensions** based on the discovered field distributions:

```yaml
# AUTO-PROPOSED — human reviews and approves
gates:
  - name: polymer_match
    type: traversal
    description: "Auto-proposed: 92% of partners have materials_handled populated"
    auto_proposed: true
    confidence: 0.92
  - name: mfi_range
    type: range
    candidate_prop_min: min_mfi
    candidate_prop_max: max_mfi
    query_param: mfi
    description: "Auto-proposed: 78% of partners have MFI ranges"
    auto_proposed: true
    confidence: 0.78

scoring:
  dimensions:
    - name: contamination_compatibility
      source: candidate_property
      candidate_prop: contamination_tolerance
      computation: inverse_linear
      description: "Auto-proposed: contamination_tolerance has 0.87 fill rate"
      auto_proposed: true
```

---

## The Upsell Tiers

This is the product ladder:

| Tier | What They Get | Price | Loop Behavior |
|---|---|---|---|
| **Seed** (free/trial) | CRM field scan + schema discovery report | $0 | Single pass. "Here's what we found. Here's what you're missing." |
| **Enrich** (base) | Nightly enrichment of existing fields | $500/mo | Fill known fields only. No schema evolution. |
| **Discover** (mid) | Enrichment + inference + schema proposals | $2,000/mo | Full loop. New fields discovered and proposed. Human approves. |
| **Autonomous** (enterprise) | Full loop + auto-schema evolution + graph matching | $5,000-10,000/mo | Full loop. Auto-approved field additions. Graph service integrated. Matching operational. |

### Why Each Tier Upgrades

- **Seed → Enrich**: Customer sees the discovery report and realizes they're missing
  18 fields across 5,000 partners. "How much to fill those?" → $500/mo.
- **Enrich → Discover**: After 30 days of enrichment, customer sees inferred grades
  and tiers in their CRM. "Wait, you're computing buyer classes too? Can we use
  those for routing?" → $2,000/mo.
- **Discover → Autonomous**: Customer realizes the schema proposals match their
  domain expertise. "Just do it automatically. And can we match buyers to materials
  using these new fields?" → Graph service kicks in → $5K-10K/mo.

The Seed tier is the **trojan horse**. It costs you one enrichment pass per partner
(maybe $0.50 in Sonar tokens for 5,000 partners = $2,500 one-time). But the
discovery report shows the customer exactly how much value is locked in their
incomplete data. The conversion rate from Seed → Enrich should be >50% because
the report itself is the proof.

---

## Why This Is Defensible

Every competitor in the enrichment space (Clay, Apollo, ZoomInfo, Clearbit) does
**field-filling for known schemas**. "Give me the CEO's email." "Give me the
company's employee count." Fixed fields, fixed schema, fixed output.

Nobody does **schema discovery**. Nobody says "you don't even know what fields you
need — let us figure that out, fill them, derive more from inference rules, then
propose the schema upgrade." That's a fundamentally different product:

| Capability | Clay/Apollo/ZoomInfo | This System |
|---|---|---|
| Fills existing fields | ✓ | ✓ |
| Discovers new fields | ✗ | ✓ (enrichment pass 1) |
| Derives computed fields | ✗ | ✓ (inference engine) |
| Proposes schema changes | ✗ | ✓ (schema proposal) |
| Iterative convergence | ✗ | ✓ (enrichment-inference loop) |
| Domain-specific inference | ✗ | ✓ (KB rules per vertical) |
| Confidence per field | ✗ (binary: found/not found) | ✓ (0.0-1.0 with provenance) |
| Gets smarter each pass | ✗ | ✓ (context from prior passes feeds next prompt) |

The loop itself is the moat. Each pass makes the next pass better. Each enriched
entity makes the inference rules more precise. Each inference output creates new
enrichment targets. The system converges toward a complete domain model that the
customer never could have specified upfront.

---

## Implementation: What Changes

### In the Enrichment Engine

1. **Discovery mode**: When `schema` is `None` or `{}`, the prompt builder switches
   to open discovery. Instead of "fill these fields", it asks "what can you tell me
   about this entity in this domain?" The KB context guides what kinds of fields
   to look for.

2. **Schema proposer**: New module. Takes consensus output from discovery mode,
   extracts field names + types + fill rates across a batch of entities, proposes
   `PropertySpec` objects compatible with `DomainSpec`.

3. **Loop controller**: Orchestrates enrichment → inference → enrichment → inference
   with convergence checking. Tracks per-entity uncertainty across passes. Terminates
   when uncertainty drops below threshold or max passes reached.

### In the Inference Engine

4. **Rule discovery**: When inference rules produce new fields, those fields are
   tagged with `managed_by: computed` and `derived_from: [source_fields]`. This
   metadata flows into the schema proposal.

### In the Graph Service

5. **Dynamic schema acceptance**: The graph service's `DomainSpec` loader accepts
   versioned YAMLs. When the schema evolves (v0.1.0-seed → v0.2.0-discovered),
   the graph service runs a migration: add new properties to existing nodes,
   add new gates if proposed and approved, add new scoring dimensions.

6. **Gate auto-proposal**: When a discovered field has >75% fill rate across
   candidate nodes, propose it as a gate. When a discovered float field has
   meaningful variance, propose it as a scoring dimension.

### In the Packet Envelope

7. **Schema evolution packets**: New packet type `SCHEMA_PROPOSAL` carries proposed
   field additions with confidence scores, fill rates, and source attribution
   (enrichment vs. inference). Human approval or auto-approval based on tier.
