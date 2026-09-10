# EIE <-> CEG Convergence Loop

This is the surviving core differentiator from the earliest RevOps intelligence work, updated to current authority.

## Canonical loop

```text
source entity / event
      |
      v
EIE broad discovery
  - normalize known facts
  - enrich missing fields
  - infer deterministic/LLM-supported attributes
  - attach confidence/provenance
      |
      v
Gate -> CEG sync/match
  - resolve entity
  - evaluate domain gates
  - score/rank
  - inspect graph context and historical outcomes
  - identify missing evidence that would materially alter ranking
      |
      v
l9-revops convergence controller
  - if decision quality is sufficient: continue play
  - if material evidence gaps remain: request targeted EIE pass
      |
      v
EIE targeted / verification pass
      |
      v
Gate -> CEG re-score
      |
      v
CONVERGED or BOUNDED-UNCERTAINTY decision
```

## Ownership correction

Historical donor documents sometimes described a direct ENRICH <-> GRAPH transport loop. In current architecture neither node knows the other's URL. Movement is routed by Gate, using the SDK wire contract.

The convergence decision may be initiated from RevOps workflow context, EIE's uncertainty surface, or CEG's missing-evidence/explanation surface, but transport remains Gate-owned.

## Termination conditions

Stop iterative enrichment when any terminal condition is met:

1. required hard-gate evidence is resolved;
2. ranking confidence exceeds the play threshold;
3. expected information gain of another enrichment pass is below its cost/friction threshold;
4. maximum pass budget is reached;
5. only non-material unknowns remain;
6. a blocking contradiction requires human review rather than more inference.

## Invariants

- Unknown stays Unknown until evidence changes it.
- A low-confidence inferred field cannot silently satisfy a hard execution gate.
- CEG ranking feedback may request evidence, but EIE remains the inference owner.
- EIE may propose new fields, but CEG domain authority decides whether a field becomes graph/scoring semantics.
- `l9-revops` may require stronger confidence than EIE/CEG defaults for irreversible actions.
