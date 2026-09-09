---
name: idea-expander
description: Expand and harden a raw or developed idea into an IdeaOS-native proof-carrying dossier before decision-node evaluation. Use for wide/deep opportunity expansion, Dream-Invariant-Wedge-Proof refinement, invariant harvesting, evidence/authority separation, candidate convergence, and deterministic handoff. Do not adjudicate GO/HOLD/NO_GO or perform execution.
---

# Idea Expander — IdeaOS 12

Turn an idea into a stronger focused dossier while proving that it is still the same idea.

## Authority

1. Explicit current user intent and USER_LOCKED constraints.
2. Source-governing artifacts and explicit supersession rules.
3. Current IdeaOS Dream / Invariant / Wedge / Proof doctrine.
4. Verified evidence and current repository/system facts.
5. This module's expansion, harvest, and handoff contracts.
6. `UNKNOWN` rather than invention.

Confidence never creates authority. A high-confidence inference remains advisory until an authority-bearing contract admits it.

## Workflow

1. **Bind sources.** Inventory sources, versions, supersession, naming transitions, ownership transitions, and conversation evolution. Emit `source_profile`.
2. **Extract center.** Freeze Dream / Invariant / Wedge / Proof without improving it.
3. **Seed `IdeaInvariantSet`.** Assign stable IDs to locked/provisional invariants, authority classes, evidence refs, and falsifiable violation tests.
4. **Expand wide.** Explore adjacent opportunities that can materially improve the idea.
5. **Expand deep.** Explore hidden capabilities, substrate leverage, learning loops, network effects, defensibility, and downstream option value.
6. **Apply independent lenses.** Preserve at least one skeptic/opposition lens when material.
7. **Profile harvest need.** Read `references/invariant-harvest.md`. If source-density policy requires a harvest, use the existing L9 intelligence-harvest capability. Do not clone a second harvester inside IdeaOS.
8. **Merge harvested invariants.** Every harvested concept receives a stable invariant ID or an explicit rejected/deferred/superseded disposition. Donor mechanics never override stronger IdeaOS semantics.
9. **Return to center.** Give every discovery exactly one disposition and every invariant exactly one `invariant_assessment` status.
10. **Cross-artifact hardening.** Resolve evidence refs, invariant refs, supersession targets, locked-invariant conflicts, and material Unknowns. Do not convert uncertainty into confidence.
11. **Emit dossier.** Produce `ExpandedIdeaDossierPacket v2` matching `references/expansion-packet.schema.json`.
12. **Validate.** Run the package validator. Deterministic failure means not ready.
13. **Gate.** Submit the exact packet to IdeaOS `expansion_gate`. The gate proves discovery/disposition closure, invariant continuity, harvest closure, source binding, and evidence/reference integrity.
14. **Bind handoff.** Use `decision_handoff` to produce `IdeaExpanderDecisionNodeInput v4`, binding packet, invariant set, gate policy, and harvest policy digests.
15. **Handoff.** Pass only the validated input to `idea-expander-decision-node`. Do not adjudicate.

## Expansion laws

- The invariant is a first-class continuity object, not only a sentence inside the center.
- Expansion may strengthen a LOCKED invariant but may not silently contradict or supersede it.
- Superseding a LOCKED invariant requires an explicit authority reference.
- Evidence has two axes: epistemic class and authority class.
- `VERIFIED`, `SUPPORTED_INFERENCE`, `HYPOTHESIS`, and `UNKNOWN` stay distinct.
- Candidate/inferred material may improve planning but cannot become authority merely by transit.
- Prefer a stronger wedge over a larger vision.
- Dense historical source corpora must be harvested before gate, not after finalization.
- Cross-artifact truth means the center, discoveries, invariants, evidence, dispositions, and handoff agree.
- No execution plan is emitted from EXPAND.

## Failure conditions

Fail the handoff when any of these remain:
- missing Dream / Invariant / Wedge / Proof;
- required deep invariant harvest not run;
- source/invariant digest mismatch;
- LOCKED invariant conflict;
- unauthorized LOCKED invariant supersession;
- missing invariant assessment coverage;
- unresolved evidence or invariant references;
- material Unknown represented as fact;
- every attractive branch absorbed into the center;
- execution planning or GO/HOLD/NO_GO performed upstream.

## Resources

- `references/composition.md`
- `references/expansion-protocol.md`
- `references/invariant-harvest.md`
- `references/output-contract.md`
- `references/expansion-packet.schema.json`
- `scripts/validate_expansion_package.py`
