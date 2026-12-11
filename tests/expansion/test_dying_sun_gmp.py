"""Dying Sun × GMP: flask extra-K still obeys the marginal-yield boundary.

Dying Sun temporarily widens speculative width (rig_map row 27). GMP
says fire the next projectile only while marginal yield exceeds cost.
Composed width = speculative_k + dying_sun_extra_k. Evaluating yield
on base K while claiming extra K is fiction.

Falsifier: base K=6, extra K=4, boundary K=6 (composed 10 is past).

This test must FAIL until checks.py implements the law.
"""
from semantic_compiler.expansion.gem_decode import decode_build

SPEC = (
    "verifier: Qwen3.5-27B dense; draft: MTP; supports: vLLM, GMP; "
    "flask: Dying Sun; auras: scheduler; anointment: authority_gate"
)
CHECK_ID = "dying_sun_gmp_overinvert"


def _by_id(result):
    return {c["check_id"]: c for c in result.checks}


def test_composed_k_past_boundary_fails():
    result = decode_build(
        SPEC,
        params={
            "speculative_k": 6,
            "dying_sun_extra_k": 4,
            "boundary_k": 6,
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "FAIL"
    reason = check["reason"].lower()
    assert "past" in reason or "over" in reason


def test_composed_k_at_boundary_passes():
    result = decode_build(
        SPEC,
        params={
            "speculative_k": 6,
            "dying_sun_extra_k": 0,
            "boundary_k": 6,
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "PASS"


def test_composed_k_under_boundary_passes():
    result = decode_build(
        SPEC,
        params={
            "speculative_k": 3,
            "dying_sun_extra_k": 1,
            "boundary_k": 6,
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "PASS"


def test_not_engaged_not_emitted():
    result = decode_build(SPEC, params={"target_architecture": "dense"})
    assert CHECK_ID not in _by_id(result)


def test_partial_params_skip():
    result = decode_build(SPEC, params={"dying_sun_extra_k": 4})
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "SKIP"
