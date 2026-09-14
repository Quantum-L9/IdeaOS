"""Deterministic lifecycle logic: routing, promotion, and execution handoff.

The engine never owns `decide`. It consumes the decision node's packet and
mechanically determines whether that decision may cross the execution boundary.
"""

from __future__ import annotations

from typing import Any

from .assurance import evaluate_execution_assurance
from .contracts import validate
from .digests import semantic_digest
from .errors import IdeaOSError

AUTHORIZING_DECISIONS = frozenset({"GO", "CONDITIONAL_GO"})
REFUSING_DECISIONS = frozenset({"HOLD", "NO_GO"})


class IdeaOSEngine:
    """Stateless deterministic lifecycle mechanics."""

    def route(self, artifact: dict[str, Any]) -> dict[str, Any]:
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
        validate(artifact, "idea_decision_packet.schema.json")
        decision = artifact["decision"]
        conditions = artifact.get("conditions") or []
        unmet = [c["id"] for c in conditions if not c["met"]]
        if decision == "GO":
            state, reasons = "execution_ready", ["decision node returned GO"]
        elif decision == "CONDITIONAL_GO" and not unmet:
            state, reasons = (
                "execution_ready",
                ["decision node returned CONDITIONAL_GO and every condition is met"],
            )
        elif decision == "CONDITIONAL_GO":
            state, reasons = "conditional", [f"{len(unmet)} condition(s) not met"]
        elif decision == "HOLD":
            state, reasons = "blocked", ["decision node returned HOLD"]
        elif decision == "NO_GO":
            state, reasons = "rejected", ["decision node returned NO_GO"]
        else:
            raise IdeaOSError(f"unsupported decision: {decision}")
        promotion: dict[str, Any] = {"state": state, "reasons": reasons}
        if unmet:
            promotion["unmet_conditions"] = unmet
        evaluation = {
            "schema": "ideaos.idea-evaluation/v1",
            "idea_id": artifact["idea_id"],
            "decision": decision,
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
        evaluation = self.evaluate_packet(artifact)
        state = evaluation["computed_promotion"]["state"]
        decision = artifact["decision"]

        if state == "execution_ready":
            assurance_ok, assurance_reasons = evaluate_execution_assurance(
                artifact.get("execution_assurance")
            )
            if assurance_ok:
                status = "execution_authorized"
                reasons = [
                    f"{decision} promotes to execution_ready and execution assurance is satisfied"
                ]
            else:
                status = "blocked"
                reasons = [
                    "decision authorizes promotion but execution assurance blocks it",
                    *assurance_reasons,
                ]
        elif decision in REFUSING_DECISIONS:
            status = "no_execution_required"
            reasons = [f"{decision} authorizes no execution"]
        else:
            status = "blocked"
            reasons = list(evaluation["computed_promotion"]["reasons"])

        packet = {
            "schema": "ideaos.idea-execution-packet/v1",
            "idea_id": artifact["idea_id"],
            "status": status,
            "reasons": reasons,
            "input_digest": semantic_digest(artifact),
        }
        if decision_ref is not None:
            packet["decision_ref"] = decision_ref
        if produced_at is not None:
            packet["produced_at"] = produced_at
        validate(packet, "idea_execution_packet.schema.json")
        return packet


__all__ = ["AUTHORIZING_DECISIONS", "REFUSING_DECISIONS", "IdeaOSEngine"]
