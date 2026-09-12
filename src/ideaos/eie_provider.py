"""EIE-backed commercial research for IdeaOS, transported only through Gate.

IdeaOS owns the questions and lifecycle authority. EIE owns evidence acquisition
and uncertainty reduction. Gate owns routing. This adapter is deliberately a
client-only seam: it never names an EIE URL, constructs TransportPackets, or
registers IdeaOS as a worker node.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import Awaitable, Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Protocol, TypeVar

from constellation_node_sdk.gate import (
    GateClient,
    GateClientConfig,
    get_gate_client_config_from_env,
)

from .digests import semantic_digest
from .errors import IdeaOSError
from .settings import get_example_config

IDEAOS_GATE_IDENTITY = "ideaos"
EIE_ACTION = "converge"
EIE_OBJECT_TYPE = "ideaos.commercial_evidence"
_T = TypeVar("_T")


class GateExecutor(Protocol):
    """The small Gate_SDK application surface IdeaOS consumes."""

    async def execute(
        self,
        *,
        action: str,
        payload: Mapping[str, Any],
        tenant: str | Mapping[str, Any],
        idempotency_key: str | None = None,
        timeout_ms: int | None = None,
        correlation_id: str | None = None,
        trace_id: str | None = None,
        classification: str = "internal",
        compliance_tags: tuple[str, ...] = (),
        retention_days: int = 90,
        priority: int = 2,
    ) -> Any: ...


def _run_sync(factory: Callable[[], Awaitable[_T]]) -> _T:
    """Run one async Gate call without changing IdeaOS's synchronous runtime API."""

    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(factory())

    # A library caller may invoke the synchronous IdeaOS runtime from an async
    # application. Do not call asyncio.run() on that loop. The public contract
    # stays synchronous while the SDK call gets a private short-lived loop.
    with ThreadPoolExecutor(max_workers=1, thread_name_prefix="ideaos-eie") as pool:
        return pool.submit(lambda: asyncio.run(factory())).result()


def _build_gate_client() -> GateClient:
    """Build the canonical Gate client from the shared L9 environment contract."""

    base = get_gate_client_config_from_env()
    config = GateClientConfig(
        **{
            **base.model_dump(),
            # IdeaOS is an outbound capability consumer, not a worker node.
            # The identity exists only so Gate can authenticate and reply to
            # this client-originated request.
            "local_node": IDEAOS_GATE_IDENTITY,
        }
    )
    return GateClient(config)


def _question_alias(index: int) -> str:
    return f"question_{index:03d}"


def _research_objective(
    request: dict[str, Any], aliases: list[tuple[str, dict[str, Any]]]
) -> str:
    lines = [
        "Answer each requested commercial-research question with current, evidence-based facts.",
        "Use the target field name exactly. If evidence is insufficient, omit that field rather than inventing an answer.",
        f"Idea ID: {request['idea_id']}",
    ]
    scope = request.get("scope") or []
    if scope:
        lines.append("Research scope: " + ", ".join(str(item) for item in scope))
    lines.append("Question map:")
    lines.extend(f"- {alias}: {question['question']}" for alias, question in aliases)
    return "\n".join(lines)


def _as_answer(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _float_or_zero(value: Any) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError):
        return 0.0
    return max(0.0, min(score, 1.0))


def _confidence_label(score: float, *, answered: bool) -> str:
    if not answered or score <= 0.0:
        return "unknown"
    if score >= 0.80:
        return "high"
    if score >= 0.60:
        return "medium"
    return "low"


def _field_confidences(payload: Mapping[str, Any]) -> dict[str, float]:
    result: dict[str, float] = {}
    feature_vector = payload.get("feature_vector")
    if isinstance(feature_vector, Mapping):
        tracking = feature_vector.get("confidence_tracking")
        if isinstance(tracking, Mapping):
            fields = tracking.get("fields")
            if isinstance(fields, Mapping):
                for field_name, state in fields.items():
                    if isinstance(field_name, str) and isinstance(state, Mapping):
                        result[field_name] = _float_or_zero(state.get("confidence"))

    for pass_meta in payload.get("inferences") or []:
        if not isinstance(pass_meta, Mapping):
            continue
        per_field = pass_meta.get("per_field_confidence")
        if not isinstance(per_field, Mapping):
            continue
        for field_name, score in per_field.items():
            if isinstance(field_name, str):
                result[field_name] = _float_or_zero(score)
    return result


def _append_source(values: list[str], candidate: Any) -> None:
    if isinstance(candidate, str):
        normalized = candidate.strip()
        if normalized and normalized not in values:
            values.append(normalized)


def _extract_sources(payload: Mapping[str, Any]) -> list[str]:
    """Read evidence citations when EIE exposes them, without inventing URLs."""

    sources: list[str] = []

    def inspect(value: Any) -> None:
        if isinstance(value, Mapping):
            for key in ("sources", "citations"):
                items = value.get(key)
                if isinstance(items, list):
                    for item in items:
                        _append_source(sources, item)
            for key in ("enrichment_payload", "raw"):
                nested = value.get(key)
                if isinstance(nested, (Mapping, list)):
                    inspect(nested)
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, (Mapping, list)):
                    inspect(item)

    inspect(payload)
    return sources


class EIECommercialResearchProvider:
    """Fulfill IdeaOS CommercialResearchProvider through Gate -> EIE.

    One IdeaOS request becomes one EIE convergence operation. Question IDs are
    mapped to deterministic field aliases so EIE can research the whole evidence
    request as one entity while IdeaOS retains the question authority boundary.
    """

    def __init__(
        self,
        gate_client: GateExecutor | None = None,
        *,
        tenant_id: str | None = None,
        timeout_ms: int | None = None,
        consensus_threshold: float | None = None,
        max_variations: int | None = None,
    ) -> None:
        config = get_example_config()
        self._gate_client = gate_client
        self._tenant_id = (tenant_id or config.eie_tenant_id).strip()
        self._timeout_ms = timeout_ms if timeout_ms is not None else config.eie_timeout_ms
        self._consensus_threshold = (
            consensus_threshold
            if consensus_threshold is not None
            else config.eie_consensus_threshold
        )
        self._max_variations = (
            max_variations if max_variations is not None else config.eie_max_variations
        )
        if not self._tenant_id:
            raise IdeaOSError("IDEAOS_EIE_TENANT_ID must not be blank")
        if self._timeout_ms <= 0:
            raise IdeaOSError("IDEAOS_EIE_TIMEOUT_MS must be positive")
        if not 0.0 <= self._consensus_threshold <= 1.0:
            raise IdeaOSError("IDEAOS_EIE_CONSENSUS_THRESHOLD must be between 0 and 1")
        if not 1 <= self._max_variations <= 5:
            raise IdeaOSError("IDEAOS_EIE_MAX_VARIATIONS must be between 1 and 5")

    @property
    def name(self) -> str:
        return "eie-via-constellation-gate"

    @property
    def gate_client(self) -> GateExecutor:
        if self._gate_client is None:
            self._gate_client = _build_gate_client()
        return self._gate_client

    def research(self, request: dict[str, Any]) -> list[dict[str, Any]]:
        return _run_sync(lambda: self._research_async(request))

    async def _research_async(self, request: dict[str, Any]) -> list[dict[str, Any]]:
        aliases = [
            (_question_alias(index), question)
            for index, question in enumerate(request["questions"])
        ]
        schema = {alias: "string" for alias, _question in aliases}

        # Empty strings are deliberate. EIE convergence currently discovers
        # gaps from fields present in entity_state; a missing key or None would
        # disappear before MetaPromptPlanner can target it.
        entity = {alias: "" for alias, _question in aliases}
        operation_digest = semantic_digest(request).removeprefix("sha256:")
        idempotency_key = f"ideaos-commercial-{operation_digest}"
        eie_payload: dict[str, Any] = {
            "entity": entity,
            "object_type": EIE_OBJECT_TYPE,
            "schema": schema,
            "objective": _research_objective(request, aliases),
            "consensus_threshold": self._consensus_threshold,
            "max_variations": self._max_variations,
            "idempotency_key": idempotency_key,
        }

        try:
            packet = await self.gate_client.execute(
                action=EIE_ACTION,
                payload=eie_payload,
                tenant=self._tenant_id,
                idempotency_key=idempotency_key,
                timeout_ms=self._timeout_ms,
                classification="internal",
                compliance_tags=("ideaos", "commercial-evidence"),
                retention_days=90,
                priority=2,
            )
        except Exception as exc:
            raise IdeaOSError(f"EIE commercial research failed through Gate: {exc}") from exc

        payload = getattr(packet, "payload", None)
        if not isinstance(payload, Mapping):
            raise IdeaOSError(
                "Gate returned a commercial research response without a mapping payload"
            )
        if payload.get("state") != "completed":
            reason = payload.get("failure_reason") or "EIE convergence did not complete"
            raise IdeaOSError(f"EIE commercial research did not complete: {reason}")

        fields = payload.get("fields")
        if not isinstance(fields, Mapping):
            fields = {}
        aggregate_confidence = _float_or_zero(payload.get("confidence"))
        per_field_confidence = _field_confidences(payload)
        sources = _extract_sources(payload)
        if not sources:
            header = getattr(packet, "header", None)
            packet_id = getattr(header, "packet_id", None)
            if packet_id:
                sources = [f"gate-response-packet:{packet_id}"]

        findings: list[dict[str, Any]] = []
        for alias, question in aliases:
            answer = _as_answer(fields.get(alias))
            score = per_field_confidence.get(
                alias, aggregate_confidence if answer else 0.0
            )
            findings.append(
                {
                    "question_id": question["id"],
                    "answer": answer,
                    "sources": list(sources),
                    "confidence": _confidence_label(
                        score, answered=bool(answer.strip())
                    ),
                }
            )
        return findings


__all__ = ["EIECommercialResearchProvider", "GateExecutor"]
