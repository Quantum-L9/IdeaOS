import json
from pathlib import Path
import pytest
from ideaos.decision import bind_decision_packet
from ideaos.digests import semantic_digest
from ideaos.errors import IdeaOSError
from ideaos.expansion import gate_expansion
from ideaos.lifecycle import build_decision_node_input
ROOT=Path(__file__).resolve().parents[1]
def node_input():
 p=json.loads((ROOT/"tests"/"expansion_packet.ready.json").read_text()); return build_decision_node_input(p,gate_expansion(p),{"authority_rules":["DECIDE"],"constraints":["fail closed"]})
def output(inp):
 return {"schema":"ideaos.decision-node-output/v4","idea_id":"fixture-idea","decision_node_input_digest":semantic_digest(inp),"perspectives":{"deployability":{"score":8,"findings":[]},"marketability":{"score":8,"findings":[]},"economics":{"score":8,"findings":[]}},"red_team":{"findings":[]},"board_votes":[{"member":"a","vote":"GO","reason":"r","confidence":"high"},{"member":"b","vote":"GO","reason":"r","confidence":"high"},{"member":"c","vote":"GO","reason":"r","confidence":"high"}],"decision":"GO","conditions":[],"dissent":[],"evidence_acquisition":[],"decision_evidence_register":[],"invariant_basis":[{"invariant_id":"INV-001","relationship":"CONSTRAINS","rationale":"authority","evidence_refs":["E-001"]},{"invariant_id":"INV-002","relationship":"SUPPORTS","rationale":"execution boundary","evidence_refs":["E-002"]}],"decision_basis":[{"criterion":"architecture","conclusion":"fit","evidence_refs":["E-001","E-002"],"invariant_refs":["INV-001","INV-002"],"epistemic_state":"VERIFIED","authority_class":"DECISION_AUTHORITY"}],"accepted_unknowns":[],"stale_if":["invariant_set","gate_policy","decision_input"],"produced_at":"2026-09-08T12:00:00Z"}
def test_valid_go_binds():
 i=node_input(); p=bind_decision_packet({"schema":"ideaos.decision-binding-request/v1","decision_node_input":i,"decision_node_output":output(i)}); assert p["decision"]=="GO"; assert set(p["invariant_basis"])=={"INV-001","INV-002"}
def test_authorizing_decision_must_cover_locked_invariants():
 i=node_input(); o=output(i); o["invariant_basis"]=o["invariant_basis"][:1]
 with pytest.raises(IdeaOSError): bind_decision_packet({"schema":"ideaos.decision-binding-request/v1","decision_node_input":i,"decision_node_output":o})
def test_forged_input_digest_blocks():
 i=node_input(); o=output(i); o["decision_node_input_digest"]="sha256:"+"0"*64
 with pytest.raises(IdeaOSError): bind_decision_packet({"schema":"ideaos.decision-binding-request/v1","decision_node_input":i,"decision_node_output":o})
