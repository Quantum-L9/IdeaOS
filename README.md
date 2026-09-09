# IdeaOS 12 — Proof-Carrying Idea Compiler

IdeaOS keeps the canonical shorthand:

```text
create -> expand -> decide -> execute
```

The mechanical lifecycle is now stronger:

```text
CREATE
  -> EXPAND + IdeaInvariantSet + conditional deep invariant harvest
  -> ExpandedIdeaDossierPacket v2
  -> EXPANSION GATE v3
  -> ExpansionGateReceipt v2
  -> DECISION HANDOFF v4
  -> IdeaExpanderDecisionNodeInput v4
  -> DECIDE
  -> IdeaExpanderDecisionOutput v4
  -> DECISION BIND
  -> IdeaDecisionPacket v2
  -> EXECUTION PACKET
  -> IdeaExecutionPacket v2
  -> fresh EXECUTION ADMISSION
  -> l9-idea-execute
  -> advisory OUTCOME FEEDBACK
  -> l9-meta-injector -> l9-constellation-topology
```

## What 12.0 changes

IdeaOS 11.4 proved one critical principle: a decision handoff is authoritative only for the exact dossier and gate policy that produced it. IdeaOS 12 generalizes that principle across the lifecycle.

- **First-class invariant continuity.** `IdeaInvariantSet` gives locked intent stable IDs, authority classes, evidence refs, and falsifiable violation tests.
- **Deep harvest before freeze.** Dense/historical/evolving sources deterministically require the existing L9 intelligence-harvest capability before Expansion Gate.
- **Invariant-preservation Expansion Gate.** Locked conflicts, unauthorized supersession, stale source binding, and unresolved cross-artifact refs fail closed.
- **Cross-artifact truth.** Dossier, invariant set, evidence, gate receipt, decision basis, and execution authorization must agree.
- **Content-addressed transformation lineage.** Every deterministic runtime operation emits a `TransformationRun` in its run receipt.
- **Dependency-directed revalidation.** Changed artifacts invalidate only affected descendants; unrelated proof remains current.
- **Epistemics and authority are separate.** Confidence can compound; authority cannot.
- **Decision rationale is invariant-addressable.** Authorizing decisions must explicitly account for every LOCKED invariant.
- **GO is not executor admission.** A separate `ExecutionAdmissionReceipt` proves current target, capability, freshness, and authority before execution starts.
- **Outcome learning is advisory.** Runtime outcomes return as typed signals to the existing Meta Injector / Topology world-model path; IdeaOS never writes canonical world-model truth directly.
- **Self-improvement loops are governed.** Recursive loops require generation bounds, quorum, cooling, idempotency, rollback, and applicable anti-pattern guards. MISSING blocks; UNKNOWN is not READY.

## Authority boundary

The expander discovers and converges. It does not decide.
The decision node adjudicates. It does not execute.
The IdeaOS runtime validates, binds, and proves. It does not reinterpret semantic authority.
Execution admission proves readiness now. It does not change GO/HOLD/NO_GO.
Outcome feedback may inform future ideas. It cannot widen authority.

See `pipeline/IDEA_LIFECYCLE.yaml` and `architecture/07_PROOF_CARRYING_IDEA_COMPILER.md`.

## Repository boundary

IdeaOS remains outside Constellation. It decides whether an idea should be built and emits bounded downstream artifacts. It does not absorb execution topology, the L9 world model, the intelligence harvester, or downstream owner-native executors.
