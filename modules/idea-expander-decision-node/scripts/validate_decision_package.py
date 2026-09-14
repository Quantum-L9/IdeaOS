#!/usr/bin/env python3
"""Validate a decision package against schema, board law, and realization-depth law."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SCHEMA = Path(__file__).resolve().parents[1] / "schemas" / "decision-output.schema.json"
SCHEMA_ID = "ideaos.decision-node-output/v4"
STOPPED = {"HOLD", "NO_GO"}
AUTHORIZING = {"GO", "CONDITIONAL_GO"}
NO_REALIZATION = "NO_REALIZATION"


def fail(message: str) -> None:
    print("FAIL:", message)
    raise SystemExit(1)


def schema_errors(doc: object) -> list[str]:
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError:
        fail(
            "jsonschema is required to validate the decision contract. "
            "Install it (pip install jsonschema) — this gate does not run without it."
        )
    validator = Draft202012Validator(
        json.loads(SCHEMA.read_text(encoding="utf-8")), format_checker=FormatChecker()
    )
    return [
        f"{'.'.join(str(x) for x in e.absolute_path) or '<root>'}: {e.message}"
        for e in sorted(validator.iter_errors(doc), key=lambda e: list(e.absolute_path))
    ]


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: validate_decision_package.py <decision-package.json>")
    doc = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))

    errors = schema_errors(doc)
    if errors:
        print("FAIL: decision package does not satisfy", SCHEMA.name)
        for e in errors:
            print("-", e)
        raise SystemExit(1)

    if doc["schema"] != SCHEMA_ID:
        fail(f"decision package schema must be {SCHEMA_ID}")

    decision = doc["decision"]
    conditions = doc["conditions"]
    realization = doc["realization"]
    realization_mode = realization["mode"]
    findings = doc["red_team"]["findings"]
    critical = [f for f in findings if f["severity"] == "critical"]

    # red-team-protocol.md: unresolved critical findings force HOLD or NO_GO.
    unresolved = [f["id"] for f in critical if f["disposition"] == "unresolved"]
    if unresolved and decision not in STOPPED:
        fail(
            f"decision {decision} is not permitted with unresolved critical findings "
            f"{unresolved}; unresolved critical findings force HOLD or NO_GO"
        )

    # polycognitive-board.md: any confirmed fatal blocker prevents unconditional GO.
    conditioned = [f["id"] for f in critical if f["disposition"] == "converted_to_condition"]
    if conditioned and decision == "GO":
        fail(
            f"unconditional GO is not permitted while critical findings {conditioned} are "
            "carried as conditions; the decision is CONDITIONAL_GO"
        )
    if conditioned and decision == "CONDITIONAL_GO" and not conditions:
        fail(
            f"critical findings {conditioned} were converted to conditions, but the package "
            "carries no conditions"
        )

    if decision == "CONDITIONAL_GO" and not conditions:
        fail("CONDITIONAL_GO requires at least one executable gate in conditions")
    if decision == "GO" and conditions:
        fail("GO is unconditional; a decision carrying conditions is CONDITIONAL_GO")

    # realization-depth-doctrine.md: decision authorization and realization depth are separate.
    if decision in AUTHORIZING and realization_mode == NO_REALIZATION:
        fail(f"{decision} requires an explicit realizable mode, not NO_REALIZATION")
    if decision in STOPPED and realization_mode != NO_REALIZATION:
        fail(f"{decision} requires realization.mode == NO_REALIZATION")
    if realization_mode == "BUILD_TO_PROVE" and not realization.get("reassessment_trigger"):
        fail("BUILD_TO_PROVE requires an explicit reassessment_trigger")

    # Preserve disagreement on either decision axis.
    decision_minority = sorted({v["member"] for v in doc["board_votes"] if v["vote"] != decision})
    realization_minority = sorted(
        {v["member"] for v in doc["board_votes"] if v["realization_vote"] != realization_mode}
    )
    if (decision_minority or realization_minority) and not doc["dissent"]:
        fail(
            "dissent register is empty despite minority board positions: "
            f"decision={decision_minority}, realization={realization_minority}"
        )

    # A stop must say what would change it.
    if decision in STOPPED and not doc["evidence_acquisition"] and not critical:
        fail(f"{decision} requires an evidence acquisition plan or a critical finding")

    print("PASS")


if __name__ == "__main__":
    main()
