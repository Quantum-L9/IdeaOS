import copy, json
from pathlib import Path
import pytest
from ideaos.digests import semantic_digest
from ideaos.errors import IdeaOSError
from ideaos.expansion import gate_expansion
from ideaos.lifecycle import build_decision_node_input
ROOT=Path(__file__).resolve().parents[1]
def packet(): return json.loads((ROOT/"tests"/"expansion_packet.ready.json").read_text())
def ctx(): return {"authority_rules":["DECIDE owns adjudication"],"constraints":["fail closed"]}
def test_binds_invariant_set():
 p=packet(); r=gate_expansion(p); out=build_decision_node_input(p,r,ctx()); assert out["schema"]=="ideaos.decision-node-input/v4"; assert out["authority_bindings"]["invariant_set_digest"]==semantic_digest(p["invariant_set"])
def test_tamper_fails():
 p=packet(); r=gate_expansion(p); p["revised_center"]["wedge"] += " changed"
 with pytest.raises(IdeaOSError): build_decision_node_input(p,r,ctx())
def test_forged_receipt_fails():
 p=packet(); p["candidate_dispositions"]=p["candidate_dispositions"][:-1]; real=gate_expansion(p); assert real["status"]=="BLOCKED"; forged=copy.deepcopy(real); forged["status"]="READY"; forged["blockers"]=[]; forged["decision_node_handoff_allowed"]=True
 with pytest.raises(IdeaOSError): build_decision_node_input(p,forged,ctx())
