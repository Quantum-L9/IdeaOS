---
name: idea-expander-decision-node
description: Evaluate an IdeaOS Expanded Idea Dossier after creative expansion and before execution authorization. Use when a validated idea-expander handoff must undergo three-perspective SWOT, business-plan synthesis, red-team refinement, realization-depth selection, and independent polycognitive board adjudication to produce GO, CONDITIONAL_GO, HOLD, or NO_GO with evidence-linked conditions and a bounded realization strategy. Do not use to perform the upstream expansion itself or to create implementation code.
---

# Idea Expander Decision Node

Convert a validated expanded dossier into an evidence-linked, condition-bearing decision **and an explicit realization-depth recommendation**.

## Authority

1. Current user intent and locked constraints.
2. Validated `idea-expander` handoff and source authority.
3. Verified external evidence and current L9 capability evidence.
4. This node's evaluation contracts.
5. `Unknown` rather than invention.

Read `references/node-operating-contract.md` and `references/realization-depth-doctrine.md` before adjudication.

## Required upstream contract

Require the exact `expansion_packet.json` produced by `idea-expander` together with its matching `ExpansionGateReceipt`. The node input MUST be `ideaos.decision-node-input/v3` (`IdeaExpanderDecisionNodeInput v3`); its receipt `input_digest` MUST equal the semantic digest of the dossier being consumed. Reject a handoff that:

- lacks Dream / Invariant / Wedge / Proof;
- hides material Unknowns;
- omits candidate dispositions;
- contains a final GO/HOLD/NO_GO decision authored by the expander;
- is marked `BLOCKED` by the expansion gate;
- omits the ExpansionGateReceipt;
- has an `idea_id` mismatch;
- has a gate-receipt digest that does not match the exact dossier;
- was modified after expansion validation.

## Workflow

1. Validate the node input with `scripts/validate_decision_input.py`.
2. Run the three mandatory perspectives using `references/three-perspective-swot.md`.
3. Build the unified feasibility and leverage register.
4. Evaluate realization depth using `references/realization-depth-doctrine.md`.
5. Produce the business-plan handoff using `references/business-plan-handoff.md` at the selected realization depth rather than assuming a full operating company.
6. Red-team both the idea and the realization strategy using `references/red-team-protocol.md`.
7. Refine only to address verified findings; do not erase dissent or uncertainty.
8. Convene the independent board using `references/polycognitive-board.md`.
9. Aggregate decision votes and realization-mode preferences independently; never let `GO` silently mean `BUILD_TO_SCALE`.
10. Emit `decision_package.json` matching `schemas/decision-output.schema.json`.
11. Validate with `scripts/validate_decision_package.py`.

## Mandatory perspectives

- **Autonomous deployability**: can authorized agents and L9 build, operate, validate, observe, and improve it safely, and what is the minimum proof surface required?
- **Marketability / saleability**: can a defined customer understand, trust, acquire, use, and retain it, and does a strategic partner or acquirer already own the downstream stack?
- **Profitability / economic resilience**: can it produce attractive cash economics and defensible compounding value, including value captured through sale, licensing, partnership, or owned scale?

## Realization-depth law

The node must distinguish **authorization to proceed** from **authorization to build deeply**.

Allowed realization modes:

- `NO_REALIZATION`
- `BLUEPRINT_ONLY`
- `BUILD_TO_PROVE`
- `BUILD_TO_SCALE`

Apply the invariant:

> Authorizing an idea does not authorize unlimited realization depth.

Prefer the shallowest mode that preserves material upside, removes the next value-critical uncertainty, and protects bargaining power. Potential scalability in a strategic buyer's hands may increase the idea's value without requiring the originator to build the entire downstream company.

## Decision law

- `GO`: issue downstream execution authorization at the separately selected realization depth.
- `CONDITIONAL_GO`: issue authorization only with named proof gates, owners, triggers, and failure consequences, bounded by the selected realization depth.
- `HOLD`: no product realization authorization; issue evidence-acquisition / repair plan.
- `NO_GO`: stop; preserve resurrection conditions if any.

Unknown evidence never becomes confidence by rhetoric. Strategic-buyer scale is a hypothesis until evidenced.

## Resources

- `references/node-operating-contract.md`
- `references/realization-depth-doctrine.md`
- `references/three-perspective-swot.md`
- `references/business-plan-handoff.md`
- `references/red-team-protocol.md`
- `references/polycognitive-board.md`
- `schemas/node-input.schema.json`
- `schemas/decision-output.schema.json`
- `scripts/validate_decision_input.py`
- `scripts/validate_decision_package.py`
