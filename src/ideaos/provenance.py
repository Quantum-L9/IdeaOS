"""Content-addressed transformation lineage and dependency-directed revalidation."""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Any

from .contracts import validate
from .digests import semantic_digest
from .errors import IdeaOSError


def build_transformation_run(
    *,
    operation: str,
    input_digest: str,
    output_digest: str,
    request_digest: str,
    policy_digest: str | None,
    context_refs: list[str],
    authority_rules: list[str],
    result: str,
) -> dict[str, Any]:
    """Create a stable transformation identity from semantic dependencies.

    Observational wall-clock timestamps are intentionally absent. The runtime may
    expose them elsewhere, but they cannot participate in semantic identity.
    """

    payload: dict[str, Any] = {
        "schema": "ideaos.transformation-run/v1",
        "operation": operation,
        "inputs": [{"logical_id": "runtime-input", "revision_digest": input_digest}],
        "outputs": [{"logical_id": "runtime-output", "revision_digest": output_digest}],
        "request_digest": request_digest,
        "policy_digest": policy_digest,
        "context_refs": list(context_refs),
        "authority_rules": list(authority_rules),
        "result": result,
    }
    identity_payload = dict(payload)
    payload["transformation_run_id"] = semantic_digest(identity_payload)
    validate(payload, "transformation_run.schema.json")
    return payload


def _validate_dag(nodes: set[str], edges: list[tuple[str, str]]) -> None:
    incoming = {n: 0 for n in nodes}
    outgoing: dict[str, list[str]] = defaultdict(list)
    for source, target in edges:
        if source not in nodes or target not in nodes:
            raise IdeaOSError(f"revalidation edge references unknown artifact: {source}->{target}")
        outgoing[source].append(target)
        incoming[target] += 1

    ready = deque(sorted(n for n, count in incoming.items() if count == 0))
    visited = 0
    while ready:
        node = ready.popleft()
        visited += 1
        for target in sorted(outgoing[node]):
            incoming[target] -= 1
            if incoming[target] == 0:
                ready.append(target)
    if visited != len(nodes):
        raise IdeaOSError("revalidation dependency graph must be acyclic")


def plan_revalidation(request: dict[str, Any]) -> dict[str, Any]:
    """Invalidate changed artifacts and their descendants, preserving siblings."""

    validate(request, "revalidation_request.schema.json")
    artifacts = request["artifacts"]
    nodes = {a["artifact_id"] for a in artifacts}
    edges = [(e["depends_on"], e["artifact_id"]) for e in request["dependencies"]]
    _validate_dag(nodes, edges)

    outgoing: dict[str, set[str]] = defaultdict(set)
    for source, target in edges:
        outgoing[source].add(target)

    changed = set(request["changed_artifact_ids"])
    unknown_changed = sorted(changed - nodes)
    if unknown_changed:
        raise IdeaOSError(f"changed artifacts are not present in graph: {unknown_changed}")

    stale = set(changed)
    queue = deque(sorted(changed))
    while queue:
        current = queue.popleft()
        for child in sorted(outgoing[current]):
            if child not in stale:
                stale.add(child)
                queue.append(child)

    retained = sorted(nodes - stale)
    stale_sorted = sorted(stale)
    result = {
        "schema": "ideaos.revalidation-plan/v1",
        "graph_digest": semantic_digest(
            {"artifacts": artifacts, "dependencies": request["dependencies"]}
        ),
        "changed_artifact_ids": sorted(changed),
        "stale_artifact_ids": stale_sorted,
        "retained_artifact_ids": retained,
        "revalidation_required": bool(stale_sorted),
        "rule": "changed dependencies invalidate affected descendants; unrelated proof remains current",
        "input_digest": semantic_digest(request),
    }
    validate(result, "revalidation_plan.schema.json")
    return result


__all__ = ["build_transformation_run", "plan_revalidation"]
