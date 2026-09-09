"""Bind decision-node authority to exact invariants, evidence, and input identity."""

from __future__ import annotations

from typing import Any

from .contracts import validate
from .digests import semantic_digest
from .errors import IdeaOSError

AUTHORIZING_DECISIONS = frozenset({"GO", "CONDITIONAL_GO"})
STOPPED_DECISIONS = frozenset({"HOLD", "NO_GO"})


def decision_output_blockers(
    node_input: dict[str, Any], node_output: dict[str, Any]
) -> list[str]:
    """Recompute semantic decision-law failures at the runtime boundary."""

    validate(node_input, "decision_node_input.schema.json")
    validate(node_output, "decision_node_output.schema.json")
    blockers: list[str] = []

    if node_output["idea_id"] != node_input["expansion_packet"]["idea_id"]:
        blockers.append("DECISION_IDEA_ID_MISMATCH")
    if node_output["decision_node_input_digest"] != semantic_digest(node_input):
        blockers.append("DECISION_INPUT_DIGEST_MISMATCH")

    decision = node_output["decision"]
    conditions = node_output["conditions"]
    findings = node_output["red_team"]["findings"]
    critical = [f for f in findings if f["severity"] == "critical"]

    unresolved = [f["id"] for f in critical if f["disposition"] == "unresolved"]
    if unresolved and decision not in STOPPED_DECISIONS:
        blockers.append("UNRESOLVED_CRITICAL_FINDING")

    conditioned = [
        f["id"] for f in critical if f["disposition"] == "converted_to_condition"
    ]
    if conditioned and decision == "GO":
        blockers.append("CRITICAL_FINDING_FORBIDS_UNCONDITIONAL_GO")
    if decision == "CONDITIONAL_GO" and not conditions:
        blockers.append("CONDITIONAL_GO_REQUIRES_EXECUTABLE_GATE")
    if decision == "GO" and conditions:
        blockers.append("GO_CANNOT_CARRY_CONDITIONS")

    minority = sorted({v["member"] for v in node_output["board_votes"] if v["vote"] != decision})
    if minority and not node_output["dissent"]:
        blockers.append("MINORITY_VOTE_REQUIRES_DISSENT_REGISTER")
    if decision in STOPPED_DECISIONS and not node_output["evidence_acquisition"] and not critical:
        blockers.append("STOP_DECISION_REQUIRES_EVIDENCE_PATH")

    invariant_set = node_input["expansion_packet"]["invariant_set"]
    invariant_by_id = {i["id"]: i for i in invariant_set["invariants"]}
    known_ids = set(invariant_by_id)
    basis_ids = [b["invariant_id"] for b in node_output["invariant_basis"]]
    if len(basis_ids) != len(set(basis_ids)):
        blockers.append("DUPLICATE_DECISION_INVARIANT_BASIS")
    unknown_basis = sorted(set(basis_ids) - known_ids)
    if unknown_basis:
        blockers.append("DECISION_REFERENCES_UNKNOWN_INVARIANT")

    decision_evidence = node_output["decision_evidence_register"]
    decision_evidence_ids = [e["id"] for e in decision_evidence]
    if len(decision_evidence_ids) != len(set(decision_evidence_ids)):
        blockers.append("DUPLICATE_DECISION_EVIDENCE_ID")
    evidence_ids = {e["id"] for e in node_input["expansion_packet"]["evidence_register"]}
    evidence_ids.update(decision_evidence_ids)

    unresolved_decision_evidence: list[str] = []
    for basis in node_output["invariant_basis"]:
        for ref in basis.get("evidence_refs", []):
            if ref not in evidence_ids:
                unresolved_decision_evidence.append(f"invariant_basis:{basis['invariant_id']}->{ref}")

    for row in node_output["decision_basis"]:
        unknown = sorted(set(row["invariant_refs"]) - known_ids)
        if unknown:
            blockers.append("DECISION_BASIS_REFERENCES_UNKNOWN_INVARIANT")
        for ref in row.get("evidence_refs", []):
            if ref not in evidence_ids:
                unresolved_decision_evidence.append(f"decision_basis:{row['criterion']}->{ref}")
    if unresolved_decision_evidence:
        blockers.append("DECISION_EVIDENCE_REFERENCE_MISMATCH")

    if decision in AUTHORIZING_DECISIONS:
        locked_ids = {
            i["id"] for i in invariant_set["invariants"] if i["state"] == "LOCKED"
        }
        uncovered = sorted(locked_ids - set(basis_ids))
        if uncovered:
            blockers.append("AUTHORIZING_DECISION_LACKS_LOCKED_INVARIANT_COVERAGE")

    return blockers


def bind_decision_packet(request: dict[str, Any]) -> dict[str, Any]:
    """Compile one validated decision-node output into the immutable runtime packet.

    The decision node remains the only adjudicator. This binder only proves that
    its output belongs to the exact validated input and satisfies the published
    decision law before the runtime lets that authorization travel downstream.
    """

    validate(request, "decision_binding_request.schema.json")
    node_input = request["decision_node_input"]
    node_output = request["decision_node_output"]
    blockers = decision_output_blockers(node_input, node_output)
    if blockers:
        raise IdeaOSError("decision binding blocked: " + ", ".join(blockers))

    expansion_packet = node_input["expansion_packet"]
    invariant_ids = sorted({b["invariant_id"] for b in node_output["invariant_basis"]})
    evidence_refs = sorted(
        {
            ref
            for row in node_output["decision_basis"]
            for ref in row.get("evidence_refs", [])
        }
        | {ref for row in node_output["invariant_basis"] for ref in row.get("evidence_refs", [])}
    )
    conditions = [
        {
            "id": c["id"],
            "statement": c["gate"],
            "owner": c["owner"],
            "trigger": c["trigger"],
            "failure_consequence": c["failure_consequence"],
        }
        for c in node_output["conditions"]
    ]

    packet = {
        "schema": "ideaos.idea-decision-packet/v2",
        "idea_id": node_output["idea_id"],
        "decision": node_output["decision"],
        "decision_node_input_digest": semantic_digest(node_input),
        "decision_node_output_digest": semantic_digest(node_output),
        "invariant_set_digest": semantic_digest(expansion_packet["invariant_set"]),
        "invariant_basis": invariant_ids,
        "decision_basis": node_output["decision_basis"],
        "conditions": conditions,
        "accepted_unknowns": list(node_output["accepted_unknowns"]),
        "stale_if": list(node_output["stale_if"]),
        "evidence_refs": evidence_refs,
        "produced_at": node_output["produced_at"],
    }
    validate(packet, "idea_decision_packet.schema.json")
    return packet


__all__ = [
    "AUTHORIZING_DECISIONS",
    "STOPPED_DECISIONS",
    "bind_decision_packet",
    "decision_output_blockers",
]
