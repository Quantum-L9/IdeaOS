# L9 RevOps IdeaOS Expanded v1

This is the current-architecture IdeaOS harvest of the historical RevOps corpus, including:

1. the earlier current-architecture harvest baseline;
2. `l9_revops_enrichment_engine_pack2` as an EIE/domain-intelligence donor;
3. `L9 Constellation - revops_cypher_playbooks` as an execution-semantics donor.

## Final architecture

```text
source systems / events
        |
        v
    l9-revops
  orchestration node
        |
        | Gate SDK / Gate only
   +----+----+
   |         |
   v         v
  EIE       CEG
understand  graph / rank / learn
   |         |
   +----+----+
        |
        v
    l9-revops
 approval / execute / observe
        |
        v
      outcome
        |
        +------> CEG feedback
```

## What v2/v2.1 added

- 100+ historical RevOps field definitions normalized across Company, Contact, Account and Opportunity;
- acquisition difficulty/source semantics bound to current EIE targeting;
- rule-by-rule disposition separating safe transforms, provisional heuristics and rejected fabrications;
- a current-style EIE RevOps domain spec candidate;
- updated CEG RevOps domain spec with opportunity prioritization, rep routing and outcome feedback;
- the historical Cypher compiler extracted into a transport/storage-independent semantic Playbook DSL;
- six concrete historical RevOps plays rewritten against current EIE/CEG/Gate authority;
- repaired retry exhaustion, compensation, approval, idempotency and decision-trace contracts;
- compiler admission gates and observability semantics;
- explicit defect/supersession records so downstream agents cannot resurrect obsolete topology.


## What v2.2 locks in

- the **Action Graph** as the missing bridge between graph reasoning and deterministic execution;
- action-level ranking (`Action x Entity x Context`) rather than entity ranking as the terminal decision;
- the invariant **Predictions may be probabilistic. Decisions and execution must be reproducible.**;
- Bayesian/calibrated belief-update semantics with explicit anti-fake-Bayes rules;
- confidence envelopes for every uncertain material claim;
- five edge planes: truth, inferred, behavioral, action and outcome;
- temporal validity/decay as first-class belief metadata;
- Fortune-100-grade frozen DecisionSnapshots, strict replay and drift controls;
- an IB-Odoo_19 OBSERVE_ONLY action-graph seed and replayable first test playbook.

The execution separation is deliberate: CEG/Cypher determines eligibility and graph context, probabilistic models/tensors may estimate interaction outcomes, and `l9-revops` deterministically admits and executes the selected play under policy.

## Authority rule

Donors are evidence, not authority. Current EIE, CEG and Gate SDK repository contracts win conflicts. `l9-revops` owns RevOps orchestration, not generic intelligence or graph storage.

## Downstream use

Start with `HARVEST_MANIFEST.yaml`, `BENEFICIARY_PATCH_PLAN.yaml`, `current_authority/AUTHORITY_MAP.yaml`, and `validation/HARVEST_V2_VALIDATION_REPORT.md`. Then consume the EIE, CEG and l9-revops subdirectories as beneficiary-specific implementation inputs.

The prior v1 ZIP is embedded under `prior_baseline/` for provenance and lossless continuity.

## First concrete consumer example

`examples/IB-Odoo_19/` is now the canonical first test fixture for the node. It is grounded to the live `cryptoxdog/IB-Odoo_19` Staging architecture and rewrites the historical `sm_revops.yaml` semantics onto `plasticos.transaction`, the current commission engine, EIE/CEG ownership, Gate-only transport, observe-first autonomy, and deterministic pilot gates.


## IdeaOS Expand stage

Phase 1 is locked as: **A continuously updated probabilistic commercial world model feeding a reproducible deterministic action machine.**

The current IdeaOS `idea-expander` stage has been applied against the v2.2 harvest. See `ideaos/expansion/EXPANDED_DOSSIER.md`, `expansion_packet.json`, the READY expansion-gate receipt and `IdeaExpanderDecisionNodeInput v3`. No decision-node GO/HOLD/NO_GO adjudication is included.
