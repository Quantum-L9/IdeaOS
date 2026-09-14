from ideaos.assurance import evaluate_execution_assurance
from ideaos.engine import IdeaOSEngine


def assurance(state="SATISFIED"):
    gate = {"state": state, "evidence_refs": ["evidence:test"]}
    return {
        "architectural_integrity": {
            "complexity_earned": dict(gate),
            "ownership_explicit": dict(gate),
            "material_assumptions_supported": dict(gate),
        },
        "epistemic_integrity": {
            "material_unknowns_closed": dict(gate),
            "validation_is_discriminating": dict(gate),
        },
        "protected_actions": [],
    }


def decision(extra=None):
    packet = {
        "schema": "ideaos.idea-decision-packet/v2",
        "idea_id": "idea-test",
        "decision": "GO",
        "realization": {
            "mode": "BLUEPRINT_ONLY",
            "rationale": "test realization choice",
            "target_state": "target reached",
        },
        "produced_at": "2026-09-10T19:00:00Z",
    }
    packet.update(extra or {})
    return packet


def test_execution_assurance_accepts_satisfied_gates():
    ok, reasons = evaluate_execution_assurance(assurance())
    assert ok is True
    assert reasons == []


def test_unknown_architectural_gate_blocks():
    ok, reasons = evaluate_execution_assurance(assurance("UNKNOWN"))
    assert ok is False
    assert any("UNKNOWN" in r for r in reasons)


def test_go_without_assurance_does_not_cross_execution_boundary():
    packet = IdeaOSEngine().build_execution_packet(decision())
    assert packet["status"] == "blocked"
    assert any("assurance" in r for r in packet["reasons"])


def test_go_with_satisfied_assurance_is_authorized():
    packet = IdeaOSEngine().build_execution_packet(decision({"execution_assurance": assurance()}))
    assert packet["status"] == "execution_authorized"


def test_protected_action_requires_scoped_approval_reference():
    a = assurance()
    a["protected_actions"] = [
        {
            "action": "publish",
            "target": "repo:Quantum-L9/example",
            "scope": "pull_request",
            "approval_state": "SATISFIED",
        }
    ]
    ok, reasons = evaluate_execution_assurance(a)
    assert ok is False
    assert any("approval_ref" in r for r in reasons)
