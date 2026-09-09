import pytest
from ideaos.errors import IdeaOSError
from ideaos.feedback import build_outcome_signal, gate_feedback_loop
def admission(): return {"schema":"ideaos.execution-admission-receipt/v1","idea_id":"x","status":"ADMITTED","execution_may_start":True,"execution_packet_digest":"sha256:"+"1"*64,"target_state_digest":"sha256:"+"2"*64,"failed_checks":[],"unknown_checks":[],"stale_artifact_ids":[],"input_digest":"sha256:"+"3"*64}
def test_improvement_without_runtime_delta_is_blocked_claim_not_authority():
 r=build_outcome_signal({"schema":"ideaos.outcome-feedback-request/v1","idea_id":"x","execution_packet_digest":"sha256:"+"1"*64,"execution_admission_receipt":admission(),"execution_result":"SUCCEEDED","expected_outcomes":["better"],"observed_outcomes":["seems better"],"claims_improvement":True,"runtime_delta_evidence_refs":[]}); assert r["improvement_claim_status"]=="BLOCKED_MISSING_RUNTIME_DELTA"; assert r["authority_class"]=="ADVISORY"; assert not r["canonical_write_authority"]
def loop(): return {"schema":"ideaos.feedback-loop-request/v1","loop_id":"L1","topology_class":"CONTINUOUS","participants":["IdeaOS","world-model"],"authority_ceiling":"ADVISORY","controls":{k:"PRESENT" for k in ["generation_counter","quorum_gate","cooling_period","idempotency_key","rollback_path"]},"anti_pattern_guards":{k:{"applicable":True,"status":"PRESENT"} for k in ["oscillation_guard","amplification_guard","cache_desync_guard","partial_lock_guard","ring_latency_guard"]}}
def test_loop_ready_only_when_controls_present(): assert gate_feedback_loop(loop())["status"]=="READY"
def test_loop_missing_control_blocks():
 d=loop(); d["controls"]["idempotency_key"]="MISSING"; assert gate_feedback_loop(d)["status"]=="BLOCKED"
def test_loop_unknown_is_not_ready():
 d=loop(); d["controls"]["rollback_path"]="UNKNOWN"; assert gate_feedback_loop(d)["status"]=="UNKNOWN"

def test_outcome_packet_must_match_admission():
 d={"schema":"ideaos.outcome-feedback-request/v1","idea_id":"x","execution_packet_digest":"sha256:"+"9"*64,"execution_admission_receipt":admission(),"execution_result":"SUCCEEDED","expected_outcomes":[],"observed_outcomes":[],"claims_improvement":False,"runtime_delta_evidence_refs":[]}
 with pytest.raises(IdeaOSError): build_outcome_signal(d)
