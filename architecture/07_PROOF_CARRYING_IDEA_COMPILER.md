# IdeaOS 12 — Proof-Carrying Idea Compiler

IdeaOS 12 generalizes the existing exact-dossier gate binding into a lifecycle-wide law:

> every material transformation is revision-bound, evidence-carrying, incrementally revalidated, and unable to manufacture its own authority.

## Core objects
- `IdeaInvariantSet`: stable continuity contract for intent.
- `TransformationRun`: content-addressed lineage for deterministic runtime transitions.
- `RevalidationPlan`: dependency-directed invalidation; unrelated proof survives.
- `IdeaDecisionPacket`: runtime-bound authorization carrying invariant/evidence rationale.
- `ExecutionAdmissionReceipt`: current executor/target/freshness/authority readiness, separate from GO.
- `IdeaOutcomeSignalPacket`: advisory outcome learning only.
- `FeedbackLoopReadiness`: bounded recursion gate for self-improvement loops.

## Authority planes
- EXPAND discovers and strengthens; it cannot decide.
- DECIDE adjudicates; it cannot execute.
- IdeaOS runtime binds and validates; it cannot reinterpret semantic authority.
- Execution admission checks current readiness; it cannot change GO/HOLD/NO_GO.
- Outcome feedback may raise confidence and improve future planning; it cannot widen authority.

## Epistemic plane
Knowledge class and authority class are independent axes. `SUPPORTED_INFERENCE` with high confidence may still be `ADVISORY`.

## Incremental recompilation
If an upstream artifact changes, only it and downstream descendants become stale. Siblings retain current proof. This turns IdeaOS packs into incrementally recompilable decision systems rather than monolithic documents.

## World-model return path
Outcome feedback is emitted as a derived measurement with no canonical-write authority and is handed to the existing `l9-meta-injector -> l9-constellation-topology` pipeline.

## Self-improvement safety
Recursive loops must prove generation bound, quorum, cooling, idempotency, rollback, and applicable anti-pattern guards. MISSING blocks; UNKNOWN is not READY.
