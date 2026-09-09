"""Fresh execution admission, deliberately separate from idea authorization."""

from __future__ import annotations

from typing import Any

from .contracts import validate
from .digests import semantic_digest


def admit_execution(request: dict[str, Any]) -> dict[str, Any]:
    """Evaluate current executor/target readiness without changing idea authority.

    GO answers whether the idea is authorized. This operation answers a different
    question: whether the current executor, target revision, proof freshness, and
    authority observations permit execution to start *now*.
    """

    validate(request, "execution_admission_request.schema.json")
    packet = request["execution_packet"]
    failed: list[str] = []
    unknown: list[str] = []

    if packet["status"] != "execution_authorized":
        failed.append("EXECUTION_PACKET_NOT_AUTHORIZED")

    stale = list(request["stale_artifact_ids"])
    if stale:
        failed.append("STALE_PROOF_OR_AUTHORIZATION")

    for group_name in ("freshness_checks", "capability_checks", "authority_checks"):
        for check in request[group_name]:
            if check["status"] == "FAIL":
                failed.append(f"{group_name}:{check['id']}")
            elif check["status"] == "UNKNOWN":
                unknown.append(f"{group_name}:{check['id']}")

    if failed:
        status = "BLOCKED"
        may_start = False
    elif unknown:
        status = "UNKNOWN"
        may_start = False
    else:
        status = "ADMITTED"
        may_start = True

    result = {
        "schema": "ideaos.execution-admission-receipt/v1",
        "idea_id": packet["idea_id"],
        "status": status,
        "execution_may_start": may_start,
        "execution_packet_digest": semantic_digest(packet),
        "target_state_digest": semantic_digest(request["target_state_refs"]),
        "failed_checks": failed,
        "unknown_checks": unknown,
        "stale_artifact_ids": stale,
        "input_digest": semantic_digest(request),
    }
    validate(result, "execution_admission_receipt.schema.json")
    return result


__all__ = ["admit_execution"]
