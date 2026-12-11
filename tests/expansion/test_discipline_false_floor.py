"""Discipline × Blood Magic: host-offloaded KV is a false floor.

Canon (FRG_DISCIPLINE_RESIDENT_KV_001, FRG_BLOOD_MAGIC false_capacity):
reserve is only reserve if the execution surface can address it.
Counting host-offload tokens in the Discipline admission pool is
false_capacity. MEASURED crash: LI-02 FLASHINFER + spec-decode.

Falsifier: gpu_kv=1000, claimed_kv=1500 (includes 500 host offload).

This test must FAIL until checks.py implements the law.
"""
from semantic_compiler.expansion.gem_decode import decode_build

SPEC = (
    "verifier: Qwen3.5-27B dense; draft: MTP; supports: vLLM, Blood Magic; "
    "auras: scheduler, Discipline; anointment: authority_gate"
)
CHECK_ID = "discipline_false_floor"


def _by_id(result):
    return {c["check_id"]: c for c in result.checks}


def test_offload_counted_as_reserve_fails():
    result = decode_build(
        SPEC,
        params={
            "gpu_kv_pool_tokens": 1000,
            "host_offload_kv_tokens": 500,
            "claimed_kv_pool_tokens": 1500,
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "FAIL"
    reason = check["reason"].lower()
    assert "false floor" in reason or "false_capacity" in reason


def test_resident_only_pool_passes():
    result = decode_build(
        SPEC,
        params={
            "gpu_kv_pool_tokens": 1000,
            "host_offload_kv_tokens": 500,
            "claimed_kv_pool_tokens": 1000,
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "PASS"


def test_not_engaged_not_emitted():
    result = decode_build(SPEC, params={"target_architecture": "dense"})
    assert CHECK_ID not in _by_id(result)


def test_partial_params_skip():
    result = decode_build(SPEC, params={"host_offload_kv_tokens": 500})
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "SKIP"
