"""Spell Echo × GMP: CUDA-graph replay is shape-static in K.

A graph captured at one speculative width and replayed at another is
stale Spell Echo — the extra projectiles never entered the capture.
Falsifier: captured K=6, executed K=10.

This test must FAIL until checks.py implements the law.
"""
from semantic_compiler.expansion.gem_decode import decode_build

SPEC = (
    "verifier: Qwen3.5-27B dense; draft: MTP; supports: vLLM, GMP, Spell Echo; "
    "auras: scheduler; anointment: authority_gate"
)
CHECK_ID = "spell_echo_stale_graph_k"


def _by_id(result):
    return {c["check_id"]: c for c in result.checks}


def test_captured_k_not_equal_executed_k_fails():
    """Falsifier: graph captured at K=6, GMP width run at K=10."""
    result = decode_build(
        SPEC,
        params={
            "graph_captured_k": 6,
            "speculative_k": 10,
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "FAIL"
    reason = check["reason"].lower()
    assert "stale" in reason or "recapture" in reason


def test_explicit_executed_k_mismatch_fails():
    result = decode_build(
        SPEC,
        params={
            "graph_captured_k": 6,
            "graph_executed_k": 7,
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "FAIL"


def test_captured_matches_speculative_k_passes():
    result = decode_build(
        SPEC,
        params={
            "graph_captured_k": 6,
            "speculative_k": 6,
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "PASS"


def test_not_engaged_not_emitted():
    result = decode_build(SPEC, params={"target_architecture": "dense"})
    assert CHECK_ID not in _by_id(result)


def test_partial_params_skip():
    result = decode_build(SPEC, params={"graph_captured_k": 6})
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "SKIP"
