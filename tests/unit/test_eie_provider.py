from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

from ideaos.commercial import CommercialEvidenceService
from ideaos.eie_provider import EIECommercialResearchProvider
from ideaos.errors import IdeaOSError


class FakeGateClient:
    def __init__(self, payload: dict[str, Any]) -> None:
        self.payload = payload
        self.calls: list[dict[str, Any]] = []

    async def execute(self, **kwargs: Any) -> Any:
        self.calls.append(kwargs)
        return SimpleNamespace(
            payload=self.payload,
            header=SimpleNamespace(packet_id="pkt-eie-001"),
        )


def _request() -> dict[str, Any]:
    return {
        "schema": "ideaos.commercial-evidence-request/v1",
        "idea_id": "idea-42",
        "questions": [
            {"id": "buyer", "question": "Who is the economic buyer?"},
            {"id": "price", "question": "What pricing evidence exists?"},
        ],
        "scope": ["United States", "B2B"],
    }


def test_provider_routes_one_converge_operation_through_gate() -> None:
    gate = FakeGateClient(
        {
            "state": "completed",
            "fields": {
                "question_000": "VP Revenue Operations",
                "question_001": "$20k-$50k annual contract evidence",
            },
            "confidence": 0.82,
            "feature_vector": {
                "confidence_tracking": {
                    "fields": {
                        "question_000": {"confidence": 0.91},
                        "question_001": {"confidence": 0.67},
                    }
                }
            },
        }
    )
    provider = EIECommercialResearchProvider(gate, tenant_id="ideaos")

    findings = provider.research(_request())

    assert len(gate.calls) == 1
    call = gate.calls[0]
    assert call["action"] == "converge"
    assert call["tenant"] == "ideaos"
    assert "destination_node" not in call
    assert "url" not in call
    assert call["payload"]["object_type"] == "ideaos.commercial_evidence"
    assert call["payload"]["entity"] == {"question_000": "", "question_001": ""}
    assert call["payload"]["schema"] == {
        "question_000": "string",
        "question_001": "string",
    }
    assert call["idempotency_key"].startswith("ideaos-commercial-")
    assert findings == [
        {
            "question_id": "buyer",
            "answer": "VP Revenue Operations",
            "sources": ["gate-response-packet:pkt-eie-001"],
            "confidence": "high",
        },
        {
            "question_id": "price",
            "answer": "$20k-$50k annual contract evidence",
            "sources": ["gate-response-packet:pkt-eie-001"],
            "confidence": "medium",
        },
    ]


def test_provider_preserves_eie_citations_when_present() -> None:
    gate = FakeGateClient(
        {
            "state": "completed",
            "fields": {"question_000": "Answer", "question_001": "Answer 2"},
            "confidence": 0.9,
            "enrichment_payload": {
                "citations": ["https://example.test/a", "https://example.test/b"]
            },
        }
    )

    findings = EIECommercialResearchProvider(gate, tenant_id="ideaos").research(_request())

    assert findings[0]["sources"] == ["https://example.test/a", "https://example.test/b"]
    assert findings[1]["sources"] == ["https://example.test/a", "https://example.test/b"]


def test_unanswered_question_remains_unknown() -> None:
    gate = FakeGateClient(
        {
            "state": "completed",
            "fields": {"question_000": "Known"},
            "confidence": 0.95,
        }
    )

    findings = EIECommercialResearchProvider(gate, tenant_id="ideaos").research(_request())

    assert findings[0]["confidence"] == "high"
    assert findings[1] == {
        "question_id": "price",
        "answer": "",
        "sources": ["gate-response-packet:pkt-eie-001"],
        "confidence": "unknown",
    }


def test_non_completed_eie_result_fails_closed() -> None:
    gate = FakeGateClient({"state": "failed", "failure_reason": "provider deadline"})

    with pytest.raises(IdeaOSError, match="provider deadline"):
        EIECommercialResearchProvider(gate, tenant_id="ideaos").research(_request())


def test_commercial_service_certifies_eie_findings_against_request() -> None:
    gate = FakeGateClient(
        {
            "state": "completed",
            "fields": {"question_000": "Buyer", "question_001": "Price"},
            "confidence": 0.75,
        }
    )
    provider = EIECommercialResearchProvider(gate, tenant_id="ideaos")

    packet = CommercialEvidenceService(provider).run(_request())

    assert packet["schema"] == "ideaos.commercial-evidence-packet/v1"
    assert packet["idea_id"] == "idea-42"
    assert packet["provider"] == {
        "name": "eie-via-constellation-gate",
        "deterministic": False,
    }
    assert [finding["question_id"] for finding in packet["findings"]] == ["buyer", "price"]
    assert packet["input_digest"].startswith("sha256:")
