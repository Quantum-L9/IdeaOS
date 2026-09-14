"""Benchmark-gated learning. This gate recommends promotion; it never mutates policy."""

from __future__ import annotations

from typing import Any

from .contracts import validate
from .digests import semantic_digest

MIN_RECURRENCE = 2
MIN_CONFIDENCE = 0.75
MIN_SCORE_DELTA = 0.01


def gate_learning(request: dict[str, Any]) -> dict[str, Any]:
    validate(request, "learning_gate_request.schema.json")
    baseline = request["baseline"]
    candidate = request["candidate"]
    reasons: list[str] = []
    if (
        baseline["suite_id"] != candidate["suite_id"]
        or baseline["suite_digest"] != candidate["suite_digest"]
    ):
        reasons.append("baseline and candidate must execute the identical benchmark suite")
    if request["recurrence_count"] < MIN_RECURRENCE:
        reasons.append(f"recurrence_count must be >= {MIN_RECURRENCE}")
    if request["confidence"] < MIN_CONFIDENCE:
        reasons.append(f"confidence must be >= {MIN_CONFIDENCE}")
    delta = candidate["score"] - baseline["score"]
    if delta < MIN_SCORE_DELTA:
        reasons.append(f"benchmark score delta must be >= {MIN_SCORE_DELTA}")
    if candidate["critical_failures"] > baseline["critical_failures"]:
        reasons.append("candidate introduces critical benchmark regressions")
    receipt = {
        "schema": "ideaos.learning-gate-receipt/v1",
        "patch_id": request["patch_id"],
        "decision": "BLOCK" if reasons else "PROMOTE",
        "score_delta": delta,
        "reasons": reasons,
        "input_digest": semantic_digest(request),
    }
    validate(receipt, "learning_gate_receipt.schema.json")
    return receipt


__all__ = ["gate_learning"]
