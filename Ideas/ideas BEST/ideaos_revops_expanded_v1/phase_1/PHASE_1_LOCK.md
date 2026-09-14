# Phase 1 Lock: Probabilistic Commercial World Model -> Reproducible Action Machine

## Canonical thesis

**A continuously updated probabilistic commercial world model feeding a reproducible deterministic action machine.**

This is now the Phase 1 center of `l9-revops`.

## System meaning

- The graph is the commercial world model.
- EIE turns source evidence into enriched facts, deterministic derivations, uncertain beliefs, provenance and confidence envelopes.
- CEG applies deterministic Cypher gates and graph traversal, then ranks `Action x Entity x Context` using graph features and, only when justified, calibrated probabilistic models.
- The Action Graph is the bridge from commercial understanding to candidate next action.
- l9-revops applies deterministic policy admission, suppression, approval and playbook semantics.
- Source systems remain authoritative for business records.
- Outcomes flow back into CEG and, when evidence gaps appear, into EIE for targeted belief refinement.

## Locked invariant

> Predictions may be probabilistic. Decisions and execution must be reproducible.

A prediction may change as evidence and models improve. A historical decision may not silently change. Every material decision binds to a frozen DecisionSnapshot containing the evidence cutoff and version identities necessary to reproduce the decision that existed at that time.

## Phase 1 wedge

The first proof environment is `cryptoxdog/IB-Odoo_19` in OBSERVE_ONLY mode. The system ranks revenue actions against live Odoo transaction economics and workflow state without mutating Odoo.

The initial action surface includes, where supported by source truth:

- negative-margin review;
- missing-document resolution;
- delivered-but-uninvoiced follow-up;
- supplier-confirmation follow-up;
- claim/recovery review;
- closed-but-unlocked commission review;
- commission-payout preparation.

## What Phase 1 is proving

1. Evidence -> belief -> graph -> action can operate as one organism.
2. Cypher can fail-close eligibility before probabilistic ranking.
3. Action recommendations are reproducible from frozen inputs and versions.
4. Confidence and evidence quality materially change whether an action is ranked, enriched, approved or abstained.
5. Outcomes bind back to the exact action and DecisionSnapshot that produced the recommendation.
6. The system can show incremental value against a simple deterministic baseline before autonomy expands.

## Explicit non-goals for Phase 1

- full CRM replacement;
- direct peer-to-peer node calls;
- Neo4j as the workflow executor;
- LLM judgment as final policy authority;
- cross-tenant learning;
- generic enterprise platform construction before proof;
- fully autonomous outbound action on first deployment;
- tensor complexity before sufficient labeled outcomes exist.

## Promotion discipline

Trust expands only from measured proof. Shadow recommendations may later become supervised execution and then bounded autonomy, but that promotion is downstream of observed correctness, calibration and policy evidence. Phase 1 itself is observe-first.
