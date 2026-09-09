"""Invariant and harvest policy for the proof-carrying IdeaOS lifecycle.

This module does not discover semantic invariants. Humans, source authority, the
idea expander, and the configured intelligence harvester do that. The runtime's
job is narrower and deterministic: prove that the declared invariant set is
well-bound, fully assessed, evidence-resolvable, and not silently superseded.
"""

from __future__ import annotations

from typing import Any

from .digests import semantic_digest

HARVEST_POLICY_VERSION = "ideaos.invariant-harvest-policy/v1"
HARVEST_POLICY_RULES = (
    "MULTI_SOURCE",
    "HISTORICAL_EVOLUTION",
    "SUPERSESSION_PRESENT",
    "NAMING_TRANSITION_PRESENT",
    "OWNERSHIP_TRANSITION_PRESENT",
    "CONVERSATION_EVOLUTION_PRESENT",
)
HARVEST_POLICY_DIGEST = semantic_digest(
    {"version": HARVEST_POLICY_VERSION, "rules": list(HARVEST_POLICY_RULES)}
)

LOCKING_AUTHORITIES = frozenset({"USER_LOCKED", "SOURCE_GOVERNING"})


def source_profile_digest(packet: dict[str, Any]) -> str:
    """Bind the invariant set to the source inventory and its evolution profile."""

    return semantic_digest(
        {"source_refs": packet["source_refs"], "source_profile": packet["source_profile"]}
    )


def harvest_requirement(packet: dict[str, Any]) -> tuple[bool, list[str]]:
    """Deterministically decide whether a deep invariant harvest is mandatory.

    The thresholds are intentionally small and policy-versioned. The expensive
    semantic work stays outside this function; this function only decides whether
    skipping that work is allowed for a source corpus with known complexity.
    """

    p = packet["source_profile"]
    reasons: list[str] = []
    if p["source_count"] >= 3:
        reasons.append("MULTI_SOURCE")
    if p["historical_version_count"] > 0:
        reasons.append("HISTORICAL_EVOLUTION")
    if p["supersession_present"]:
        reasons.append("SUPERSESSION_PRESENT")
    if p["naming_transition_present"]:
        reasons.append("NAMING_TRANSITION_PRESENT")
    if p["ownership_transition_present"]:
        reasons.append("OWNERSHIP_TRANSITION_PRESENT")
    if p["conversation_evolution_present"]:
        reasons.append("CONVERSATION_EVOLUTION_PRESENT")
    return bool(reasons), reasons


def _check(check_id: str, ok: bool, detail: str) -> dict[str, Any]:
    return {"id": check_id, "status": "PASS" if ok else "FAIL", "detail": detail}


def evaluate_invariant_integrity(packet: dict[str, Any]) -> tuple[list[dict[str, Any]], list[str]]:
    """Return deterministic integrity checks plus blocking reason codes."""

    checks: list[dict[str, Any]] = []
    blockers: list[str] = []

    def record(check_id: str, ok: bool, detail: str, blocker: str | None = None) -> None:
        checks.append(_check(check_id, ok, detail))
        if not ok and blocker is not None:
            blockers.append(blocker)

    invariant_set = packet["invariant_set"]
    invariants = invariant_set["invariants"]
    invariant_ids = [i["id"] for i in invariants]
    invariant_by_id = {i["id"]: i for i in invariants}

    record(
        "INVARIANT_ID_UNIQUENESS",
        len(invariant_ids) == len(set(invariant_ids)),
        "invariant logical IDs are unique",
        "DUPLICATE_INVARIANT_ID",
    )

    profile_count_matches = packet["source_profile"]["source_count"] == len(packet["source_refs"])
    record(
        "SOURCE_COUNT_MATCH",
        profile_count_matches,
        "source_profile.source_count equals the exact source_refs cardinality",
        "SOURCE_PROFILE_COUNT_MISMATCH",
    )

    expected_source_digest = source_profile_digest(packet)
    record(
        "INVARIANT_SOURCE_BINDING",
        invariant_set["source_digest"] == expected_source_digest,
        "IdeaInvariantSet.source_digest binds the exact source_refs and source_profile",
        "INVARIANT_SOURCE_DIGEST_MISMATCH",
    )

    locked = [i for i in invariants if i["state"] == "LOCKED"]
    record(
        "LOCKED_INVARIANT_PRESENT",
        bool(locked),
        "at least one invariant is explicitly LOCKED",
        "NO_LOCKED_INVARIANT",
    )

    bad_lock_authority = [
        i["id"] for i in locked if i["authority_class"] not in LOCKING_AUTHORITIES
    ]
    record(
        "LOCKED_INVARIANT_AUTHORITY",
        not bad_lock_authority,
        f"LOCKED invariants require user/source governing authority; invalid={bad_lock_authority}",
        "LOCKED_INVARIANT_AUTHORITY_INVALID",
    )

    invalid_supersession: list[str] = []
    for item in invariants:
        if item["state"] != "SUPERSEDED":
            continue
        successor = item.get("superseded_by")
        if not successor or successor not in invariant_by_id or successor == item["id"]:
            invalid_supersession.append(item["id"])
    record(
        "SUPERSESSION_TARGETS_RESOLVE",
        not invalid_supersession,
        f"superseded invariants resolve to another invariant; invalid={invalid_supersession}",
        "INVALID_INVARIANT_SUPERSESSION",
    )

    assessments = packet["invariant_assessment"]
    assessment_ids = [a["invariant_id"] for a in assessments]
    exact_coverage = len(assessment_ids) == len(set(assessment_ids)) and set(assessment_ids) == set(
        invariant_ids
    )
    record(
        "INVARIANT_ASSESSMENT_COVERAGE",
        exact_coverage,
        "every invariant has exactly one return-to-center assessment",
        "INVARIANT_COVERAGE_MISMATCH",
    )

    locked_conflicts = [
        a["invariant_id"]
        for a in assessments
        if a.get("status") == "CONFLICTED"
        and invariant_by_id.get(a["invariant_id"], {}).get("state") == "LOCKED"
    ]
    record(
        "LOCKED_INVARIANTS_PRESERVED",
        not locked_conflicts,
        f"no LOCKED invariant is left conflicted; conflicts={locked_conflicts}",
        "LOCKED_INVARIANT_CONTRADICTION",
    )

    unauthorized_supersession = [
        a["invariant_id"]
        for a in assessments
        if a.get("status") == "SUPERSEDED"
        and invariant_by_id.get(a["invariant_id"], {}).get("state") == "LOCKED"
        and not a.get("supersession_authority_ref")
    ]
    record(
        "LOCKED_SUPERSESSION_AUTHORIZED",
        not unauthorized_supersession,
        "a LOCKED invariant can be superseded only with an explicit authority reference; "
        f"invalid={unauthorized_supersession}",
        "UNAUTHORIZED_INVARIANT_SUPERSESSION",
    )

    evidence = packet["evidence_register"]
    evidence_ids = [e["id"] for e in evidence]
    record(
        "EVIDENCE_ID_UNIQUENESS",
        len(evidence_ids) == len(set(evidence_ids)),
        "evidence logical IDs are unique",
        "DUPLICATE_EVIDENCE_ID",
    )
    evidence_id_set = set(evidence_ids)

    unresolved_evidence: list[str] = []
    for item in invariants:
        for ref in item.get("evidence_refs", []):
            if ref not in evidence_id_set:
                unresolved_evidence.append(f"invariant:{item['id']}->{ref}")
    for discovery in packet["wide_discoveries"] + packet["deep_discoveries"]:
        for ref in discovery.get("evidence_refs", []):
            if ref not in evidence_id_set:
                unresolved_evidence.append(f"discovery:{discovery['id']}->{ref}")
        for effect in discovery.get("invariant_effects", []):
            if effect["invariant_id"] not in invariant_by_id:
                unresolved_evidence.append(
                    f"discovery:{discovery['id']}->unknown-invariant:{effect['invariant_id']}"
                )
    for assessment in assessments:
        for ref in assessment.get("evidence_refs", []):
            if ref not in evidence_id_set:
                unresolved_evidence.append(f"assessment:{assessment['invariant_id']}->{ref}")
    record(
        "CROSS_ARTIFACT_REFERENCES_RESOLVE",
        not unresolved_evidence,
        f"all invariant/evidence cross references resolve; unresolved={unresolved_evidence}",
        "CROSS_ARTIFACT_REFERENCE_MISMATCH",
    )

    required, harvest_reasons = harvest_requirement(packet)
    harvest = packet["invariant_harvest"]
    harvest_ok = (not required and harvest["status"] in {"NOT_REQUIRED", "PASS"}) or (
        required and harvest["status"] == "PASS"
    )
    record(
        "INVARIANT_HARVEST_REQUIREMENT",
        harvest_ok,
        f"harvest_required={required} reasons={harvest_reasons} status={harvest['status']}",
        "HARVEST_REQUIRED_NOT_RUN",
    )

    if harvest["status"] == "PASS":
        receipt_complete = bool(harvest.get("receipt_ref")) and bool(harvest.get("receipt_digest"))
        record(
            "HARVEST_RECEIPT_BOUND",
            receipt_complete,
            "a PASS harvest carries both a human-resolvable reference and immutable digest",
            "HARVEST_RECEIPT_INCOMPLETE",
        )
        harvested_ids = set(harvest.get("harvested_invariant_ids", []))
        subset = harvested_ids.issubset(set(invariant_ids))
        record(
            "HARVESTED_INVARIANTS_RESOLVE",
            subset,
            "harvested invariant IDs retained in the packet resolve to IdeaInvariantSet IDs",
            "HARVESTED_INVARIANT_UNKNOWN",
        )

    return checks, blockers


__all__ = [
    "HARVEST_POLICY_DIGEST",
    "HARVEST_POLICY_RULES",
    "HARVEST_POLICY_VERSION",
    "evaluate_invariant_integrity",
    "harvest_requirement",
    "source_profile_digest",
]
