"""Outcome learning and bounded self-improvement loop admission."""

from __future__ import annotations

from typing import Any

from .contracts import validate
from .digests import semantic_digest
from .errors import IdeaOSError

FEEDBACK_LOOP_POLICY_VERSION = "ideaos.feedback-loop-policy/v1"
FEEDBACK_LOOP_POLICY_RULES = (
    "GENERATION_BOUND",
    "QUORUM_GATE",
    "COOLING_PERIOD",
    "IDEMPOTENCY_KEY",
    "ROLLBACK_PATH",
    "TOPOLOGY_GUARDS",
    "AUTHORITY_CEILING",
)
FEEDBACK_LOOP_POLICY_DIGEST = semantic_digest(
    {"version": FEEDBACK_LOOP_POLICY_VERSION, "rules": list(FEEDBACK_LOOP_POLICY_RULES)}
)

_REQUIRED_LOOP_CONTROLS = (
    "generation_counter",
    "quorum_gate",
    "cooling_period",
    "idempotency_key",
    "rollback_path",
)
_REQUIRED_GUARDS = (
    "oscillation_guard",
    "amplification_guard",
    "cache_desync_guard",
    "partial_lock_guard",
    "ring_latency_guard",
)


def build_outcome_signal(request: dict[str, Any]) -> dict[str, Any]:
    """Turn observed execution outcomes into advisory, provenance-bound signals.

    This does not update a world model and cannot change policy or authorization.
    It emits a typed handoff for the existing Meta Injector / Topology / memory
    pipeline, keeping source observations and derived claims distinguishable.
    """

    validate(request, "outcome_feedback_request.schema.json")
    admission = request["execution_admission_receipt"]
    if admission["status"] != "ADMITTED" or not admission["execution_may_start"]:
        raise IdeaOSError("outcome feedback requires an ADMITTED execution admission receipt")
    if admission["idea_id"] != request["idea_id"]:
        raise IdeaOSError("outcome feedback idea_id does not match execution admission")
    if admission["execution_packet_digest"] != request["execution_packet_digest"]:
        raise IdeaOSError("outcome feedback execution packet does not match admitted execution")

    claims_improvement = request["claims_improvement"]
    delta_refs = request["runtime_delta_evidence_refs"]
    if claims_improvement and not delta_refs:
        improvement_status = "BLOCKED_MISSING_RUNTIME_DELTA"
    elif claims_improvement:
        improvement_status = "EVIDENCED_CANDIDATE"
    else:
        improvement_status = "NOT_CLAIMED"

    result = {
        "schema": "ideaos.idea-outcome-signal-packet/v1",
        "idea_id": request["idea_id"],
        "execution_packet_digest": request["execution_packet_digest"],
        "execution_admission_digest": semantic_digest(admission),
        "execution_result": request["execution_result"],
        "expected_outcomes": list(request["expected_outcomes"]),
        "observed_outcomes": list(request["observed_outcomes"]),
        "runtime_delta_evidence_refs": list(delta_refs),
        "improvement_claim_status": improvement_status,
        "epistemic_class": "DERIVED_MEASUREMENT",
        "authority_class": "ADVISORY",
        "canonical_write_authority": False,
        "recommended_consumer": "l9-meta-injector -> l9-constellation-topology",
        "input_digest": semantic_digest(request),
    }
    validate(result, "idea_outcome_signal_packet.schema.json")
    return result


def gate_feedback_loop(request: dict[str, Any]) -> dict[str, Any]:
    """Fail closed on recursive learning loops without proven convergence controls."""

    validate(request, "feedback_loop_request.schema.json")
    missing: list[str] = []
    unknown: list[str] = []

    for key in _REQUIRED_LOOP_CONTROLS:
        state = request["controls"][key]
        if state == "MISSING":
            missing.append(key)
        elif state == "UNKNOWN":
            unknown.append(key)

    for key in _REQUIRED_GUARDS:
        guard = request["anti_pattern_guards"][key]
        if not guard["applicable"]:
            continue
        if guard["status"] == "MISSING":
            missing.append(key)
        elif guard["status"] == "UNKNOWN":
            unknown.append(key)

    if missing:
        status = "BLOCKED"
    elif unknown:
        status = "UNKNOWN"
    else:
        status = "READY"

    result = {
        "schema": "ideaos.feedback-loop-readiness/v1",
        "loop_id": request["loop_id"],
        "status": status,
        "activation_allowed": status == "READY",
        "missing_controls": sorted(missing),
        "unknown_controls": sorted(unknown),
        "authority_ceiling": request["authority_ceiling"],
        "input_digest": semantic_digest(request),
    }
    validate(result, "feedback_loop_readiness.schema.json")
    return result


__all__ = ["FEEDBACK_LOOP_POLICY_DIGEST", "build_outcome_signal", "gate_feedback_loop"]
