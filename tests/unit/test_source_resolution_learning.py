from ideaos.learning import gate_learning
from ideaos.source_resolution import resolve_sources

D1 = "sha256:" + "1" * 64
D2 = "sha256:" + "2" * 64


def source(sid, digest, rank=1, supersedes=None):
    return {
        "source_id": sid,
        "path": f"/{sid}.md",
        "digest": digest,
        "authority_key": "architecture",
        "authority_rank": rank,
        "supersedes": supersedes or [],
    }


def test_higher_rank_source_becomes_active():
    result = resolve_sources(
        {
            "schema": "ideaos.source-resolution-request/v1",
            "idea_id": "i",
            "sources": [source("old", D1, 1), source("new", D2, 2)],
        }
    )
    assert result["status"] == "RESOLVED"
    assert result["active_source_ids"] == ["new"]


def test_equal_authority_conflict_blocks():
    result = resolve_sources(
        {
            "schema": "ideaos.source-resolution-request/v1",
            "idea_id": "i",
            "sources": [source("a", D1), source("b", D2)],
        }
    )
    assert result["status"] == "BLOCKED"


def test_explicit_supersession_resolves_conflict():
    result = resolve_sources(
        {
            "schema": "ideaos.source-resolution-request/v1",
            "idea_id": "i",
            "sources": [source("old", D1), source("new", D2, supersedes=["old"])],
        }
    )
    assert result["status"] == "RESOLVED"
    assert result["active_source_ids"] == ["new"]


def test_supersession_cycle_blocks():
    result = resolve_sources(
        {
            "schema": "ideaos.source-resolution-request/v1",
            "idea_id": "i",
            "sources": [source("a", D1, supersedes=["b"]), source("b", D2, supersedes=["a"])],
        }
    )
    assert result["status"] == "BLOCKED"


def benchmark(score, failures=0, digest=D1):
    return {
        "suite_id": "ideaos-regression",
        "suite_digest": digest,
        "executed": True,
        "score": score,
        "critical_failures": failures,
        "evidence_ref": "receipt:test",
    }


def learning(base=0.80, candidate=0.82, failures=0):
    return gate_learning(
        {
            "schema": "ideaos.learning-gate-request/v1",
            "patch_id": "p",
            "recurrence_count": 2,
            "confidence": 0.9,
            "baseline": benchmark(base),
            "candidate": benchmark(candidate, failures),
        }
    )


def test_learning_promotes_only_measured_improvement():
    assert learning()["decision"] == "PROMOTE"


def test_learning_blocks_regression():
    assert learning(candidate=0.79)["decision"] == "BLOCK"


def test_learning_blocks_critical_regression():
    assert learning(candidate=0.90, failures=1)["decision"] == "BLOCK"


def test_learning_requires_identical_suite_digest():
    request = {
        "schema": "ideaos.learning-gate-request/v1",
        "patch_id": "p",
        "recurrence_count": 2,
        "confidence": 0.9,
        "baseline": benchmark(0.8),
        "candidate": benchmark(0.9, digest=D2),
    }
    assert gate_learning(request)["decision"] == "BLOCK"
