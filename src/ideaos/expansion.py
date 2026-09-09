from __future__ import annotations

from typing import Any

from .contracts import validate
from .digests import semantic_digest
from .invariants import HARVEST_POLICY_DIGEST, evaluate_invariant_integrity

FORBIDDEN_DECISIONS = {"GO", "CONDITIONAL_GO", "HOLD", "NO_GO"}

# Versioned so a receipt issued under older gate semantics cannot be replayed.
GATE_POLICY_VERSION = "ideaos.expansion-gate-policy/v3"
GATE_RULES = (
    "NO_MATERIAL_DISCOVERY",
    "DUPLICATE_DISCOVERY_ID",
    "DUPLICATE_DISPOSITION",
    "DISPOSITION_COVERAGE_MISMATCH",
    "UPSTREAM_DECISION_AUTHORITY_VIOLATION",
    "READY_HANDOFF_HAS_BLOCKERS",
    "UPSTREAM_HANDOFF_BLOCKED",
    "SOURCE_COUNT_MATCH",
    "INVARIANT_SOURCE_BINDING",
    "INVARIANT_ASSESSMENT_COVERAGE",
    "LOCKED_INVARIANT_PRESERVATION",
    "LOCKED_SUPERSESSION_AUTHORITY",
    "HARVEST_REQUIREMENT",
    "EVIDENCE_REFERENCE_CLOSURE",
)
GATE_POLICY_DIGEST = semantic_digest(
    {
        "version": GATE_POLICY_VERSION,
        "rules": list(GATE_RULES),
        "harvest_policy_digest": HARVEST_POLICY_DIGEST,
    }
)


def _row(check_id: str, ok: bool, detail: str) -> dict[str, str]:
    return {"id": check_id, "status": "PASS" if ok else "FAIL", "detail": detail}


def gate_expansion(packet: dict[str, Any]) -> dict[str, Any]:
    """Deterministically prove expansion completeness, continuity, and authority."""

    validate(packet, "expansion_packet.schema.json")
    blockers: list[str] = []
    checks: list[dict[str, Any]] = []

    discoveries = packet["wide_discoveries"] + packet["deep_discoveries"]
    ids = [d["id"] for d in discoveries]
    disp = [d["candidate_id"] for d in packet["candidate_dispositions"]]

    has_discovery = bool(discoveries)
    checks.append(_row("MATERIAL_DISCOVERY_PRESENT", has_discovery, "expansion contains material discovery"))
    if not has_discovery:
        blockers.append("NO_MATERIAL_DISCOVERY")

    unique_discoveries = len(ids) == len(set(ids))
    checks.append(_row("DISCOVERY_ID_UNIQUENESS", unique_discoveries, "discovery IDs are unique"))
    if not unique_discoveries:
        blockers.append("DUPLICATE_DISCOVERY_ID")

    unique_dispositions = len(disp) == len(set(disp))
    checks.append(_row("DISPOSITION_ID_UNIQUENESS", unique_dispositions, "candidate dispositions are unique"))
    if not unique_dispositions:
        blockers.append("DUPLICATE_DISPOSITION")

    coverage = set(ids) == set(disp)
    checks.append(_row("DISPOSITION_COVERAGE", coverage, "every discovery has exactly one disposition target"))
    if not coverage:
        blockers.append("DISPOSITION_COVERAGE_MISMATCH")

    handoff = packet["decision_node_handoff"]
    no_upstream_decision = str(handoff.get("decision", "")).upper() not in FORBIDDEN_DECISIONS
    checks.append(
        _row(
            "DECISION_AUTHORITY_PRESERVED",
            no_upstream_decision,
            "expansion does not exercise GO/HOLD/NO_GO authority",
        )
    )
    if not no_upstream_decision:
        blockers.append("UPSTREAM_DECISION_AUTHORITY_VIOLATION")

    ready_handoff_clean = not (handoff["status"] == "READY" and handoff.get("blockers"))
    checks.append(
        _row(
            "READY_HANDOFF_CLEAN",
            ready_handoff_clean,
            "a READY handoff contains no blockers",
        )
    )
    if not ready_handoff_clean:
        blockers.append("READY_HANDOFF_HAS_BLOCKERS")

    if handoff["status"] == "BLOCKED":
        upstream = list(handoff.get("blockers") or [])
        blockers.extend(f"UPSTREAM_BLOCKER:{x}" for x in upstream)
        if not upstream:
            blockers.append("UPSTREAM_HANDOFF_BLOCKED")
        checks.append(_row("UPSTREAM_HANDOFF_READY", False, "upstream handoff declares BLOCKED"))
    else:
        checks.append(_row("UPSTREAM_HANDOFF_READY", True, "upstream handoff declares READY"))

    invariant_checks, invariant_blockers = evaluate_invariant_integrity(packet)
    checks.extend(invariant_checks)
    blockers.extend(invariant_blockers)

    # Stable de-duplication keeps the receipt deterministic when multiple checks
    # detect the same root blocker.
    blockers = list(dict.fromkeys(blockers))
    result = {
        "schema": "ideaos.expansion-gate-receipt/v2",
        "idea_id": packet["idea_id"],
        "status": "READY" if not blockers else "BLOCKED",
        "blockers": blockers,
        "checks": checks,
        "input_digest": semantic_digest(packet),
        "invariant_set_digest": semantic_digest(packet["invariant_set"]),
        "harvest_policy_digest": HARVEST_POLICY_DIGEST,
        "gate_policy_digest": GATE_POLICY_DIGEST,
        "decision_node_handoff_allowed": not blockers,
    }
    validate(result, "expansion_gate_receipt.schema.json")
    return result
