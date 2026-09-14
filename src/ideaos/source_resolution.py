"""Deterministic source authority and supersession resolution."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from .contracts import validate
from .digests import semantic_digest


def resolve_sources(request: dict[str, Any]) -> dict[str, Any]:
    validate(request, "source_resolution_request.schema.json")
    sources = request["sources"]
    ids = [s["source_id"] for s in sources]
    reasons: list[str] = []
    if len(ids) != len(set(ids)):
        reasons.append("source_id values must be unique")
    by_id = {s["source_id"]: s for s in sources}
    graph = {sid: list(by_id[sid].get("supersedes") or []) for sid in by_id}
    for sid, targets in graph.items():
        for target in targets:
            if target not in by_id:
                reasons.append(f"{sid} supersedes unknown source {target}")

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            reasons.append(f"supersession cycle includes {node}")
            return
        if node in visited:
            return
        visiting.add(node)
        for nxt in graph.get(node, []):
            if nxt in by_id:
                visit(nxt)
        visiting.remove(node)
        visited.add(node)

    for sid in by_id:
        visit(sid)

    superseded = {target for targets in graph.values() for target in targets if target in by_id}
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    digests: dict[str, list[str]] = defaultdict(list)
    for source in sources:
        groups[source["authority_key"]].append(source)
        digests[source["digest"]].append(source["source_id"])

    active: set[str] = set()
    for key, members in groups.items():
        candidates = [m for m in members if m["source_id"] not in superseded]
        if not candidates:
            continue
        top_rank = max(m["authority_rank"] for m in candidates)
        top = [m for m in candidates if m["authority_rank"] == top_rank]
        top_digests = {m["digest"] for m in top}
        if len(top_digests) > 1:
            reasons.append(
                f"authority_key {key} has conflicting unsuperseded sources at rank {top_rank}"
            )
        else:
            active.update(m["source_id"] for m in top)

    for source in sources:
        if (
            source.get("required")
            and source["source_id"] not in active
            and source["source_id"] not in superseded
        ):
            reasons.append(f"required source {source['source_id']} is not active")

    receipt = {
        "schema": "ideaos.source-resolution-receipt/v1",
        "idea_id": request["idea_id"],
        "status": "BLOCKED" if reasons else "RESOLVED",
        "active_source_ids": sorted(active) if not reasons else [],
        "reference_source_ids": sorted(set(ids) - active),
        "duplicate_groups": sorted([sorted(v) for v in digests.values() if len(v) > 1]),
        "reasons": reasons,
        "input_digest": semantic_digest(request),
    }
    validate(receipt, "source_resolution_receipt.schema.json")
    return receipt


__all__ = ["resolve_sources"]
