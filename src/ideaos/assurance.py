"""Fail-closed execution assurance derived from harvested architectural invariants.

This module does not decide whether an idea is good. It answers whether an
otherwise authorizing decision has enough evidence to cross the execution
boundary. Donor semantics are evidence, never authority: the IdeaOS lifecycle
and decision node retain their existing ownership.
"""
from __future__ import annotations

from typing import Any

from .contracts import validate

_BLOCKING = frozenset({"UNKNOWN", "DISPUTED", "VIOLATED"})


def evaluate_execution_assurance(assurance: dict[str, Any] | None) -> tuple[bool, list[str]]:
    if assurance is None:
        return False, ["execution assurance is required before consequential execution"]
    validate(assurance, "execution_assurance.schema.json")
    reasons: list[str] = []
    for group in ("architectural_integrity", "epistemic_integrity"):
        for name, gate in assurance[group].items():
            if gate["state"] in _BLOCKING:
                reasons.append(f"{group}.{name} is {gate['state']}")
    for idx, action in enumerate(assurance["protected_actions"]):
        state = action["approval_state"]
        if state in _BLOCKING:
            reasons.append(
                f"protected_actions[{idx}] {action['action']} on {action['target']} scope {action['scope']} is {state}"
            )
        elif state == "SATISFIED" and not action.get("approval_ref"):
            reasons.append(
                f"protected_actions[{idx}] claims SATISFIED without approval_ref"
            )
    return not reasons, reasons


__all__ = ["evaluate_execution_assurance"]
