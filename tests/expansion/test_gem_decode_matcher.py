"""
Evidence-graded matcher tests (gem_decode.ontology).

Every case is a documented adjudication from the Omni-Trigger build sheet
(moe-precognition/docs/BUILD_SHEET_OMNI_TRIGGER_AURABOT.md §1.2/§3.2,
2026-08-02): the raw substring fallback force-fit 7 of 20 matches, missed a
real entry, and let unknown auras escape the scope-governance law.
"""

from __future__ import annotations

from semantic_compiler.expansion.gem_decode.checks import run_failure_family_checks
from semantic_compiler.expansion.gem_decode.ontology import (
    lookup_component,
    lookup_component_detailed,
)
from semantic_compiler.expansion.gem_decode.parser import GemBuild
from semantic_compiler.expansion.gem_decode.translator import translate_build


# ---------------------------------------------------------------------------
# Force-fits the substring fallback produced (sheet §1.2) — all must be None.
# ---------------------------------------------------------------------------

def test_mana_no_longer_matches_inside_manager():
    # row 22: 'mana' ⊂ 'ma-nager' -> Mana flask was the audited absurdity.
    assert lookup_component("Anchor-expert residency manager") is None


def test_weak_alias_memory_cannot_claim_host_ram_pool():
    # row 18: BCC retrieval is a semantic-context aura, not physical host RAM.
    result = lookup_component_detailed("Pinned hugepage host-memory pool")
    assert result.entry is None
    # The demoted candidate is preserved for audit, not silently dropped.
    assert any(c.entry.canonical == "BCC retrieval" and c.weak for c in result.candidates)


def test_weak_alias_model_cannot_claim_artifact_stores():
    # rows 39, 49, 50: an artifact store is not an active skill.
    assert lookup_component("Offline model and package repository") is None
    assert lookup_component("Model-profile lifecycle manager") is None
    assert lookup_component("Immutable model and environment registry") is None


def test_weak_alias_verifier_cannot_claim_cadence_controller():
    # row 29: a controller is not the model it controls.
    assert lookup_component("Draft/verifier cadence controller") is None


def test_weak_alias_compression_cannot_claim_context_service():
    # row 38: context compression is not weight quantization.
    assert lookup_component("Context assembly and compression service") is None


# ---------------------------------------------------------------------------
# Ambiguity refusal and layer-context resolution (sheet row 16).
# ---------------------------------------------------------------------------

def test_prefetch_scheduler_is_ambiguous_without_layer_context():
    result = lookup_component_detailed("Confidence-gated prefetch scheduler")
    assert result.entry is None
    assert result.grade == "AMBIGUOUS"
    canonicals = {c.entry.canonical for c in result.candidates}
    assert {"expert precognition", "scheduler"} <= canonicals


def test_prefetch_scheduler_resolves_with_support_gem_layer():
    entry = lookup_component("Confidence-gated prefetch scheduler", layer="Support gem")
    assert entry is not None and entry.canonical == "expert precognition"


# ---------------------------------------------------------------------------
# Accepted slots must keep resolving (sheet §1.2 accepted rows).
# ---------------------------------------------------------------------------

def test_accepted_slots_still_resolve():
    cases = {
        "Party-aware scheduler": "scheduler",                          # row 3
        "Qwen 3.5 4B MTP draft engine": "draft model",                 # row 4
        "Multi-head draft generator": "draft model",                   # row 5
        "Prefix-sharing KV-cache manager": "cache layer",              # row 8
        "MiniMax M2.5 target verifier": "LLM weights / verifier model",  # row 12
        "GPU BCC decompression kernel": "expert compression / quantization",  # row 20
        "Dynamic VRAM expert cache": "cache layer",                    # row 23
        "Emergency synchronous cache-recall path": "cache layer",      # row 26
        "CUDA-graph capture and replay": "CUDA / PyTorch / drivers",   # row 27
        "Adaptive microbatch scheduler": "scheduler",                  # row 28
        "Lifeboat retrieval service": "auxiliary i9-11900K (Lifeboat)",  # row 36
    }
    for name, canonical in cases.items():
        entry = lookup_component(name)
        assert entry is not None and entry.canonical == canonical, (name, entry)


def test_plural_folding_catches_receipt_collector():
    # row 45: the entry exists and is the correct slot; substring-era miss.
    entry = lookup_component("Benchmark receipt collector")
    assert entry is not None and entry.canonical == "receipts"


# ---------------------------------------------------------------------------
# Exact-lookup and override behavior is unchanged (backward compatibility).
# ---------------------------------------------------------------------------

def test_exact_weak_aliases_still_resolve_bare():
    assert lookup_component("verifier").canonical == "LLM weights / verifier model"
    assert lookup_component("model").canonical == "LLM weights / verifier model"
    assert lookup_component("memory").canonical == "BCC retrieval"
    assert lookup_component("mana").canonical == "Mana flask"


def test_flask_layer_override_unchanged():
    assert lookup_component("auxiliary_i9").layer == "Equipment"
    assert lookup_component("auxiliary_i9", layer="Flask").canonical == "Dying Sun"


def test_decorated_canonical_phrase_still_resolves():
    # The substring fallback's original motivating case still works.
    entry = lookup_component("RTX PRO 6000 target model verified execution")
    assert entry is not None and entry.canonical == "LLM weights / verifier model"


def test_versioned_model_name_resolves_in_active_skill_position():
    # Regression caught by test_na_does_not_degrade_verdict: the spec dialect
    # writes "verifier: Qwen3.5-27B dense". 'qwen' must match the versioned
    # token 'qwen3.5' when the layer corroborates — while staying dead for
    # 'mana'/'manager' and for bare inventory names.
    entry = lookup_component("Qwen3.5-27B dense", layer="Active skill")
    assert entry is not None and entry.canonical == "LLM weights / verifier model"
    # Bare lookup of the same name stays unresolved: weak alias, no layer.
    assert lookup_component("Qwen3.5-27B dense") is None


# ---------------------------------------------------------------------------
# UNKNOWN_AURA: the governance-law escape recorded in sheet §3.2.
# ---------------------------------------------------------------------------

def _flags_for(build: GemBuild) -> list[dict]:
    return run_failure_family_checks(build, translate_build(build), {})


def test_unknown_auras_are_flagged():
    build = GemBuild(active_skill="Cyclone", auras=("Haste", "Precision", "Clarity"))
    flags = _flags_for(build)
    unknown = [f for f in flags if f["code"] == "UNKNOWN_AURA"]
    assert {f["trigger"] for f in unknown} == {"Haste", "Precision", "Clarity"}


def test_known_scoped_aura_is_not_flagged_unknown():
    # Negative control: the check must be able to stay silent.
    build = GemBuild(active_skill="Cyclone", auras=("TokenRouter",))
    flags = _flags_for(build)
    assert not [f for f in flags if f["code"] == "UNKNOWN_AURA"]


def test_known_unscoped_aura_still_flagged_unscoped_not_unknown():
    build = GemBuild(active_skill="Cyclone", auras=("Hatred",))
    flags = _flags_for(build)
    assert [f for f in flags if f["code"] == "UNSCOPED_AURA" and f["trigger"] == "Hatred"]
    assert not [f for f in flags if f["code"] == "UNKNOWN_AURA"]
