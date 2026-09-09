from ideaos.execution import admit_execution
def packet(): return {"schema":"ideaos.idea-execution-packet/v2","idea_id":"x","status":"execution_authorized","reasons":["GO"],"decision_packet_digest":"sha256:"+"1"*64,"invariant_set_digest":"sha256:"+"2"*64,"invariant_refs":["INV-1"],"stale_if":["target"],"execution_admission_required":True,"work_items":[],"input_digest":"sha256:"+"3"*64}
def req(): return {"schema":"ideaos.execution-admission-request/v1","execution_packet":packet(),"target_state_refs":["repo@abc"],"stale_artifact_ids":[],"freshness_checks":[{"id":"head","status":"PASS","evidence_refs":["repo@abc"]}],"capability_checks":[{"id":"executor","status":"PASS","evidence_refs":["probe"]}],"authority_checks":[{"id":"scope","status":"PASS","evidence_refs":["decision"]}]}
def test_all_pass_admitted(): assert admit_execution(req())["status"]=="ADMITTED"
def test_stale_blocks():
 d=req(); d["stale_artifact_ids"]=["decision"]; assert admit_execution(d)["status"]=="BLOCKED"
def test_unknown_capability_is_unknown():
 d=req(); d["capability_checks"][0]["status"]="UNKNOWN"; assert admit_execution(d)["status"]=="UNKNOWN"
