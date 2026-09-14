# Reproducibility and Drift Control

## Enterprise objective

The RevOps system must remain explainable and replayable after months of model, data, ontology, provider, policy and graph evolution.

This is the control plane that makes probabilistic intelligence deployable in a Fortune-100 environment.

## Core invariant

> Predictions may be probabilistic. Decisions and execution must be reproducible.

A stronger operational interpretation is:

1. **prediction reproducibility** means the exact prediction artifact is preserved with its model/calibration/input identity;
2. **decision reproducibility** means the same frozen DecisionSnapshot produces the same eligible set, ranking interpretation, policy result and planned action;
3. **execution reproducibility** means the same admitted action has the same intended side-effect plan, idempotency identity and compensation semantics;
4. **business outcome reproducibility is not promised** because external systems and humans are not deterministic.

## Frozen DecisionSnapshot

Every material decision must bind:

- tenant;
- evidence cutoff timestamp;
- source record versions or source snapshot refs;
- graph snapshot/version;
- ontology/domain-spec version;
- Cypher/query bundle version;
- feature pipeline version;
- EIE evidence/inference artifact refs;
- model/tensor version and artifact digest;
- calibration version;
- priors/likelihood configuration version when Bayesian;
- CEG scoring/weight version;
- policy version;
- action catalog version;
- playbook version;
- approval policy version;
- random seed if a permitted stochastic component requires one;
- root/child Gate packet refs;
- canonical input digest.

A replay uses these bound artifacts. It does not silently pull "latest" models, "latest" web evidence or mutable prompts.

## Drift classes

Track separately:

- source/data drift;
- graph topology drift;
- ontology/schema drift;
- feature drift;
- model/prediction drift;
- calibration drift;
- prior/base-rate drift;
- policy drift;
- action-catalog drift;
- playbook/execution drift;
- provider/LLM drift;
- outcome-distribution drift.

## Change law

Any material change must be versioned and must not rewrite historical decision meaning.

A new model may supersede an old model for future decisions. It may not retroactively alter the recorded probability used by an old decision.

A new graph edge may improve the current world model. It may not mutate the evidence snapshot associated with a historical decision.

## Promotion controls

Use:

- shadow evaluation;
- replay against historical DecisionSnapshots;
- champion/challenger comparison;
- canary tenant/cohort;
- calibration gates;
- outcome lift gates;
- explicit rollback target;
- bounded-autonomy promotion.

## Replay acceptance

For a frozen DecisionSnapshot, replay must reproduce:

- hard-gate eligibility result;
- failed-gate reasons;
- candidate action IDs;
- feature contribution identities;
- prediction artifact refs;
- ranking order within declared deterministic tie-breaking rules;
- policy class;
- approval requirement;
- planned execution steps;
- idempotency digests.

If a stochastic model cannot reproduce bit-identical numeric outputs, replay must use the recorded prediction artifact rather than rerunning the model.

## Audit questions the system must answer

- What did the system know at the time?
- What did it believe, and how confident was it?
- Which evidence changed that belief?
- Which graph path and gates admitted this action?
- Which model and weights ranked it?
- Why was this action chosen over the alternatives?
- Why was it autonomous, approval-gated or blocked?
- Which exact side effects were attempted?
- What happened afterward?
- Has later evidence contradicted the original belief?

## Fortune-100 deployment minimums

- tenant isolation;
- least-privilege source access;
- protected-field and proxy controls;
- immutable audit trail;
- deterministic policy evaluation;
- replayable DecisionSnapshots;
- approval separation for high-impact actions;
- idempotent side effects;
- retention/deletion policy compatible with source authority;
- model and ontology change governance;
- human-readable explanations backed by machine evidence;
- abstention on insufficient material confidence.
