# Changelog

## 12.0.0 — Proof-Carrying Invariant Compiler

Major lifecycle upgrade derived from the L9 Factory invariant corpus and applied without creating new service/orchestration planes.

- added first-class `IdeaInvariantSet` with stable IDs, authority classes, evidence refs, supersession, and violation tests
- added deterministic source-density policy that requires deep invariant harvest for multi-source/historical/evolving idea corpora
- integrated harvest by contract with the existing L9 intelligence-harvest capability instead of cloning a second harvester
- upgraded `ExpandedIdeaDossierPacket` to v2 with source profile, invariant harvest receipt, invariant assessment, evidence IDs, authority classes, and invariant effects
- upgraded Expansion Gate policy to v3 and receipt to v2; locked-invariant conflict, unauthorized supersession, source-binding mismatch, missing required harvest, and broken evidence/invariant refs fail closed
- upgraded decision handoff to v4 with exact invariant-set, gate-policy, and harvest-policy digest bindings
- added `IdeaExpanderDecisionOutput v4` with invariant-addressable decision rationale, accepted Unknowns, and explicit stale dependencies
- added deterministic `decision_bind` operation; the runtime binds decision-node authority but does not adjudicate
- made decision conditions immutable definitions and moved satisfaction evidence into a separate `DecisionEvaluationRequest`
- upgraded `IdeaDecisionPacket`, `IdeaEvaluation`, and `IdeaExecutionPacket` to v2
- added content-addressed `TransformationRun` to every runtime run receipt
- added dependency-directed `revalidation_plan` operation
- split execution authorization from current executor admission with `ExecutionAdmissionReceipt`
- added advisory `IdeaOutcomeSignalPacket` for the existing `l9-meta-injector -> l9-constellation-topology` learning path
- added feedback-loop readiness gate with bounded recursion/quorum/cooling/idempotency/rollback and topology guards
- preserved the rule that intelligence/confidence may compound while authority never compounds implicitly
- added hostile regression coverage for harvest omission, locked-invariant conflict, forged receipts, incomplete invariant coverage, stale proof, unknown executor capability, unsupported improvement claims, and unsafe recursive loops

## 11.4.1 — Fail-Closed Authority Chain

Adversarial review of 11.4.0 reproduced four bypasses of the fail-closed promise.
Each is closed here with the regression that reproduces it.

- decision handoff recomputes the expansion gate and accepts only the receipt the gate itself produces
- ExpansionGateReceipt carries gate_policy_digest
- a BLOCKED handoff can no longer yield a READY receipt
- decision package validation enforces the schema and board decision law
- decision output v3 carries red-team dispositions, executable conditions, vote confidence, and exact input digest
- decision input validation re-runs the real gate and fails closed when runtime is unavailable

## 11.4.0 — Lifecycle Complete

- promoted idea-expander into the canonical lifecycle
- added deterministic expansion gate and exact decision handoff binding
- enforced receipt.input_digest == semantic_digest(expansion_packet)

## 11.3.0 — Expansion Hardened

- added idea-expander
- added deterministic expansion gate
