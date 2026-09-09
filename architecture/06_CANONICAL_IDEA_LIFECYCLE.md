# Canonical Idea Lifecycle — IdeaOS 12

The public shorthand remains:

```text
create -> expand -> decide -> execute
```

The mechanically guarded path is:

```text
CREATE
  -> EXPAND
     -> source profile
     -> IdeaInvariantSet
     -> deep invariant harvest when required
     -> return-to-center invariant assessment
  -> ExpandedIdeaDossierPacket v2
  -> EXPANSION GATE
  -> ExpansionGateReceipt v2
  -> DECISION HANDOFF
  -> IdeaExpanderDecisionNodeInput v4
  -> DECIDE
  -> IdeaExpanderDecisionOutput v4
  -> DECISION BIND
  -> IdeaDecisionPacket v2
  -> EXECUTION PACKET
  -> IdeaExecutionPacket v2
  -> EXECUTION ADMISSION
  -> ExecutionAdmissionReceipt
  -> EXECUTE -> l9-idea-execute
```

## Generalized critical invariant

11.4 proved that a gate receipt is authoritative only for the exact dossier and gate policy that produced it. 12.0 generalizes the same law:

> Every material downstream authorization is valid only for the exact immutable revisions, invariant set, evidence, policy, and dependency state it binds.

Changing a dependency does not erase history. It makes affected descendants `STALE` until revalidated.

## Authority

- `idea-expander` owns creative expansion and return-to-center convergence.
- the existing L9 intelligence-harvest capability owns semantic harvesting when invoked; IdeaOS owns admission of the harvest into its invariant set.
- `expansion_gate` owns deterministic expansion/invariant/evidence closure.
- `decision_handoff` owns exact packet + invariant + policy binding.
- `idea-expander-decision-node` alone owns GO / CONDITIONAL_GO / HOLD / NO_GO.
- `decision_bind` binds that adjudication to an immutable runtime packet; it never changes the decision.
- `execution_packet` compiles authorization; it does not claim current executor readiness.
- `execution_admission` owns the current freshness/capability/authority readiness question.
- `l9-idea-execute` and its downstream owners retain execution topology and mutation boundaries.
- outcome feedback is advisory and enters the existing world-model ingestion path without canonical-write authority.

## Epistemics and authority

Epistemic confidence and authority are independent. An inference may become more probable without becoming more authorized. Candidate or inferred material cannot silently enter a locked invariant, decision basis, or execution authority path.

## Direct-entry rules

Direct decide requires exact v2 expansion packet + matching READY v2 gate receipt + all digest/policy bindings.
Direct execute requires bound v2 decision packet + separately evidenced conditions + current v2 execution packet + ADMITTED execution receipt.
There is no trust-by-claim bypass.
