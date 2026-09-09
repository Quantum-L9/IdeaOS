---
name: idea-expander-decision-node
description: Adjudicate exactly one validated IdeaOS 12 decision input into GO, CONDITIONAL_GO, HOLD, or NO_GO with red-team evidence, invariant-addressable rationale, explicit stale dependencies, and preserved dissent. Do not perform expansion or execution.
---

# Idea Expander Decision Node — IdeaOS 12

The node owns adjudication. It does not own expansion, runtime binding, executor admission, or execution.

## Required upstream contract
Require `IdeaExpanderDecisionNodeInput v4`. Reject anything lacking a current READY gate receipt, exact packet/invariant/policy bindings, or a clean invariant assessment.

## Workflow
1. Validate input with `scripts/validate_decision_input.py`.
2. Run deployability, marketability, and economics perspectives.
3. Red-team all material claims; preserve finding history.
4. Refine only to close evidenced findings.
5. Convene the independent board; preserve minority dissent.
6. Adjudicate `GO | CONDITIONAL_GO | HOLD | NO_GO`.
7. Bind the rationale to stable invariant IDs in `invariant_basis` and `decision_basis`.
8. For authorizing decisions, cover every LOCKED invariant or do not emit an authorizing result.
9. Declare `stale_if`: the source/policy/assumption identities whose change requires revalidation.
10. Keep conditions immutable as gate definitions: `id`, `gate`, `owner`, `trigger`, `failure_consequence`. Do not mark them met here.
11. Emit `IdeaExpanderDecisionOutput v4` and validate it.
12. Handoff to IdeaOS `decision_bind`. The runtime proves binding; it does not change the decision.

## Decision laws
- Unresolved critical findings force HOLD or NO_GO.
- A critical finding converted to a condition forbids unconditional GO.
- CONDITIONAL_GO requires executable gates.
- GO carries no conditions.
- Minority votes require a dissent register.
- Confidence never manufactures authority.
- An authorizing decision must explicitly account for every LOCKED invariant.
- Decision validity is revision-bound; changed `stale_if` dependencies invalidate downstream authorization.

## Output proof surfaces
- exact decision-node-input digest;
- red-team findings and dispositions;
- board votes and dissent;
- invariant basis;
- criterion-level decision basis with evidence refs and invariant refs;
- accepted Unknowns;
- stale dependencies;
- immutable conditions;
- produced-at observation.
