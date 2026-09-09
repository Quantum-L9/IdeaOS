from __future__ import annotations

from typing import Any

from .contracts import validate
from .digests import semantic_digest
from .errors import IdeaOSError
from .expansion import gate_expansion


def build_decision_node_input(
    expansion_packet: dict[str, Any],
    expansion_gate_receipt: dict[str, Any],
    decision_context: dict[str, Any],
) -> dict[str, Any]:
    """Bind the exact validated dossier, invariant set, and gate policy to DECIDE."""

    validate(expansion_packet, "expansion_packet.schema.json")
    validate(expansion_gate_receipt, "expansion_gate_receipt.schema.json")
    validate(decision_context, "decision_context.schema.json")

    if expansion_gate_receipt["status"] != "READY":
        raise IdeaOSError("decision handoff requires a READY ExpansionGateReceipt")
    if not expansion_gate_receipt["decision_node_handoff_allowed"]:
        raise IdeaOSError("decision handoff is not allowed by ExpansionGateReceipt")
    if expansion_gate_receipt["blockers"]:
        raise IdeaOSError("READY ExpansionGateReceipt must not contain blockers")
    if expansion_gate_receipt["idea_id"] != expansion_packet["idea_id"]:
        raise IdeaOSError("expansion packet and gate receipt idea_id mismatch")

    actual_digest = semantic_digest(expansion_packet)
    if expansion_gate_receipt["input_digest"] != actual_digest:
        raise IdeaOSError(
            "expansion packet digest does not match ExpansionGateReceipt; "
            "the dossier was changed after validation"
        )
    invariant_set_digest = semantic_digest(expansion_packet["invariant_set"])
    if expansion_gate_receipt["invariant_set_digest"] != invariant_set_digest:
        raise IdeaOSError("ExpansionGateReceipt does not bind the current IdeaInvariantSet")

    handoff = expansion_packet["decision_node_handoff"]
    if handoff["status"] != "READY" or handoff.get("blockers"):
        raise IdeaOSError("expansion packet does not declare a clean decision-node handoff")

    # Recompute the whole receipt. A structurally valid READY receipt is not authority.
    recomputed = gate_expansion(expansion_packet)
    if expansion_gate_receipt != recomputed:
        if recomputed["status"] != "READY":
            raise IdeaOSError(
                "expansion gate does not authorize this packet; recomputed blockers: "
                + ", ".join(recomputed["blockers"])
            )
        raise IdeaOSError(
            "supplied ExpansionGateReceipt differs from the receipt the current gate policy issues"
        )

    output = {
        "schema": "ideaos.decision-node-input/v4",
        "expansion_packet": expansion_packet,
        "expansion_gate_receipt": expansion_gate_receipt,
        "decision_context": decision_context,
        "authority_bindings": {
            "expansion_packet_digest": actual_digest,
            "expansion_gate_receipt_digest": semantic_digest(expansion_gate_receipt),
            "invariant_set_digest": invariant_set_digest,
            "gate_policy_digest": expansion_gate_receipt["gate_policy_digest"],
            "harvest_policy_digest": expansion_gate_receipt["harvest_policy_digest"],
        },
    }
    validate(output, "decision_node_input.schema.json")
    return output
