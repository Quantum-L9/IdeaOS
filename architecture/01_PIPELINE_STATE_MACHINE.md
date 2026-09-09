# Pipeline State Machine — IdeaOS 12

```text
CREATED
  -> EXPANDING
  -> INVARIANTS_BOUND
  -> HARVESTING?                 # only when source-density policy requires it
  -> EXPANSION_PACKET_EMITTED
  -> EXPANSION_GATE
  -> EXPANDED_READY
  -> DECISION_HANDOFF_BOUND
  -> DECIDING
  -> DECISION_OUTPUT_EMITTED
  -> DECISION_BOUND
  -> EXECUTION_AUTHORIZATION
  -> EXECUTION_ADMISSION
  -> EXECUTION
  -> OUTCOME_SIGNAL
```

Cross-cutting operations:

```text
any changed revision -> REVALIDATION_PLAN -> stale descendants only
recursive learning proposal -> FEEDBACK_LOOP_GATE -> READY | BLOCKED | UNKNOWN
```

Hard stops:
- required harvest not run cannot reach decision;
- LOCKED invariant conflict cannot reach decision;
- a forged/stale expansion receipt cannot reach decision;
- a decision output not bound to its exact v4 input cannot authorize execution;
- GO/CONDITIONAL_GO is authorization, not executor admission;
- stale proof, failed capability, failed authority, or UNKNOWN executor admission cannot execute;
- outcome feedback cannot write canonical world-model truth;
- MISSING or UNKNOWN recursive-loop safety controls cannot activate a loop.
