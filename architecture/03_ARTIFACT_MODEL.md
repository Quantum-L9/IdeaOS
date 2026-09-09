# Artifact Model — IdeaOS 12

Canonical lifecycle artifacts:

1. `IdeaClassification v2`
2. `RouteDecision v2`
3. `Center` — Dream / Invariant / Wedge / Proof
4. `IdeaInvariantSet v1` — stable continuity IDs, authority, evidence, violation tests
5. `ExpandedIdeaDossierPacket v2` — expansion + source profile + harvest + invariant assessment
6. `ExpansionGateReceipt v2` — deterministic discovery/invariant/evidence/harvest closure
7. `IdeaExpanderDecisionNodeInput v4` — exact packet/invariant/policy binding
8. `IdeaExpanderDecisionOutput v4` — adjudication + red-team + invariant/evidence basis + stale dependencies
9. `IdeaDecisionPacket v2` — immutable runtime-bound decision authority
10. `DecisionEvaluationRequest` / `IdeaEvaluation v2` — current condition evidence, separate from the decision packet
11. `IdeaExecutionPacket v2` — execution authorization, not current executor readiness
12. `ExecutionAdmissionReceipt v1` — fresh target/capability/authority/freshness admission
13. downstream owner-native execution receipts
14. `IdeaOutcomeSignalPacket v1` — advisory outcome learning handoff

Cross-cutting proof artifacts:
- `TransformationRun v1` — content-addressed identity for each deterministic runtime operation
- `RevalidationPlan v1` — changed dependency -> affected stale descendants
- `FeedbackLoopReadiness v1` — convergence/authority admission for recursive learning loops

Truth boundaries:
- expansion packet is not authorization;
- decision output is not execution topology;
- GO is not current executor admission;
- local executor success is not push/PR/merge/deploy;
- advisory outcome signal is not canonical world-model truth.
