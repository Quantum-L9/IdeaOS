"""Deterministic lifecycle logic for proof-carrying IdeaOS 12.

The engine still does not decide whether an idea is good. It routes evidence,
reads the decision node's bound authorization, evaluates explicit condition
evidence, and emits an execution *authorization* packet. Fresh executor admission
is a separate runtime operation.
"""

from __future__ import annotations

from typing import Any

from .contracts import validate
from .decision import AUTHORIZING_DECISIONS, STOPPED_DECISIONS
from .digests import semantic_digest
from .errors import IdeaOSError

REFUSING_DECISIONS = STOPPED_DECISIONS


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
                "expanded dossier has no current READY gate receipt",
            ),
            (
                "has_decision_node_input",
                "decision_handoff",
                "validated expansion has not been bound to DECIDE",
            ),
            (
                "has_decision_node_output",
                "decide",
                "decision node has not adjudicated the bound input",
            ),
            (
                "has_bound_decision_packet",
                "decision_bind",
                "decision output has not been runtime-bound to its exact input/invariants",
            ),
            (
                "has_execution_packet",
                "execution_packet",
                "authorizing decision has not been compiled into an execution authorization packet",
            ),
            (
                "has_execution_admission_receipt",
                "execution_admission",
                "execution is authorized but current executor/target admission is not proven",
            ),
        )
        next_stage = "execute"
        rationale = ["authorization and fresh execution admission are both present"]
        for key, stage, why in ladder:
            if not evidence.get(key, False):
                next_stage = stage
                rationale = [why]
                break
        decision = {
            "schema": "ideaos.route-decision/v2",
            "idea_id": artifact["idea_id"],
            "next_stage": next_stage,
            "rationale": rationale,
            "input_digest": semantic_digest(artifact),
        }
        validate(decision, "route_decision.schema.json")
        return decision

    def evaluate_packet(self, request: dict[str, Any]) -> dict[str, Any]:
        """Evaluate immutable decision conditions against separately supplied evidence."""

        validate(request, "decision_evaluation_request.schema.json")
        artifact = request["decision_packet"]
        decision = artifact["decision"]
        condition_defs = artifact.get("conditions") or []
        condition_ids = [c["id"] for c in condition_defs]
        rows = request["condition_evidence"]
        evidence_ids = [c["condition_id"] for c in rows]
        if len(evidence_ids) != len(set(evidence_ids)):
            raise IdeaOSError("duplicate condition evidence rows are forbidden")
        unknown_ids = sorted(set(evidence_ids) - set(condition_ids))
        if unknown_ids:
            raise IdeaOSError(f"condition evidence references unknown conditions: {unknown_ids}")

        by_id = {row["condition_id"]: row for row in rows}
        missing = sorted(set(condition_ids) - set(by_id))
        unsatisfied = sorted(
            cid for cid, row in by_id.items() if row["status"] == "UNSATISFIED"
        )
        unknown = sorted(cid for cid, row in by_id.items() if row["status"] == "UNKNOWN")

        if decision == "GO":
            state, reasons = "execution_ready", ["decision node returned GO"]
        elif decision == "CONDITIONAL_GO" and not missing and not unsatisfied and not unknown:
            state, reasons = (
                "execution_ready",
                ["CONDITIONAL_GO and every separately evidenced condition is SATISFIED"],
            )
        elif decision == "CONDITIONAL_GO":
            state = "conditional"
            reasons = [
                f"conditions unresolved: missing={missing} unsatisfied={unsatisfied} unknown={unknown}"
            ]
        elif decision == "HOLD":
            state, reasons = "blocked", ["decision node returned HOLD"]
        elif decision == "NO_GO":
            state, reasons = "rejected", ["decision node returned NO_GO"]
        else:  # pragma: no cover
            raise IdeaOSError(f"unsupported decision: {decision}")

        promotion: dict[str, Any] = {"state": state, "reasons": reasons}
        unresolved = sorted(set(missing + unsatisfied + unknown))
        if unresolved:
            promotion["unresolved_conditions"] = unresolved

        evaluation = {
            "schema": "ideaos.idea-evaluation/v2",
            "idea_id": artifact["idea_id"],
            "decision": decision,
            "decision_packet_digest": semantic_digest(artifact),
            "computed_promotion": promotion,
            "input_digest": semantic_digest(request),
        }
        validate(evaluation, "idea_evaluation.schema.json")
        return evaluation

    def build_execution_packet(
        self,
        request: dict[str, Any],
        *,
        decision_ref: str | None = None,
        produced_at: str | None = None,
    ) -> dict[str, Any]:
        """Compile decision authority into execution authorization, not admission."""

        validate(request, "execution_packet_request.schema.json")
        artifact = request["decision_packet"]
        evaluation = self.evaluate_packet(
            {
                "schema": "ideaos.decision-evaluation-request/v1",
                "decision_packet": artifact,
                "condition_evidence": request["condition_evidence"],
            }
        )
        state = evaluation["computed_promotion"]["state"]
        decision = artifact["decision"]

        if state == "execution_ready":
            status = "execution_authorized"
            reasons = [f"{decision} currently satisfies IdeaOS promotion conditions"]
        elif decision in REFUSING_DECISIONS:
            status = "no_execution_required"
            reasons = [f"{decision} authorizes no execution"]
        else:
            status = "blocked"
            reasons = list(evaluation["computed_promotion"]["reasons"])

        packet: dict[str, Any] = {
            "schema": "ideaos.idea-execution-packet/v2",
            "idea_id": artifact["idea_id"],
            "status": status,
            "reasons": reasons,
            "decision_packet_digest": semantic_digest(artifact),
            "invariant_set_digest": artifact["invariant_set_digest"],
            "invariant_refs": list(artifact["invariant_basis"]),
            "stale_if": list(artifact["stale_if"]),
            "execution_admission_required": status == "execution_authorized",
            "work_items": list(request.get("work_items") or []),
            "input_digest": semantic_digest(request),
        }
        if decision_ref is not None:
            packet["decision_ref"] = decision_ref
        if produced_at is not None:
            packet["produced_at"] = produced_at

        validate(packet, "idea_execution_packet.schema.json")
        return packet


__all__ = ["AUTHORIZING_DECISIONS", "REFUSING_DECISIONS", "IdeaOSEngine"]
