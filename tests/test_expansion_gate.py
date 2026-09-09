import copy, json
from pathlib import Path
from ideaos.expansion import gate_expansion
ROOT=Path(__file__).resolve().parents[1]
def fixture(): return json.loads((ROOT/"tests"/"expansion_packet.ready.json").read_text())
def test_ready():
 r=gate_expansion(fixture()); assert r["status"]=="READY"; assert r["decision_node_handoff_allowed"]
def test_harvest_required_missing_blocks():
 d=fixture(); d["invariant_harvest"]={"status":"NOT_REQUIRED","reasons":[],"harvested_invariant_ids":[]}; r=gate_expansion(d); assert "HARVEST_REQUIRED_NOT_RUN" in r["blockers"]
def test_locked_conflict_blocks():
 d=fixture(); d["invariant_assessment"][0]["status"]="CONFLICTED"; r=gate_expansion(d); assert "LOCKED_INVARIANT_CONTRADICTION" in r["blockers"]
def test_unauthorized_locked_supersession_blocks():
 d=fixture(); d["invariant_assessment"][0]["status"]="SUPERSEDED"; r=gate_expansion(d); assert "UNAUTHORIZED_INVARIANT_SUPERSESSION" in r["blockers"]
def test_bad_source_binding_blocks():
 d=fixture(); d["invariant_set"]["source_digest"]="sha256:"+"0"*64; r=gate_expansion(d); assert "INVARIANT_SOURCE_DIGEST_MISMATCH" in r["blockers"]
def test_unresolved_evidence_ref_blocks():
 d=fixture(); d["wide_discoveries"][0]["evidence_refs"]=["E-NOPE"]; r=gate_expansion(d); assert "CROSS_ARTIFACT_REFERENCE_MISMATCH" in r["blockers"]

def test_source_profile_count_cannot_bypass_harvest_policy():
 d=fixture(); d["source_profile"]["source_count"]=1; r=gate_expansion(d); assert "SOURCE_PROFILE_COUNT_MISMATCH" in r["blockers"]
