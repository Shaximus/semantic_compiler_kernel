"""hannah/speculative_decode/monitor.py encodes a REFUTED collapse law.

BREAK_EVEN_THRESHOLD = 0.662 and adapt_k() raises K only above 0.80.
FRG_GMP: production 27B optimum runs at 0.51–0.56 acceptance. A fallback
threshold ABOVE the measured optimum would disable speculation at the peak.

Falsifier: claimed_fallback_acceptance=0.662, measured_optimum_acceptance=0.560606.
"""
from semantic_compiler.expansion.gem_decode import decode_build

SPEC = (
    "verifier: Qwen3.5-27B dense; draft: MTP; supports: vLLM; "
    "auras: scheduler; anointment: authority_gate"
)
CHECK_ID = "false_break_even_fallback"


def _by_id(result):
    return {c["check_id"]: c for c in result.checks}


def test_662_threshold_fails_against_27b_optimum():
    result = decode_build(
        SPEC,
        params={
            "claimed_fallback_acceptance": 0.662,
            "measured_optimum_acceptance": 0.560606,
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "FAIL"


def test_threshold_below_optimum_passes():
    result = decode_build(
        SPEC,
        params={
            "claimed_fallback_acceptance": 0.40,
            "measured_optimum_acceptance": 0.560606,
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "PASS"


def test_not_engaged_not_emitted():
    result = decode_build(SPEC, params={"target_architecture": "dense"})
    assert CHECK_ID not in _by_id(result)
