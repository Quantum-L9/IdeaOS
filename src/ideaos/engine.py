"""Deterministic lifecycle logic: routing, promotion, and bounded execution handoff.

The engine decides nothing a human owns. It reads artifacts the lifecycle already
defines and answers three mechanical questions:

  route                   which canonical stage does the evidence place this idea in
  evaluate_packet         what promotion state does this decision imply
  build_execution_packet  what execution, at what maximum realization depth, is authorized

`decide` is deliberately absent. The decision authority is
`modules/idea-expander-decision-node`, and `expansion.py` already fails closed on
an upstream artifact that tries to carry a decision. This module consumes the
decision and its separately selected realization depth; it never widens either.

Promotion to execution is additionally gated by `evaluate_execution_assurance`:
an authorizing decision at an authorized depth still does not cross the boundary
until the execution-assurance contract is satisfied.
"""

from __future__ import annotations

from typing import Any

from .assurance import evaluate_execution_assurance
from .contracts import validate
from .digests import semantic_digest
from .errors import IdeaOSError

AUTHORIZING_DECISIONS = frozenset({"GO", "CONDITIONAL_GO"})
REFUSING_DECISIONS = frozenset({"HOLD", "NO_GO"})
REALIZATION_MODES = frozenset(
    {"NO_REALIZATION", "BLUEPRINT_ONLY", "BUILD_TO_PROVE", "BUILD_TO_SCALE"}
)


class IdeaOSEngine:
    """Stateless deterministic lifecycle interpreter."""

    def route(self, artifact: dict[str, Any]) -> dict[str, Any]:
        """Place an idea at the earliest stage its evidence does not yet satisfy."""
        validate(artifact, "idea_classification.schema.json")
        evidence = artifact["stage_evidence"]

        ladder = (
            ("has_developed_idea_dossier", "create", "no DevelopedIdeaDossier yet"),
            ("has_expansion_packet", "expand", "no ExpandedIdeaDossierPacket yet"),
            (
                "has_ready_expansion_gate_receipt",
                "expansion_gate",
                "expansion dossier is not gated READY yet",
            ),
            ("has_decision_node_input", "decision_handoff", "no IdeaExpanderDecisionNodeInput yet"),
            ("has_authorizing_decision_packet", "decide", "no authorizing IdeaDecisionPacket yet"),
        )
        next_stage = "execute"
        rationale = ["every lifecycle artifact is present; the idea is ready to execute"]
        for key, stage, why in ladder:
            if not evidence.get(key, False):
                next_stage, rationale = stage, [why]
                break
        decision = {
            "schema": "ideaos.route-decision/v1",
            "idea_id": artifact["idea_id"],
            "next_stage": next_stage,
            "rationale": rationale,
            "input_digest": semantic_digest(artifact),
        }
        validate(decision, "route_decision.schema.json")
        return decision

    def evaluate_packet(self, artifact: dict[str, Any]) -> dict[str, Any]:
        """Read promotion readiness without widening the selected realization depth."""
        validate(artifact, "idea_decision_packet.schema.json")
        decision = artifact["decision"]
        realization_mode = artifact["realization"]["mode"]
        conditions = artifact.get("conditions") or []
        unmet = [c["id"] for c in conditions if not c["met"]]
        if decision == "GO":
            state, reasons = (
                "execution_ready",
                [f"decision node returned GO at realization depth {realization_mode}"],
            )
        elif decision == "CONDITIONAL_GO" and not unmet:
            state, reasons = (
                "execution_ready",
                [
                    "decision node returned CONDITIONAL_GO, every condition is met, "
                    f"and realization depth is {realization_mode}"
                ],
            )
        elif decision == "CONDITIONAL_GO":
            state, reasons = "conditional", [f"{len(unmet)} condition(s) not met"]
        elif decision == "HOLD":
            state, reasons = "blocked", ["decision node returned HOLD"]
        elif decision == "NO_GO":
            state, reasons = "rejected", ["decision node returned NO_GO"]
        else:  # pragma: no cover - schema enum forbids this
            raise IdeaOSError(f"unsupported decision: {decision}")
        promotion: dict[str, Any] = {"state": state, "reasons": reasons}
        if unmet:
            promotion["unmet_conditions"] = unmet

        evaluation: dict[str, Any] = {
            "schema": "ideaos.idea-evaluation/v2",
            "idea_id": artifact["idea_id"],
            "decision": decision,
            "realization_mode": realization_mode,
            "computed_promotion": promotion,
            "input_digest": semantic_digest(artifact),
        }
        validate(evaluation, "idea_evaluation.schema.json")
        return evaluation

    def build_execution_packet(
        self,
        artifact: dict[str, Any],
        *,
        decision_ref: str | None = None,
        produced_at: str | None = None,
    ) -> dict[str, Any]:
        """Turn a decision into a depth-bounded execute-stage packet.

        The realization object is copied verbatim from the decision packet and is
        a maximum downstream depth. Reaching a BUILD_TO_PROVE target does not authorize
        BUILD_TO_SCALE; a new IdeaOS decision is required after the reassessment trigger.

        Promotion is additionally gated by the execution-assurance contract.
        """
        evaluation = self.evaluate_packet(artifact)
        state = evaluation["computed_promotion"]["state"]
        decision = artifact["decision"]
        realization = dict(artifact["realization"])
        realization_mode = realization["mode"]

        if state == "execution_ready":
            assurance_ok, assurance_reasons = evaluate_execution_assurance(
                artifact.get("execution_assurance")
            )
            if assurance_ok:
                status = "execution_authorized"
                reasons = [
                    f"{decision} promotes to execution_ready at maximum depth "
                    f"{realization_mode} and execution assurance is satisfied"
                ]
            else:
                status = "blocked"
                reasons = [
                    "decision authorizes promotion but execution assurance blocks it",
                    *assurance_reasons,
                ]
        elif decision in REFUSING_DECISIONS:
            status = "no_execution_required"
            reasons = [f"{decision} authorizes no realization"]
        else:
            status = "blocked"
            reasons = list(evaluation["computed_promotion"]["reasons"])

        packet: dict[str, Any] = {
            "schema": "ideaos.idea-execution-packet/v2",
            "idea_id": artifact["idea_id"],
            "status": status,
            "realization": realization,
            "reasons": reasons,
            "input_digest": semantic_digest(artifact),
        }
        if decision_ref is not None:
            packet["decision_ref"] = decision_ref
        if produced_at is not None:
            packet["produced_at"] = produced_at
        validate(packet, "idea_execution_packet.schema.json")
        return packet


__all__ = [
    "AUTHORIZING_DECISIONS",
    "REFUSING_DECISIONS",
    "REALIZATION_MODES",
    "IdeaOSEngine",
]
