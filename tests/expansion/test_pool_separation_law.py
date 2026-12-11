"""Enlighten × Blood Magic / Dragonfly: same-pool composition law.

Canon (enlightenment-sup.md, FRG_ENLIGHTEN_BCC, FRG_BLOOD_MAGIC):
multipliers compose only when they charge the SAME resource pool.
Cross-pool product is the named failure `double_counted_enlighten`.

This test must FAIL until checks.py implements the law. A check that
cannot fail proves nothing.
"""
from semantic_compiler.expansion.gem_decode import decode_build

SPEC = (
    "verifier: Qwen3.5-27B dense; draft: MTP; supports: vLLM, Enlighten, Blood Magic; "
    "auras: scheduler, Discipline; anointment: authority_gate"
)

CHECK_ID = "double_counted_enlighten"


def _by_id(result):
    return {c["check_id"]: c for c in result.checks}


def test_cross_pool_product_fails():
    """Falsifier: BCC on expert weights × Dragonfly on KV must not multiply."""
    result = decode_build(
        SPEC,
        params={
            "reservation_modifiers": [
                {"name": "enlighten_bcc", "pool": "expert_weight_residency",
                 "operation": "multiply", "factor": 1.0 / 5.96},
                {"name": "dragonfly", "pool": "kv_cache",
                 "operation": "multiply", "factor": 0.50},
            ],
            "claimed_compose": "product",
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "FAIL"
    assert "same pool" in check["reason"].lower() or "cross-pool" in check["reason"].lower()


def test_same_pool_product_passes():
    result = decode_build(
        SPEC,
        params={
            "reservation_modifiers": [
                {"name": "enlighten_bcc", "pool": "expert_weight_residency",
                 "operation": "multiply", "factor": 1.0 / 5.96},
                {"name": "enlighten_level", "pool": "expert_weight_residency",
                 "operation": "multiply", "factor": 0.96},
            ],
            "claimed_compose": "product",
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "PASS"


def test_sum_by_pool_passes_when_pools_differ():
    result = decode_build(
        SPEC,
        params={
            "reservation_modifiers": [
                {"name": "enlighten_bcc", "pool": "expert_weight_residency",
                 "operation": "multiply", "factor": 1.0 / 5.96},
                {"name": "dragonfly", "pool": "kv_cache",
                 "operation": "multiply", "factor": 0.50},
            ],
            "claimed_compose": "sum_by_pool",
        },
    )
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "PASS"


def test_absent_modifiers_not_emitted():
    """A build that does not claim reservation composition is not scored."""
    result = decode_build(SPEC, params={"target_architecture": "dense"})
    assert CHECK_ID not in _by_id(result)


def test_empty_modifiers_skip():
    result = decode_build(SPEC, params={"reservation_modifiers": []})
    check = _by_id(result)[CHECK_ID]
    assert check["status"] == "SKIP"
