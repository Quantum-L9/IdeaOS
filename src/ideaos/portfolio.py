"""Read-only portfolio context boundary to the authoritative Idea Graph owner.

IdeaOS owns canonical idea lifecycle truth. Cognitive.Engine.Graphs (CEG) owns
cross-idea graph intelligence. This module validates and binds CEG evidence
without importing transport, graph persistence, or scoring machinery.
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from .contracts import validate
from .digests import semantic_digest
from .errors import IdeaOSError

CEG_SEMANTIC_OWNER = "Quantum-L9/Cognitive.Engine.Graphs"
_PROVIDER_RESULT_KEYS = frozenset({"idea_id", "graph_snapshot", "intersections", "ranking_context"})


@runtime_checkable
class IdeaGraphProvider(Protocol):
    @property
    def name(self) -> str:
        """Stable provider identifier recorded in provenance."""

    @property
    def semantic_owner(self) -> str:
        """Semantic owner of cross-idea graph computation."""

    @property
    def read_only(self) -> bool:
        """Must be true for the context operation; persistence is a separate seam."""

    def query(self, request: dict[str, Any]) -> dict[str, Any]:
        """Return CEG-derived portfolio context for a validated request."""


class IdeaGraphContextService:
    """Validate and bind CEG-derived portfolio evidence to one request."""

    def __init__(self, provider: IdeaGraphProvider) -> None:
        self.provider = provider

    def run(self, request: dict[str, Any]) -> dict[str, Any]:
        validate(request, "idea_graph_context_request.schema.json")

        if request["projection"]["idea_id"] != request["idea_id"]:
            raise IdeaOSError("idea graph request idea_id does not match projection idea_id")
        if self.provider.semantic_owner != CEG_SEMANTIC_OWNER:
            raise IdeaOSError(
                "idea graph provider semantic owner must be "
                f"{CEG_SEMANTIC_OWNER}, got {self.provider.semantic_owner!r}"
            )
        if self.provider.read_only is not True:
            raise IdeaOSError("idea_graph_context provider must be read-only; graph sync is a separate operation")

        result = self.provider.query(request)
        if not isinstance(result, dict):
            raise IdeaOSError("idea graph provider must return a mapping")
        unexpected = sorted(set(result) - _PROVIDER_RESULT_KEYS)
        if unexpected:
            raise IdeaOSError(
                "idea graph provider returned fields outside the evidence contract: "
                + ", ".join(unexpected)
            )
        missing = sorted(_PROVIDER_RESULT_KEYS - set(result))
        if missing:
            raise IdeaOSError(
                "idea graph provider omitted required evidence fields: " + ", ".join(missing)
            )
        if result["idea_id"] != request["idea_id"]:
            raise IdeaOSError("idea graph provider returned context for a different idea_id")

        packet: dict[str, Any] = {
            "schema": "ideaos.idea-graph-context-packet/v1",
            "idea_id": request["idea_id"],
            "graph_snapshot": result["graph_snapshot"],
            "intersections": result["intersections"],
            "ranking_context": result["ranking_context"],
            "provider": {
                "name": self.provider.name,
                "semantic_owner": self.provider.semantic_owner,
                "read_only": True,
            },
            "input_digest": semantic_digest(request),
        }
        validate(packet, "idea_graph_context_packet.schema.json")
        return packet


__all__ = ["CEG_SEMANTIC_OWNER", "IdeaGraphContextService", "IdeaGraphProvider"]
