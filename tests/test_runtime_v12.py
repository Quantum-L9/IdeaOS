import json
from pathlib import Path
from ideaos.expansion import gate_expansion
from ideaos.runtime import IdeaOSRuntime, runtime_capabilities

ROOT=Path(__file__).resolve().parents[1]

def run_request(mode, artifact, output):
    return {"schema":"ideaos.run-request/v1","request_id":"req-1","objective":"test","mode":mode,"inputs":{"artifact":artifact},"constraints":["fail closed"],"context_refs":["fixture"],"authority_rules":["no self authority"],"trace_id":"trace-1","validation_profile":"strict","output_contract":{"schema_name":output}}

def test_registry_and_capabilities_are_schema_bound():
    caps=runtime_capabilities(); assert caps["schema"]=="ideaos.runtime-capabilities/v2"; assert {x["mode"] for x in caps["operations"]} >= {"decision_bind","execution_admission","revalidation_plan","outcome_feedback","feedback_loop_gate"}

def test_run_receipt_carries_stable_transformation_run():
    packet=json.loads((ROOT/"tests"/"expansion_packet.ready.json").read_text())
    rt=IdeaOSRuntime(); req=run_request("expansion_gate",packet,"expansion_gate_receipt.schema.json")
    a=rt.execute(req); b=rt.execute(req)
    assert a["transformation_run"]["transformation_run_id"]==b["transformation_run"]["transformation_run_id"]
    assert a["output"]==gate_expansion(packet)
