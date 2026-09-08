import json
import unittest
from pathlib import Path

from ideaos.contracts import validate
from ideaos.digests import semantic_digest
from ideaos.errors import ContractValidationError, IdeaOSError
from ideaos.expansion import gate_expansion
from ideaos.lifecycle import build_decision_node_input
from ideaos.runtime import IdeaOSRuntime, runtime_capabilities

ROOT = Path(__file__).resolve().parents[1]


class FakeIdeaGraphProvider:
    name = "test-ceg-adapter"
    semantic_owner = "Quantum-L9/Cognitive.Engine.Graphs"
    read_only = True

    def query(self, request):
        return {
            "idea_id": request["idea_id"],
            "graph_snapshot": {
                "domain_id": "idea-portfolio",
                "domain_version": "1.0.0",
                "domain_spec_digest": "sha256:" + "1" * 64,
                "engine_version": "2.0.0",
                "revision": "graph-rev-42",
                "observed_at": "2026-09-08T17:30:00Z",
            },
            "intersections": [
                {
                    "other_idea_id": "semantic-motifs",
                    "relationship": "ENABLES",
                    "direction": "incoming",
                    "evidence_state": "SUPPORTED_INFERENCE",
                    "confidence": 0.88,
                    "evidence_refs": ["ceg://idea-portfolio/edge/42"],
                    "explanation": "Shared representation substrate reduces new implementation surface.",
                    "metrics": {"shared_capabilities": 3.0},
                }
            ],
            "ranking_context": {
                "available": True,
                "rank": 2,
                "population": 17,
                "score": 0.91,
                "score_semantics": "CEG portfolio leverage score; not lifecycle authorization",
                "ranking_ref": "ceg://idea-portfolio/rankings/graph-rev-42",
                "evidence_state": "SUPPORTED_INFERENCE",
                "metrics": {"outgoing_enablement": 4.0},
            },
        }


class MutatingProvider(FakeIdeaGraphProvider):
    read_only = False


class WrongOwnerProvider(FakeIdeaGraphProvider):
    semantic_owner = "IdeaOS"


class IdeaGraphContextTests(unittest.TestCase):
    def projection(self):
        return {
            "schema": "ideaos.idea-graph-projection/v1",
            "idea_id": "l9-revops",
            "source_refs": ["Ideas/Ideas 2/l9_revops.zip"],
            "source_digest": "sha256:" + "2" * 64,
            "lifecycle": {
                "stage": "expand",
                "decision": None,
                "proof_state": "P1",
                "execution_state": None,
            },
            "assertions": [
                {
                    "kind": "capability",
                    "relation": "produces",
                    "key": "commercial_action_orchestration",
                    "evidence_state": "VERIFIED",
                    "source_refs": ["phase_1/PHASE_1_LOCK.md"],
                }
            ],
            "unknowns": [],
        }

    def artifact(self):
        return {
            "schema": "ideaos.idea-graph-context-request/v1",
            "idea_id": "l9-revops",
            "graph_domain": "idea-portfolio",
            "projection": self.projection(),
            "query": {
                "include_incoming": True,
                "include_outgoing": True,
                "include_conflicts": True,
                "include_ranking_context": True,
                "max_results": 25,
            },
        }

    def runtime_request(self):
        return {
            "schema": "ideaos.run-request/v1",
            "request_id": "req-portfolio-1",
            "objective": "obtain authoritative cross-idea portfolio context",
            "mode": "idea_graph_context",
            "inputs": {"artifact": self.artifact()},
            "constraints": ["CEG owns ranking"],
            "context_refs": ["Ideas/"],
            "authority_rules": ["portfolio context is evidence, not authorization"],
            "trace_id": "trace-portfolio-1",
            "validation_profile": "strict",
            "output_contract": {"schema_name": "idea_graph_context_packet.schema.json"},
        }

    def test_runtime_binds_ceg_context_to_exact_request(self):
        request = self.runtime_request()
        receipt = IdeaOSRuntime(idea_graph_provider=FakeIdeaGraphProvider()).execute(request)
        packet = receipt["output"]
        self.assertEqual(receipt["status"], "succeeded")
        self.assertEqual(packet["provider"]["semantic_owner"], "Quantum-L9/Cognitive.Engine.Graphs")
        self.assertTrue(packet["provider"]["read_only"])
        self.assertEqual(packet["input_digest"], semantic_digest(request["inputs"]["artifact"]))
        self.assertEqual(packet["ranking_context"]["rank"], 2)

    def test_runtime_capabilities_publish_portfolio_operation(self):
        caps = runtime_capabilities()
        operations = {op["mode"]: op for op in caps["operations"]}
        self.assertIn("idea_graph_context", operations)
        self.assertTrue(operations["idea_graph_context"]["provider_required"])
        self.assertEqual(operations["idea_graph_context"]["side_effect_class"], "external_read")
        self.assertFalse(operations["idea_graph_context"]["deterministic"])

    def test_projection_forbids_ideaos_authored_portfolio_rank(self):
        projection = self.projection()
        projection["portfolio_rank"] = 1
        with self.assertRaises(ContractValidationError):
            validate(projection, "idea_graph_projection.schema.json")

    def test_provider_must_be_ceg_and_read_only(self):
        with self.assertRaises(IdeaOSError):
            IdeaOSRuntime(idea_graph_provider=WrongOwnerProvider()).execute(self.runtime_request())
        with self.assertRaises(IdeaOSError):
            IdeaOSRuntime(idea_graph_provider=MutatingProvider()).execute(self.runtime_request())

    def test_decision_context_rejects_portfolio_evidence_for_other_idea(self):
        packet = json.loads((ROOT / "tests" / "expansion_packet.ready.json").read_text())
        graph_receipt = IdeaOSRuntime(idea_graph_provider=FakeIdeaGraphProvider()).execute(
            self.runtime_request()
        )["output"]
        graph_receipt["idea_id"] = "some-other-idea"
        context = {
            "authority_rules": ["decision node owns adjudication"],
            "constraints": ["fail closed"],
            "portfolio_context": graph_receipt,
        }
        # Revalidate after changing idea_id: the context packet is structurally valid,
        # so lifecycle identity binding must reject it.
        validate(graph_receipt, "idea_graph_context_packet.schema.json")
        with self.assertRaises(IdeaOSError):
            build_decision_node_input(packet, gate_expansion(packet), context)


if __name__ == "__main__":
    unittest.main()
