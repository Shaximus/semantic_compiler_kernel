"""Arcane Surge × GMP: threshold must sit below typical spend.

If the trigger threshold is above what the stack actually spends,
the buff never uptimes — width/K never changes. That is a FAIL,
not a SKIP. Falsifier: threshold 10, typical spend 4.
"""
from semantic_compiler.expansion.gem_decode import decode_build

SPEC = (
    "verifier: Qwen3.5-27B dense; draft: MTP; supports: vLLM, GMP; "
    "auras: scheduler; anointment: authority_gate"
)
CHECK_ID = "arcane_surge_uptime"


def _by_id(result):
    return {c["check_id"]: c for c in result.checks}


def test_threshold_above_spend_never_uptimes():
    result = decode_build(
        SPEC,
        params={
            "surge_threshold": 10.0,
            "typical_spend": 4.0,
            "speculative_k": 6,
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "FAIL"
    assert "never" in check["reason"].lower() or "uptime" in check["reason"].lower()


def test_threshold_below_spend_uptimes():
    result = decode_build(
        SPEC,
        params={
            "surge_threshold": 10.0,
            "typical_spend": 12.0,
            "speculative_k": 6,
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "PASS"


def test_not_engaged_not_emitted():
    result = decode_build(SPEC, params={"target_architecture": "dense"})
    assert CHECK_ID not in _by_id(result)
