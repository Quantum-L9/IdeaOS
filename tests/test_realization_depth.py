import pytest

from ideaos.engine import IdeaOSEngine
from ideaos.errors import ContractValidationError


def _satisfied_assurance():
    """Execution assurance that clears every gate.

    These tests exercise the realization-depth axis. Promotion is separately
    gated by the execution-assurance contract, so a packet that is meant to
    reach `execution_authorized` has to clear that gate too; otherwise the
    assertions here would be measuring assurance rather than depth.
    """
    gate = {"state": "SATISFIED", "evidence_refs": ["evidence:test"]}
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


def decision_packet(decision="GO", mode="BUILD_TO_PROVE", *, met=True):
    realization = {
        "mode": mode,
        "rationale": "test realization choice",
    }
    if mode in {"BLUEPRINT_ONLY", "BUILD_TO_PROVE", "BUILD_TO_SCALE"}:
        realization["target_state"] = "target reached"
    if mode == "BUILD_TO_PROVE":
        realization["reassessment_trigger"] = "proof receipt exists"

    packet = {
        "schema": "ideaos.idea-decision-packet/v2",
        "idea_id": "fixture-idea",
        "decision": decision,
        "realization": realization,
        "execution_assurance": _satisfied_assurance(),
        "produced_at": "2026-09-10T17:00:00Z",
    }
    if decision == "CONDITIONAL_GO":
        packet["conditions"] = [{"id": "proof", "statement": "proof complete", "met": met}]
    return packet


def test_go_blueprint_only_is_execution_ready_but_depth_bounded():
    engine = IdeaOSEngine()
    artifact = decision_packet(mode="BLUEPRINT_ONLY")

    evaluation = engine.evaluate_packet(artifact)
    packet = engine.build_execution_packet(artifact)

    assert evaluation["computed_promotion"]["state"] == "execution_ready"
    assert evaluation["realization_mode"] == "BLUEPRINT_ONLY"
    assert packet["status"] == "execution_authorized"
    assert packet["realization"] == artifact["realization"]


def test_conditional_go_build_to_prove_waits_for_conditions():
    engine = IdeaOSEngine()
    artifact = decision_packet(decision="CONDITIONAL_GO", mode="BUILD_TO_PROVE", met=False)

    evaluation = engine.evaluate_packet(artifact)
    packet = engine.build_execution_packet(artifact)

    assert evaluation["computed_promotion"]["state"] == "conditional"
    assert evaluation["computed_promotion"]["unmet_conditions"] == ["proof"]
    assert packet["status"] == "blocked"
    assert packet["realization"]["mode"] == "BUILD_TO_PROVE"
    assert packet["realization"]["reassessment_trigger"] == "proof receipt exists"


def test_conditional_go_build_to_prove_preserves_stop_trigger_when_ready():
    engine = IdeaOSEngine()
    artifact = decision_packet(decision="CONDITIONAL_GO", mode="BUILD_TO_PROVE", met=True)

    packet = engine.build_execution_packet(artifact)

    assert packet["status"] == "execution_authorized"
    assert packet["realization"]["reassessment_trigger"] == "proof receipt exists"


def test_hold_requires_no_realization():
    engine = IdeaOSEngine()
    artifact = decision_packet(decision="HOLD", mode="BUILD_TO_PROVE")

    with pytest.raises(ContractValidationError):
        engine.evaluate_packet(artifact)


def test_no_go_no_realization_produces_no_execution_required():
    engine = IdeaOSEngine()
    artifact = decision_packet(decision="NO_GO", mode="NO_REALIZATION")

    packet = engine.build_execution_packet(artifact)

    assert packet["status"] == "no_execution_required"
    assert packet["realization"]["mode"] == "NO_REALIZATION"


def test_go_cannot_use_no_realization():
    engine = IdeaOSEngine()
    artifact = decision_packet(decision="GO", mode="NO_REALIZATION")

    with pytest.raises(ContractValidationError):
        engine.evaluate_packet(artifact)


def test_build_to_prove_requires_reassessment_trigger():
    engine = IdeaOSEngine()
    artifact = decision_packet(mode="BUILD_TO_PROVE")
    del artifact["realization"]["reassessment_trigger"]

    with pytest.raises(ContractValidationError):
        engine.evaluate_packet(artifact)
