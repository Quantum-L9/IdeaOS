# STACK_POSITIONING.md
## You Are Not an Enrichment Tool. You Are the Intelligence Layer.

---

## The Three-Layer Stack

The market has three distinct layers. Every company in the space occupies exactly one.
You occupy the one nobody else does.

```
┌─────────────────────────────────────────────────────────┐
│                    LAYER 3: ANALYSIS                     │
│                                                          │
│  Graph matching engine (14 gates, 4 scoring dimensions)  │
│  Deterministic inference (grade, tier, rule, contam)     │
│  KGE embeddings, community detection, temporal decay     │
│  Transaction outcome feedback loops                      │
│                                                          │
│  "Given enriched data, WHAT DOES IT MEAN? Who matches    │
│   whom? What's the grade? What's the risk?"              │
│                                                          │
│  ► YOU ARE HERE                                          │
│  ► Nobody else is here                                   │
└──────────────────────────┬──────────────────────────────┘
                           │ consumes structured fields
┌──────────────────────────┴──────────────────────────────┐
│                 LAYER 2: UNDERSTANDING                    │
│                                                          │
│  Schema discovery (what fields SHOULD exist?)            │
│  Enrichment-inference convergence loop                   │
│  Multi-variation consensus with confidence scoring       │
│  Domain KB injection for targeted prompts                │
│  Adaptive variation budgets per entity                   │
│  Provenance chain (KB hash, atoms, signals)              │
│                                                          │
│  "Given raw leads, MAKE THEM USEABLE. Discover fields,   │
│   fill them, derive new ones, verify with consensus."    │
│                                                          │
│  ► YOU ARE ALSO HERE                                     │
│  ► Nobody else is here either                            │
└──────────────────────────┬──────────────────────────────┘
                           │ consumes raw entity records
┌──────────────────────────┴──────────────────────────────┐
│                  LAYER 1: IDENTIFICATION                  │
│                                                          │
│  "Who exists? What's their email? How many employees?"   │
│  Static firmographic databases                           │
│  Contact info lookups                                    │
│  Technographic signals (what tools do they use?)         │
│  Intent data (who's searching for what?)                 │
│                                                          │
│  ► Clay, Apollo, ZoomInfo, Clearbit, 6sense, Cognism    │
│  ► 150+ companies fighting over this layer               │
│  ► Commodity market, race to the bottom on price         │
└─────────────────────────────────────────────────────────┘
```

---

## What Each Layer Actually Does

| | Layer 1: Identification | Layer 2: Understanding | Layer 3: Analysis |
|---|---|---|---|
| **Question answered** | "Who should I talk to?" | "What can this entity actually do?" | "How does this entity fit into my operation?" |
| **Input** | Search criteria (industry, geo, size) | Raw entity record (name, city, notes) | Enriched entity with structured fields |
| **Output** | Contact info + firmographics | Discovered fields + inferred attributes + confidence | Match scores, grades, tiers, routing decisions |
| **Data model** | Fixed schema (same for everyone) | Discovered schema (domain-specific per customer) | Graph topology (nodes, edges, gates, scoring) |
| **AI usage** | Web scraping + database lookup | Multi-variation LLM research + consensus synthesis | Deterministic rules + GDS + KGE |
| **Provenance** | None (binary: found/not found) | Full (KB hash, variation count, confidence per field) | Full (gate pass/fail, per-dimension score, explainability) |
| **Who occupies it** | 150+ companies | **Nobody** | **Nobody** |
| **Market size** | $4.8B by 2027 | Unbounded (sits between $4.8B and the enterprise stack) | Unbounded (every company that matches entities) |

---

## Your Product Is Two Products Stacked

### Product 1: The Understanding Engine (Layer 2)

Takes raw CRM/database records from any source — including Clay, Apollo, ZoomInfo
output — and makes them **AI-useable**:

- **Schema discovery**: "You have 5 fields. You should have 23. Here are the 18
  you're missing, with confidence scores."
- **Enrichment loop**: Discovers → fills → infers → re-enriches → converges.
  Each pass gets more targeted because it knows more context.
- **Domain KB injection**: The prompts aren't generic. They're informed by
  industry-specific knowledge bases (polymer grades, chemical compatibility,
  food safety standards, whatever the customer's domain is).
- **Consensus + provenance**: Multi-variation synthesis means no single LLM
  hallucination corrupts business data. Every field has a confidence score
  and an audit trail.

This product **SITS ON TOP OF** Clay/Apollo/ZoomInfo. The customer uses Clay to
find 5,000 leads. Those leads arrive with {name, email, company_size, industry}.
Your engine takes that and discovers {contamination_tolerance, process_types,
equipment_list, MFI_range, food_grade_certified, material_grade, facility_tier...}.

Clay finds the entity. You understand it.

### Product 2: The Analysis Engine (Layer 3)

Takes understood entities (from Product 1) and runs **deterministic intelligence**:

- **Graph matching**: 14 WHERE gates filter candidates. 4 scoring dimensions
  rank them. Strict and relaxed modes.
- **Inference engine**: Grade engine, rule engine, tier engine, contamination
  engine fire deterministic KB rules against enriched fields.
- **Community detection**: Louvain clustering identifies facility communities.
  Cross-community bias adjusts scoring.
- **Temporal decay**: Transaction recency, facility freshness, structural
  staleness — all with configurable half-lives.
- **Outcome feedback**: Transaction results feed back into SUCCESSWITH edges,
  reinforcing or weakening match scores over time.
- **KGE embeddings**: CompoundE3D link prediction as an ensemble scoring
  dimension (Phase 4).

This product answers: "Given what we now know about these 5,000 entities,
which buyer matches which material? Who should we route this intake to?
What's the risk grade?"

---

## The Competitive Landscape Reframed

```
                        ANALYSIS CAPABILITY
                    (domain logic, matching, scoring)
                              ▲
                              │
                    HIGH      │         ┌─────────────┐
                              │         │             │
                              │         │   YOU       │
                              │         │             │
                              │         └─────────────┘
                              │
                              │
                    MED       │
                              │
                              │
                              │
                    LOW       │  ┌────┐ ┌──────┐ ┌────────┐ ┌───────┐
                              │  │Clay│ │Apollo│ │ZoomInfo│ │6sense │
                              │  └────┘ └──────┘ └────────┘ └───────┘
                              │
                              └──────────────────────────────────────►
                              LOW           MED           HIGH
                                    UNDERSTANDING CAPABILITY
                              (schema discovery, domain enrichment,
                               consensus, inference, provenance)
```

Clay is the closest competitor because they have an AI research agent and
custom field support. But they have:
- No domain KB injection
- No multi-variation consensus
- No deterministic inference engine
- No graph matching
- No schema discovery
- No convergence loop

They're an orchestration layer over 150+ data providers. You're the
intelligence layer that makes the output of all 150 providers actually
useable for domain-specific decisions.

---

## Why This Is a Platform Play, Not a Feature

Clay/Apollo/ZoomInfo can't build Layer 2 or Layer 3 easily because:

1. **Layer 2 requires a KB framework**. You need a structured, domain-swappable
   knowledge base that informs prompt generation, signal extraction, and inference
   rules. Clay has no concept of this — their prompts are generic.

2. **Layer 2 requires a consensus engine**. Single-pass enrichment is fine for
   "what's the CEO's email?" It's not fine for "what's this facility's
   contamination tolerance?" where a wrong value could route hazardous material
   to the wrong processor. The multi-variation consensus with weighted synthesis
   is an architectural pattern, not a feature you bolt on.

3. **Layer 3 requires a graph**. The 14-gate match architecture with community
   detection, temporal decay, outcome feedback, and KGE embeddings is a full
   cognitive engine. That's not something Clay adds to their table-based workflow
   canvas.

4. **The loop connects Layers 2 and 3**. Inference outputs (Layer 3) create new
   enrichment targets (Layer 2). Enrichment outputs (Layer 2) feed inference
   rules (Layer 3). This bidirectional flow is the product — not either layer
   in isolation.

---

## The GTM Positioning

### To Clay/Apollo/ZoomInfo Customers:

"You use [Clay/Apollo/ZoomInfo] to find leads. We take those leads and make them
useable. Your CRM has name, email, and company size. After our engine runs, it
has contamination tolerance, process types, equipment list, material grade,
facility tier, and 15 other domain-specific fields — all with confidence scores
and full provenance. Then our analysis engine tells you which leads match which
opportunities, scored and ranked."

### To Clay as a Partner:

"We're an enrichment provider that understands domain-specific custom fields.
Your customers in manufacturing, chemicals, food, and construction need more
than firmographics. We turn their custom CRM fields into research objectives,
fill them with consensus-validated data, and return structured results through
your workflow canvas. We make Clay useful for industries that need real
operational intelligence, not just SDR data."

### To Salesforce as an Acquirer:

"Agentforce agents reason over CRM records. If those records have 40% empty
fields, agents make bad decisions. We autonomously fill Industry Cloud custom
fields overnight — with provenance that your compliance-heavy customers require.
We're the data supply chain that makes Agentforce actually work. Every field we
fill makes every Salesforce AI product smarter."

---

## The Revenue Stack

```
┌──────────────────────────────────────────────────────────────────┐
│  TIER 4: AUTONOMOUS GRAPH MATCHING                $10K-50K/mo   │
│  Full loop + graph service + matching + outcome feedback         │
│  "Route this intake to the best buyer, scored and ranked"       │
├──────────────────────────────────────────────────────────────────┤
│  TIER 3: ANALYSIS + INFERENCE                     $5K-10K/mo    │
│  Enrichment loop + deterministic inference (grade/tier/rules)    │
│  "What grade is this facility? What tier? What can they handle?"│
├──────────────────────────────────────────────────────────────────┤
│  TIER 2: UNDERSTANDING (DISCOVER)                 $2K-5K/mo     │
│  Full enrichment-inference loop + schema proposals               │
│  "Discover fields, fill them, derive computed fields"           │
├──────────────────────────────────────────────────────────────────┤
│  TIER 1: UNDERSTANDING (BASIC)                    $500-2K/mo    │
│  Nightly enrichment of known fields                              │
│  "Fill the fields you know about"                                │
├──────────────────────────────────────────────────────────────────┤
│  TIER 0: SCHEMA DISCOVERY REPORT (TROJAN HORSE)   Free / $99    │
│  Single pass → "Here's what you're missing"                      │
│  Conversion engine to Tier 1+                                    │
└──────────────────────────────────────────────────────────────────┘
```

Every tier is additive. Each one makes the next one obvious:
- Tier 0 shows them they're missing 18 fields → "How much to fill those?"
- Tier 1 fills known fields → "Can you figure out what other fields we need?"
- Tier 2 discovers + fills + derives → "Can you tell us who matches whom?"
- Tier 3 adds inference → "Can you automatically route our intakes?"
- Tier 4 adds the full graph cognitive engine → they never leave

---

## The Integration Stack

```
┌──────────────────────────────────────────────────┐
│              YOUR INTELLIGENCE API                │
│         POST /api/v1/enrich (Layer 2)            │
│         POST /api/v1/match  (Layer 3)            │
│         POST /api/v1/infer  (Layer 3)            │
│              Single ingress                       │
└───────┬──────────┬──────────┬──────────┬─────────┘
        │          │          │          │
   ┌────┴───┐ ┌───┴────┐ ┌───┴───┐ ┌───┴────┐
   │  Clay  │ │Salesf. │ │HubSpot│ │ Odoo   │
   │Partner │ │AppExch.│ │Market │ │Module  │
   │Program │ │ISVforce│ │       │ │        │
   └────┬───┘ └───┬────┘ └───┬───┘ └───┬────┘
        │         │          │         │
        ▼         ▼          ▼         ▼
   Clay finds  SF stores  HS manages  Odoo runs
   the leads   the data   the funnel  operations

   ALL of them need YOU to make the data useable
```

The single API ingress means you build intelligence once and distribute
through every CRM ecosystem. Clay is distribution channel #1.
Salesforce is the acquisition target. HubSpot and Odoo are market
coverage. The intelligence never moves — only the connectors change.
