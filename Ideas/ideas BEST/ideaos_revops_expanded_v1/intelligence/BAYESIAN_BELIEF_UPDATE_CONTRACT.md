# Bayesian Belief Update Contract

## Purpose

Confidence must be first-class across EIE, CEG and l9-revops, but "Bayesian" must mean disciplined evidence updating rather than decorative percentages.

The architecture distinguishes:

1. **facts**: source-authoritative observations;
2. **deterministic derivations**: reproducible computations from facts;
3. **probabilistic beliefs**: uncertain claims or predictions;
4. **policy decisions**: deterministic decisions over a frozen evidence/prediction snapshot;
5. **outcomes**: later observations used to recalibrate beliefs and models.

## Locked invariant

> Predictions may be probabilistic. Decisions and execution must be reproducible.

Operational refinement:

- a prediction may contain uncertainty;
- a decision must be reproducible from a frozen DecisionSnapshot;
- an execution plan must be deterministic from the admitted decision;
- side effects must be business-idempotent and replay-safe;
- the external world may still cause different outcomes, which are recorded rather than hidden.

## Bayesian core

Where a claim has a defensible probabilistic model:

`posterior ∝ likelihood(evidence | hypothesis) × prior`

The system MUST persist enough metadata to identify:

- prior family and prior version;
- evidence set and evidence cutoff;
- likelihood/model version;
- posterior value;
- calibration version;
- dependency/correlation group;
- temporal validity/decay policy.

## Confidence envelope

A numeric confidence without provenance is not admissible for material decisions.

Every uncertain material claim should resolve to a confidence envelope containing at least:

- probability or score value;
- semantic meaning of the number;
- method: deterministic | empirical_bayes | calibrated_model | heuristic | human_asserted;
- calibration status;
- evidence references;
- source reliability class;
- prior/model/rule version;
- timestamp and validity window;
- epistemic uncertainty where available;
- aleatoric uncertainty where available;
- correlation group to prevent double counting;
- contradiction state;
- correction/override state.

## Do not fake Bayes

The system MUST NOT:

- multiply arbitrary source confidence values together;
- treat LLM self-confidence as calibrated probability;
- count copied or correlated sources as independent evidence;
- convert missing evidence into negative evidence unless the model explicitly supports that interpretation;
- assign a probability of 1.0 to inferred claims;
- silently promote a heuristic into a calibrated probability.

When a proper likelihood model is unavailable, use a named evidence-confidence score and label it **uncalibrated** or **heuristic**. CEG may use it for prioritizing enrichment or human review, but high-impact autonomous decisions must fail closed on uncalibrated material uncertainty.

## Evidence dependence

Evidence is grouped into dependency clusters. Two web pages quoting the same press release are one effective source family, not two independent confirmations.

Required handling:

1. identify evidence origin when possible;
2. group derivative/copied evidence;
3. apply a correlation discount or single-family likelihood;
4. preserve contradictions rather than averaging them away.

## Temporal belief updates

Sales beliefs decay because organizations and people change.

Time-sensitive beliefs include:

- champion status;
- economic-buyer role;
- current budget;
- competitor presence;
- buying-window intent;
- engagement;
- procurement state;
- pricing;
- expansion signal;
- renewal/churn risk.

Do not simply subtract an arbitrary percentage from the posterior every day. Prefer one of:

- a time-aware likelihood/model;
- discounted sufficient statistics for empirical-Bayes estimates;
- expiry followed by re-enrichment;
- posterior reversion toward a versioned prior under an explicit forgetting policy.

## Belief-to-action flow

```text
Evidence
  ↓
EIE claim + provenance
  ↓
prior / model / likelihood
  ↓
posterior or calibrated confidence
  ↓
CEG graph edge / feature
  ↓
Cypher eligibility
  ↓
action prediction + ranking
  ↓
frozen DecisionSnapshot
  ↓
deterministic policy
  ↓
l9-revops execution
  ↓
outcome
  ↓
calibration / posterior update
```

## Example

Instead of:

`economic_buyer = Bob, confidence = 0.73`

store conceptually:

```yaml
economic_buyer:
  candidate: Bob
  posterior_probability: 0.73
  method: calibrated_model
  prior_ref: revops-role-prior/3
  model_ref: stakeholder-role/7.2
  calibration_ref: stakeholder-role-cal/2026-08
  evidence_refs:
    - crm:contact-role:...
    - email-thread:...
    - meeting-note:...
  correlation_groups:
    - crm_declared_role
    - first_party_interaction
  observed_cutoff: 2026-09-08T15:00:00Z
  valid_until: 2026-10-08T15:00:00Z
  contradiction_state: none
```

If this role is material to an autonomous action and the policy threshold is 0.80, the system does not improvise. It enriches, asks, requires approval, or abstains.

## Enterprise rule

For regulated or Fortune-100 deployments, a decision replay MUST consume the stored posterior/prediction artifact from the original DecisionSnapshot. It MUST NOT rerun an external LLM or mutable web search and pretend that is a replay of the original decision.
