# Donor Defects and Caveats

These are findings in the historical donors that MUST NOT silently become current architecture.

## D-001 Direct graph peer transport

`graph_sync_client.py` posts directly to graph HTTP endpoints. Current EIE law routes graph sync through Gate/SDK and explicitly holds no graph driver. **Disposition: SUPERSEDED.** Preserve only the intent: enriched entities are synchronized to CEG.

## D-002 Celery as orchestration authority

The old enrichment orchestrator owns Celery/Redis task dispatch. Current EIE already owns its internal convergence lifecycle and Constellation orchestration is Gate-routed. **Disposition: do not make Celery a cross-node control plane.** Internal background execution may remain an implementation detail if EIE still needs it.

## D-003 Dynamic Python `exec()` derivations

`inference_bridge_v2.py` compiles YAML `logic` strings through Python `exec()`. The useful asset is the derivation DAG and dependency ordering, not arbitrary code execution. **Disposition: reject the execution mechanism.** Port only rules that can be represented safely in current EIE or a separately validated deterministic transform seam.

## D-004 Fabricated company/account domains

The historical domain files derive `company_domain` / `account_domain` as `cleaned_company_name + '.com'`. That is not a reliable fact. **Disposition: REJECT_AS_TRUTH.** Domain must be acquired/resolved from evidence and carry provenance/confidence.

## D-005 Heuristics presented as facts

Static formulas for opportunity risk, stalled state, account segment, decision-maker status, contact seniority/function, company vertical, and related classifications are useful starting hypotheses, not universal truth. **Disposition: preserve as candidate heuristics; calibrate against outcomes.**

## D-006 Opportunity amount = ARR assumption

The donor maps `opportunity_arr` directly from `opportunity_amount`. This is only valid when the source system defines opportunity amount as annual recurring revenue. **Disposition: qualification required.**

## D-007 Odoo mappings are historical candidates

The Odoo mapping references fields including `partner_arrenue`, `date_action`, `risk_score`, `engagement_score`, and custom enrichment fields. Treat every exact field name as **VERIFY_AGAINST_CURRENT_ODOO** before implementation.

## D-008 CRM writeback can create duplicates

Historical writeback creates a new record when the canonical ID is absent. Current implementation must resolve entity identity and use source-system-safe idempotency/external keys before create/upsert.

## D-009 Cypher execution graph is an encoding, not constitutional runtime law

The historical compiler stores Playbook, Step, Action, Execution, StepExecution, EnvelopeNode and EscalationEvent objects in Neo4j. The valuable asset is the formal execution model. **Do not make CEG's Neo4j graph the workflow runtime.**

## D-010 Packet lineage duplicated in Neo4j

The old executor creates `EnvelopeNode` and `DERIVED` edges. Gate SDK now owns canonical TransportPacket derivation, transport hashing and append-only hop trace. l9-revops should retain packet references in its decision/execution trace, not duplicate packet authority.

## D-011 Retry validation contradicts generated plays

Every generated validator rejects a step with `retry_max > 0` that lacks an `ON_RETRY_EXHAUSTED` edge. The generated playbooks shown in the donor define retries but generally omit those edges. Therefore the donor pack is **not self-consistent as an admitted execution artifact**. The current DSL makes retry exhaustion mandatory and explicit.

## D-012 `ON_FAIL` is overloaded as compensation routing

Historical executor queries reuse `ON_FAIL` relationships to discover rollback/compensation paths. Failure routing and compensation are different semantics. The current contract separates `on_fail` from `compensation`.

## D-013 Local generic intelligence duplicates current nodes

Historical actions such as `claude_analyze`, `score_and_rank`, `query_neo4j`, `champion_detect`, `deal_risk_evaluate`, and `research_company` must be rebound to EIE/CEG semantic capabilities where those engines already own the intelligence.

## D-014 Graphiti / MCP memory are not default authorities

Historical playbooks write Graphiti and MCP memory. No such memory system becomes a constitutional owner merely because the donor referenced it. Route to an existing approved context/memory capability only if current architecture requires one.
