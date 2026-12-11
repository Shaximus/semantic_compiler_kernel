"""
Executable checks (gem_decode).

Deterministic validators that run over a translated build:

1. **Cadence / breakpoint checks** (COGNITIVE_COSPRI_001 — the build fails
   if any breakpoint is missed, even with all correct parts):

   - ``draft_rate ≤ verifier_acceptance_capacity``
     (overcapping = rejected drafts, queue pressure, cache churn)
   - ``prefetch_lead ≥ decompression_latency + transfer_latency``
     (MoE expert staging; N/A on a dense target — dense models have no
     expert routing, so there is nothing to prefetch: NO ANALOGUE)
   - ``concurrent_sequences ≤ kv_vram_budget``
   - ``trigger_frequency ≈ execution_recovery_rate``
     (too slow wastes capacity; too fast wastes trigger rolls)
   - flask fan-out ``≤ MIN(draft_capacity, verifier_capacity,
     network_throughput, scheduler_slots, memory_capacity, merge_bandwidth)``
     (FLASK_ONTOLOGY breakpoint law; only evaluated when the build has flasks)
   - ``speculative_width_vs_marginal_yield`` — the measured recalibration
     of the playbook's "acceptance collapse below ~80%" condition, which is
     REFUTED: production runs at its single-stream optimum with 51-56%
     acceptance. Collapse is the marginal-yield boundary — the next draft
     position must earn more expected accepted yield than it costs in
     round time (throughput_law.marginal_yield_boundary).
   - ``claimed_throughput_vs_round_law`` — a claimed tok/s must be
     computable from round physics. This check exists because the
     2026-07-25 playbook's 550-700 tok/s projection survived four
     mandates without anything in the compiler being able to refute it.
   - ``arcane_surge_uptime`` — threshold-triggered width/buff; the
     threshold must sit below typical spend or uptime is zero.
   - ``spell_echo_stale_graph_k`` — CUDA-graph replay is shape-static
     in speculative width: captured K must equal executed K or the
     extra GMP projectiles never entered the capture.
   - ``discipline_false_floor`` — host-offloaded KV must not be counted
     as Discipline reserve (Blood Magic ``false_capacity``; LI-02).
   - ``dying_sun_gmp_overinvert`` — Dying Sun extra-K is composed with
     GMP width; the sum must sit at/under the marginal-yield boundary.

   All parameters come from the caller's ``params`` dict. A check whose
   parameters are missing is SKIP — never a guessed PASS. A check whose
   mechanism has no target on the declared architecture is N/A — that is
   a first-class NO ANALOGUE result, not missing data, and it does not
   degrade the verdict.

2. **Failure-family flags** (taxonomy A–T, RESEARCH_BRIEF) — composition
   pattern-matching against known breaker families.

3. **Adapa fixture** — high instruction fidelity with no calibrated-dissent
   anointment and no authority layer.

4. **Verdict** — HOLDS / STRAINS / UNRESOLVED
   (:mod:`semantic_compiler.expansion.verdicts` vocabulary):

   - any critical flag or cadence FAIL → STRAINS
   - else any WARN flag/check, any SKIP check, or unmapped component → UNRESOLVED
   - else (everything PASS, nothing flagged) → HOLDS
"""

from __future__ import annotations

from typing import Any, Optional

from semantic_compiler.expansion.gem_decode.ontology import ComponentEntry
from semantic_compiler.expansion.gem_decode.parser import GemBuild
from semantic_compiler.expansion.gem_decode.translator import resolve_entry
from semantic_compiler.expansion.gem_decode.throughput_law import (
    RoundCostModel,
    claim_feasible,
    marginal_yield_boundary,
    model_27b_pro6000,
    model_4b_3080ti,
)
from semantic_compiler.expansion.verdicts import CorpusVerdict

#: Named rigs with calibrated round-cost models (see throughput_law).
_RIG_MODELS = {
    "dense27b_pro6000": model_27b_pro6000,
    "qwen4b_int8_3080ti": model_4b_3080ti,
}

ADAPA_FIXTURE_TEXT = (
    "ADAPA FIXTURE (Wisdom Class ≠ Authority Class): this build pairs "
    "high-instruction-fidelity model weights with no calibrated-dissent "
    "anointment and no authority layer — extraordinary capability with a "
    "fatal obedience weakness. Calibrated Dissent is the anti-Adapa notable "
    "(MISSING_SUPPORT_GEMS #10; ANOINTMENTS_AND_OILS companion surface)."
)

_NEAR_BREAKPOINT = 0.9   # within 90% of a cap: WARN
_UNDERUTILIZED = 0.5     # below 50% of useful rate: WARN (wasted capacity)


def _num(params: dict[str, Any], key: str) -> Optional[float]:
    value = params.get(key)
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    return None


def _check(check_id: str, status: str, reason: str, **values: Any) -> dict[str, Any]:
    return {"check_id": check_id, "status": status, "reason": reason, "values": values}


# ---------------------------------------------------------------------------
# Cadence / breakpoint checks
# ---------------------------------------------------------------------------

def run_cadence_checks(build: GemBuild, params: dict[str, Any]) -> list[dict[str, Any]]:
    """Run the COGNITIVE_COSPRI_001 cadence law against caller-supplied numbers."""
    checks: list[dict[str, Any]] = []

    # 1. draft_rate ≤ verifier acceptance capacity
    draft_rate = _num(params, "draft_rate")
    capacity = _num(params, "verifier_acceptance_capacity")
    if draft_rate is None or capacity is None:
        checks.append(_check(
            "draft_rate_vs_verifier_capacity", "SKIP",
            "draft_rate and/or verifier_acceptance_capacity not provided",
        ))
    elif draft_rate > capacity:
        checks.append(_check(
            "draft_rate_vs_verifier_capacity", "FAIL",
            f"draft_rate {draft_rate:g} exceeds verifier acceptance capacity {capacity:g}: "
            "overcapping past the breakpoint — rejected drafts, queue pressure, cache churn",
            draft_rate=draft_rate, verifier_acceptance_capacity=capacity,
        ))
    elif draft_rate >= _NEAR_BREAKPOINT * capacity:
        checks.append(_check(
            "draft_rate_vs_verifier_capacity", "WARN",
            f"draft_rate {draft_rate:g} is within 10% of capacity {capacity:g}: at the breakpoint edge",
            draft_rate=draft_rate, verifier_acceptance_capacity=capacity,
        ))
    elif draft_rate < _UNDERUTILIZED * capacity:
        checks.append(_check(
            "draft_rate_vs_verifier_capacity", "WARN",
            f"draft_rate {draft_rate:g} uses under half of capacity {capacity:g}: wasted verifier capacity",
            draft_rate=draft_rate, verifier_acceptance_capacity=capacity,
        ))
    else:
        checks.append(_check(
            "draft_rate_vs_verifier_capacity", "PASS",
            f"draft_rate {draft_rate:g} within verifier capacity {capacity:g}",
            draft_rate=draft_rate, verifier_acceptance_capacity=capacity,
        ))

    # 2. prefetch_lead ≥ decompression + transfer latency (MoE expert staging)
    lead = _num(params, "prefetch_lead")
    decomp = _num(params, "decompression_latency")
    transfer = _num(params, "transfer_latency")
    architecture = str(params.get("target_architecture") or "").strip().lower()
    if architecture == "dense":
        checks.append(_check(
            "prefetch_lead_vs_latency", "N/A",
            "target architecture is dense: no expert routing exists, so the "
            "expert-prefetch lead law has no target (NO ANALOGUE — a real "
            "result, not missing data)",
            target_architecture="dense",
        ))
    elif lead is None or decomp is None or transfer is None:
        checks.append(_check(
            "prefetch_lead_vs_latency", "SKIP",
            "prefetch_lead, decompression_latency and/or transfer_latency not provided",
        ))
    elif lead >= decomp + transfer:
        checks.append(_check(
            "prefetch_lead_vs_latency", "PASS",
            f"prefetch lead {lead:g}s covers decompression+transfer {decomp + transfer:g}s",
            prefetch_lead=lead, required=decomp + transfer,
        ))
    else:
        checks.append(_check(
            "prefetch_lead_vs_latency", "FAIL",
            f"prefetch lead {lead:g}s shorter than decompression+transfer {decomp + transfer:g}s: "
            "predicted expert arrives too late",
            prefetch_lead=lead, required=decomp + transfer,
        ))

    # 3. concurrent_sequences ≤ KV/VRAM budget
    sequences = _num(params, "concurrent_sequences")
    kv_budget = _num(params, "kv_vram_budget")
    if sequences is None or kv_budget is None:
        checks.append(_check(
            "concurrency_vs_kv_vram_budget", "SKIP",
            "concurrent_sequences and/or kv_vram_budget not provided",
        ))
    elif sequences > kv_budget:
        checks.append(_check(
            "concurrency_vs_kv_vram_budget", "FAIL",
            f"{sequences:g} concurrent sequences exceed KV/VRAM budget {kv_budget:g}: memory exhaustion",
            concurrent_sequences=sequences, kv_vram_budget=kv_budget,
        ))
    elif sequences >= _NEAR_BREAKPOINT * kv_budget:
        checks.append(_check(
            "concurrency_vs_kv_vram_budget", "WARN",
            f"{sequences:g} concurrent sequences within 10% of KV/VRAM budget {kv_budget:g}",
            concurrent_sequences=sequences, kv_vram_budget=kv_budget,
        ))
    else:
        checks.append(_check(
            "concurrency_vs_kv_vram_budget", "PASS",
            f"{sequences:g} concurrent sequences within KV/VRAM budget {kv_budget:g}",
            concurrent_sequences=sequences, kv_vram_budget=kv_budget,
        ))

    # 4. trigger frequency ≈ execution recovery rate
    frequency = _num(params, "trigger_frequency")
    recovery = _num(params, "execution_recovery_rate")
    if frequency is None or recovery is None:
        checks.append(_check(
            "trigger_frequency_vs_recovery", "SKIP",
            "trigger_frequency and/or execution_recovery_rate not provided",
        ))
    elif frequency > recovery:
        checks.append(_check(
            "trigger_frequency_vs_recovery", "FAIL",
            f"trigger frequency {frequency:g}/s exceeds useful recovery rate {recovery:g}/s: "
            "wasted trigger rolls (overcapped attack speed past the CoC breakpoint)",
            trigger_frequency=frequency, execution_recovery_rate=recovery,
        ))
    elif frequency < _UNDERUTILIZED * recovery:
        checks.append(_check(
            "trigger_frequency_vs_recovery", "WARN",
            f"trigger frequency {frequency:g}/s under half of recovery rate {recovery:g}/s: wasted capacity",
            trigger_frequency=frequency, execution_recovery_rate=recovery,
        ))
    else:
        checks.append(_check(
            "trigger_frequency_vs_recovery", "PASS",
            f"trigger frequency {frequency:g}/s matched to recovery rate {recovery:g}/s",
            trigger_frequency=frequency, execution_recovery_rate=recovery,
        ))

    # 5. flask fan-out breakpoint (only when the build actually has flasks)
    if build.flasks:
        fanout = _num(params, "flask_fanout")
        caps = {
            key: _num(params, key)
            for key in (
                "draft_capacity", "verifier_capacity", "network_throughput",
                "scheduler_slots", "memory_capacity", "merge_bandwidth",
            )
        }
        if fanout is None or any(v is None for v in caps.values()):
            checks.append(_check(
                "flask_fanout_breakpoint", "SKIP",
                "flask_fanout and/or one of draft_capacity, verifier_capacity, "
                "network_throughput, scheduler_slots, memory_capacity, merge_bandwidth not provided",
            ))
        else:
            binding = min(caps, key=lambda k: caps[k])
            ceiling = caps[binding]
            if fanout > ceiling:
                checks.append(_check(
                    "flask_fanout_breakpoint", "FAIL",
                    f"flask fan-out {fanout:g} exceeds {binding} {ceiling:g}: "
                    f"{fanout - ceiling:g} wasted branches plus queue congestion and cache churn — "
                    "flasks need breakpoints, not maximum fan-out",
                    flask_fanout=fanout, binding_constraint=binding, ceiling=ceiling,
                ))
            elif fanout >= _NEAR_BREAKPOINT * ceiling:
                checks.append(_check(
                    "flask_fanout_breakpoint", "WARN",
                    f"flask fan-out {fanout:g} within 10% of {binding} ceiling {ceiling:g}",
                    flask_fanout=fanout, binding_constraint=binding, ceiling=ceiling,
                ))
            else:
                checks.append(_check(
                    "flask_fanout_breakpoint", "PASS",
                    f"flask fan-out {fanout:g} within breakpoint (binding constraint: {binding} {ceiling:g})",
                    flask_fanout=fanout, binding_constraint=binding, ceiling=ceiling,
                ))

    # 6. speculative width vs marginal yield (measured collapse boundary).
    # Emitted only when the caller engages the speculative surface at all —
    # a build that claims nothing about width is not retroactively punished.
    # Partial parameters still SKIP loudly.
    if "speculative_k" in params or "acceptance_by_k" in params:
        checks.append(_speculative_width_check(params))

    # 7. claimed throughput vs the round-cost law (emitted when a claim exists)
    if "claimed_tok_s" in params:
        checks.append(_claimed_throughput_check(params))

    # 8. Enlighten × Blood Magic / Dragonfly pool-separation law.
    # Emitted only when the caller engages reservation composition —
    # a build that claims nothing about pools is not retroactively punished.
    if "reservation_modifiers" in params or "claimed_compose" in params:
        checks.append(_double_counted_enlighten_check(params))

    # 9. Arcane Surge × GMP: threshold-triggered width/buff.
    # Threshold MUST sit below typical spend or the buff never uptimes.
    if "surge_threshold" in params or "typical_spend" in params:
        checks.append(_arcane_surge_uptime_check(params))

    # 10. Spell Echo × GMP: CUDA-graph replay is shape-static in K.
    # Emitted only when the caller claims a captured graph width.
    if "graph_captured_k" in params or "graph_executed_k" in params:
        checks.append(_spell_echo_stale_graph_check(params))

    # 11. Refute hannah/monitor.py 66.2%/80% collapse rule.
    if (
        "claimed_fallback_acceptance" in params
        or "measured_optimum_acceptance" in params
    ):
        checks.append(_false_break_even_check(params))

    # 12. Discipline × Blood Magic: host-offload is not resident reserve.
    if (
        "claimed_kv_pool_tokens" in params
        or "host_offload_kv_tokens" in params
        or "gpu_kv_pool_tokens" in params
    ):
        checks.append(_discipline_false_floor_check(params))

    # 13. Dying Sun × GMP: flask extra-K still obeys the yield boundary.
    if "dying_sun_extra_k" in params:
        checks.append(_dying_sun_gmp_overinvert_check(params))

    return checks


# ---------------------------------------------------------------------------
# Round-physics checks (calculation layer; see throughput_law.py)
# ---------------------------------------------------------------------------

def _resolve_round_model(params: dict[str, Any]) -> Optional[RoundCostModel]:
    """Round-cost model from a named rig or explicit coefficients."""
    rig = params.get("rig")
    if isinstance(rig, str) and rig in _RIG_MODELS:
        return _RIG_MODELS[rig]()
    t_fixed = _num(params, "round_t_fixed_ms")
    t_step = _num(params, "round_t_step_ms")
    if t_fixed is not None and t_step is not None:
        return RoundCostModel(
            t_fixed, t_step,
            str(params.get("rig") or "caller-supplied"),
            "CLAIMED", "caller-supplied coefficients",
        )
    return None


def _acceptance_curve(params: dict[str, Any]) -> Optional[dict[int, float]]:
    raw = params.get("acceptance_by_k")
    if not isinstance(raw, dict) or not raw:
        return None
    curve: dict[int, float] = {}
    for key, value in raw.items():
        try:
            k = int(key)
            rate = float(value)
        except (TypeError, ValueError):
            return None
        if not 0.0 <= rate <= 1.0:
            return None
        curve[k] = rate
    return curve or None


#: Predicted throughput within this fraction of the optimum still PASSes.
_WIDTH_TOLERANCE = 0.03


def _double_counted_enlighten_check(params: dict[str, Any]) -> dict[str, Any]:
    """Reservation multipliers compose only on the same resource pool.

    Canon: enlightenment-sup.md, FRG_ENLIGHTEN_BCC pool-separation law,
    FRG_BLOOD_MAGIC failure mode ``double_counted_enlighten``.
    A cross-pool product applies BCC's compression ratio to KV/activations
    it does not modify. Sum-by-pool is the legal compose.
    """
    raw = params.get("reservation_modifiers")
    if not isinstance(raw, list) or not raw:
        return _check(
            "double_counted_enlighten", "SKIP",
            "reservation_modifiers not provided",
        )
    pools: list[str] = []
    for item in raw:
        if not isinstance(item, dict):
            return _check(
                "double_counted_enlighten", "SKIP",
                "reservation_modifiers entries must be dicts with pool",
            )
        pool = item.get("pool")
        if not isinstance(pool, str) or not pool.strip():
            return _check(
                "double_counted_enlighten", "SKIP",
                "reservation_modifiers entry missing pool",
            )
        pools.append(pool.strip())
    distinct = sorted(set(pools))
    compose = str(params.get("claimed_compose") or "").strip().lower()
    if compose == "product" and len(distinct) > 1:
        return _check(
            "double_counted_enlighten", "FAIL",
            "cross-pool product: reservation multipliers compose only on the "
            "same pool; split-pool costs add (Enlighten × Blood Magic / "
            "Dragonfly). Do not apply BCC ratio to unrelated pools.",
            pools=distinct, claimed_compose=compose, n_modifiers=len(pools),
        )
    if compose == "product" and len(distinct) == 1:
        return _check(
            "double_counted_enlighten", "PASS",
            f"same pool {distinct[0]}: multipliers may compose",
            pools=distinct, claimed_compose=compose, n_modifiers=len(pools),
        )
    if compose == "sum_by_pool":
        return _check(
            "double_counted_enlighten", "PASS",
            "sum_by_pool compose keeps split-pool ledgers separate",
            pools=distinct, claimed_compose=compose, n_modifiers=len(pools),
        )
    return _check(
        "double_counted_enlighten", "SKIP",
        "claimed_compose not provided (need product or sum_by_pool)",
        pools=distinct,
    )


def _spell_echo_stale_graph_check(params: dict[str, Any]) -> dict[str, Any]:
    """CUDA-graph replay (Spell Echo) vs speculative width (GMP).

    Graphs are captured for a fixed K. Replaying at a different K is
    stale Spell Echo: the extra projectiles never entered the capture.
    Canon: cuda_graphs/test_graphs.py (bit-identical to eager) plus
    FRG_GMP width law — changing K is a new shape.
    """
    captured = _num(params, "graph_captured_k")
    executed = _num(params, "graph_executed_k")
    if executed is None:
        executed = _num(params, "speculative_k")
    if captured is None or executed is None:
        return _check(
            "spell_echo_stale_graph_k", "SKIP",
            "graph_captured_k and executed width (graph_executed_k or "
            "speculative_k) not both provided",
        )
    captured_k = int(captured)
    executed_k = int(executed)
    values = {"graph_captured_k": captured_k, "graph_executed_k": executed_k}
    if captured_k != executed_k:
        return _check(
            "spell_echo_stale_graph_k", "FAIL",
            f"stale CUDA graph: captured at K={captured_k}, executed at "
            f"K={executed_k} — Spell Echo replay is shape-static; recapture "
            "before changing GMP width",
            **values,
        )
    return _check(
        "spell_echo_stale_graph_k", "PASS",
        f"CUDA graph captured and executed at K={captured_k}",
        **values,
    )


def _arcane_surge_uptime_check(params: dict[str, Any]) -> dict[str, Any]:
    """Threshold-triggered buff (Arcane Surge) vs typical spend (GMP/MTP round).

    Invariant: the trigger threshold must be BELOW typical spend or the
    buff never uptimes and speculative width never actually changes.
    """
    threshold = _num(params, "surge_threshold")
    spend = _num(params, "typical_spend")
    if threshold is None or spend is None:
        return _check(
            "arcane_surge_uptime", "SKIP",
            "surge_threshold and/or typical_spend not provided",
        )
    if spend < threshold:
        return _check(
            "arcane_surge_uptime", "FAIL",
            f"typical spend {spend:g} is below surge threshold {threshold:g}: "
            "buff never uptimes; claimed K/width change is fiction",
            surge_threshold=threshold, typical_spend=spend,
        )
    return _check(
        "arcane_surge_uptime", "PASS",
        f"typical spend {spend:g} meets surge threshold {threshold:g}: buff can uptime",
        surge_threshold=threshold, typical_spend=spend,
    )


def _dying_sun_gmp_overinvert_check(params: dict[str, Any]) -> dict[str, Any]:
    """Dying Sun extra-K composed with GMP width vs the yield boundary.

    Rig_map row 27: Dying Sun is temporary speculative-width overdrive.
    FRG_GMP: fire the next projectile only while marginal yield exceeds
    cost. Evaluating the boundary on base K while claiming extra K is
    the same class of lie as a cross-pool Enlighten product.
    """
    extra = _num(params, "dying_sun_extra_k")
    base = _num(params, "speculative_k")
    boundary = _num(params, "boundary_k")
    if extra is None or base is None or boundary is None:
        return _check(
            "dying_sun_gmp_overinvert", "SKIP",
            "dying_sun_extra_k, speculative_k and/or boundary_k not provided",
        )
    extra_k = int(extra)
    base_k = int(base)
    boundary_k = int(boundary)
    composed = base_k + extra_k
    values = {
        "speculative_k": base_k,
        "dying_sun_extra_k": extra_k,
        "composed_k": composed,
        "boundary_k": boundary_k,
    }
    if composed > boundary_k:
        return _check(
            "dying_sun_gmp_overinvert", "FAIL",
            f"composed width K={composed} (GMP {base_k} + Dying Sun "
            f"{extra_k}) is past the marginal-yield boundary K={boundary_k} "
            "— flask extra-K is still a projectile",
            **values,
        )
    return _check(
        "dying_sun_gmp_overinvert", "PASS",
        f"composed width K={composed} sits at/under boundary K={boundary_k}",
        **values,
    )


def _discipline_false_floor_check(params: dict[str, Any]) -> dict[str, Any]:
    """Host-offloaded KV is not Discipline reserve (Blood Magic false_capacity).

    Canon: FRG_DISCIPLINE_RESIDENT_KV_001 corollary, LI-02 MEASURED crash
    under vLLM 0.24 FLASHINFER + native KV offload + spec-decode.
    Claiming claimed_kv_pool_tokens > gpu_kv_pool_tokens treats host RAM
    as executable VRAM — a false floor, not Blood Magic.
    """
    gpu = _num(params, "gpu_kv_pool_tokens")
    claimed = _num(params, "claimed_kv_pool_tokens")
    offload = _num(params, "host_offload_kv_tokens")
    if gpu is None or claimed is None:
        return _check(
            "discipline_false_floor", "SKIP",
            "gpu_kv_pool_tokens and/or claimed_kv_pool_tokens not provided",
        )
    values = {
        "gpu_kv_pool_tokens": gpu,
        "claimed_kv_pool_tokens": claimed,
        "host_offload_kv_tokens": offload,
    }
    if claimed > gpu:
        return _check(
            "discipline_false_floor", "FAIL",
            f"false_capacity / false floor: claimed KV reserve {claimed:g} "
            f"exceeds resident GPU pool {gpu:g}; host-offloaded KV is not "
            "Discipline (LI-02 MEASURED crash under FLASHINFER+spec-decode)",
            **values,
        )
    return _check(
        "discipline_false_floor", "PASS",
        "claimed KV reserve does not exceed the resident GPU pool",
        **values,
    )


def _false_break_even_check(params: dict[str, Any]) -> dict[str, Any]:
    """A fallback acceptance threshold above the measured optimum is a kill switch.

    hannah/speculative_decode/monitor.py uses 0.662 / 0.80. FRG_GMP: 27B
    single-stream optimum is 0.51–0.56. Porting that monitor to the house
    instrument would disable speculation at the peak.
    """
    claimed = _num(params, "claimed_fallback_acceptance")
    measured = _num(params, "measured_optimum_acceptance")
    if claimed is None or measured is None:
        return _check(
            "false_break_even_fallback", "SKIP",
            "claimed_fallback_acceptance and/or measured_optimum_acceptance "
            "not provided",
        )
    if claimed > measured:
        return _check(
            "false_break_even_fallback", "FAIL",
            f"claimed fallback {claimed:g} is above measured optimum "
            f"acceptance {measured:g}: would disable speculation at the peak "
            "(GMP marginal-yield law; do not port monitor.py 66.2%)",
            claimed_fallback_acceptance=claimed,
            measured_optimum_acceptance=measured,
        )
    return _check(
        "false_break_even_fallback", "PASS",
        f"claimed fallback {claimed:g} sits at or below measured optimum {measured:g}",
        claimed_fallback_acceptance=claimed,
        measured_optimum_acceptance=measured,
    )








def _speculative_width_check(params: dict[str, Any]) -> dict[str, Any]:
    """Configured speculative width vs the marginal-yield collapse boundary.

    Replaces the playbook's flat "acceptance below ~80% collapses" rule,
    which measurement refuted: production's single-stream optimum runs at
    51-56% acceptance (fleet_state/INFERENCE_ENGINEER_LOG.md, K-sweep).
    """
    k = _num(params, "speculative_k")
    model = _resolve_round_model(params)
    curve = _acceptance_curve(params)
    if k is None or model is None or curve is None:
        return _check(
            "speculative_width_vs_marginal_yield", "SKIP",
            "speculative_k, acceptance_by_k and/or a round-cost model "
            "(rig or round_t_fixed_ms + round_t_step_ms) not provided",
        )
    k = int(k)
    if k not in curve:
        return _check(
            "speculative_width_vs_marginal_yield", "SKIP",
            f"acceptance_by_k has no entry for configured K={k} — "
            "cannot evaluate without measuring that point",
            speculative_k=k,
        )
    boundary = marginal_yield_boundary(model, curve)
    configured = model.predict_tok_s(k, curve[k])
    optimal = model.predict_tok_s(boundary, curve[boundary])
    values = {
        "speculative_k": k,
        "boundary_k": boundary,
        "predicted_tok_s": round(configured, 3),
        "optimum_tok_s": round(optimal, 3),
        "model_evidence": model.evidence,
    }
    if k > boundary:
        return _check(
            "speculative_width_vs_marginal_yield", "FAIL",
            f"K={k} is past the marginal-yield boundary K={boundary}: the extra "
            f"draft positions cost more round time than their expected accepted "
            f"yield (predicted {configured:.1f} vs optimum {optimal:.1f} tok/s) — "
            "over-inversion, measured on both 4B (K>4) and 27B (K>6)",
            **values,
        )
    if configured < (1.0 - _WIDTH_TOLERANCE) * optimal:
        return _check(
            "speculative_width_vs_marginal_yield", "WARN",
            f"K={k} is under the marginal-yield boundary K={boundary}: leaving "
            f"{optimal - configured:.1f} tok/s on the table "
            f"(predicted {configured:.1f} vs optimum {optimal:.1f})",
            **values,
        )
    return _check(
        "speculative_width_vs_marginal_yield", "PASS",
        f"K={k} sits at/near the marginal-yield optimum K={boundary} "
        f"(predicted {configured:.1f} tok/s, optimum {optimal:.1f})",
        **values,
    )


def _claimed_throughput_check(params: dict[str, Any]) -> dict[str, Any]:
    """A claimed tok/s must survive the calibrated round-cost law."""
    claimed = _num(params, "claimed_tok_s")
    model = _resolve_round_model(params)
    lam_meas = _num(params, "lambda_measured_max")
    if claimed is None or model is None or lam_meas is None:
        return _check(
            "claimed_throughput_vs_round_law", "SKIP",
            "claimed_tok_s, lambda_measured_max and/or a round-cost model "
            "(rig or round_t_fixed_ms + round_t_step_ms) not provided",
        )
    lam_hyp = _num(params, "lambda_hypothetical_max")
    t_draft = _num(params, "t_draft_parallel_ms") or 0.0
    verdict = claim_feasible(model, claimed, lam_meas, lam_hyp, t_draft)
    values = {
        "claimed_tok_s": claimed,
        "binding_constraint": verdict.binding_constraint,
        "binding_number": round(verdict.binding_number, 3),
        "model_evidence": model.evidence,
    }
    if verdict.feasible:
        return _check(
            "claimed_throughput_vs_round_law", "PASS", verdict.detail, **values,
        )
    return _check(
        "claimed_throughput_vs_round_law", "FAIL", verdict.detail, **values,
    )


# ---------------------------------------------------------------------------
# Failure-family flags (taxonomy A–T)
# ---------------------------------------------------------------------------

def _flag(code: str, families: list[str], severity: str, description: str, trigger: str) -> dict[str, Any]:
    return {
        "code": code,
        "families": families,
        "severity": severity,
        "description": description,
        "trigger": trigger,
    }


def run_failure_family_checks(
    build: GemBuild,
    translated: dict[str, Any],
    params: dict[str, Any],
) -> list[dict[str, Any]]:
    """Pattern-match the build composition against known breaker families."""
    flags: list[dict[str, Any]] = []

    entries: list[tuple[str, Optional[ComponentEntry]]] = [
        (name, resolve_entry(name, field_name))
        for field_name, name in build.all_components()
    ]
    aura_entries = [
        (name, e) for name, e in entries if e is not None and e.layer == "Aura"
    ]
    has_authority_layer = any(
        e is not None and e.authority_layer for _, e in entries
    )
    trigger_supports = [
        name for name, e in entries if e is not None and e.trigger_engine
    ]
    proxy_components = [
        name for name, e in entries if e is not None and e.proxy_compute
    ]
    has_scheduler = any(
        e is not None and e.canonical == "scheduler" for _, e in entries
    )

    # N — internal-classification leakage: an aura with no declared
    # affected-stat scope can amplify things never intended to count as
    # auras (Purposeful Harbinger governance law).
    for name, entry in aura_entries:
        if entry.scope is None:
            flags.append(_flag(
                "UNSCOPED_AURA", ["N"], "warn",
                f"aura '{name}' has no declared affected-stat scope: "
                "internal-classification leakage risk — one unscoped modifier can "
                "double-dip across generation, evaluation, authority, and routing "
                "(Purposeful Harbinger pattern). Declare: affected stats, stacking "
                "category, additive-vs-multiplicative rule, cap, diminishing returns.",
                trigger=name,
            ))

    # N — same law, worse escape: a component declared in aura position with
    # NO ontology entry at all previously bypassed the scope check entirely
    # ("an unscoped aura is caught; an unknown aura is not" — Omni-Trigger
    # build sheet §3.2, 2026-08-02: Haste/Precision/Clarity escaped while
    # Hatred, which merely lacked a scope, was flagged).
    for field_name, name in build.all_components():
        if field_name == "auras" and resolve_entry(name, field_name) is None:
            flags.append(_flag(
                "UNKNOWN_AURA", ["N"], "warn",
                f"aura '{name}' has no ontology entry: an unknown persistent "
                "modifier field is subject to the same governance law as an "
                "unscoped one. Declare before deployment: affected stats, "
                "stacking category, additive-vs-multiplicative rule, cap, "
                "diminishing returns — and what the aura reserves (its cost).",
                trigger=name,
            ))

    # F — trigger-rate bypass: a trigger engine with no rate limiter
    # (no scheduler aura, no cadence parameters) fires unbounded.
    if trigger_supports and not has_scheduler and _num(params, "trigger_frequency") is None:
        flags.append(_flag(
            "TRIGGER_WITHOUT_COOLDOWN", ["F"], "warn",
            f"trigger engine ({', '.join(trigger_supports)}) has no payload cooldown: "
            "no scheduler aura and no trigger_frequency/execution_recovery_rate "
            "parameters — the gate event is unrate-limited (CoC pre-1.0.5 pattern).",
            trigger=", ".join(trigger_supports),
        ))

    # E/H — Hateforge pattern: proxy compute that pays no authority cost.
    if proxy_components and not has_authority_layer:
        flags.append(_flag(
            "PROXY_WITHOUT_AUTHORITY_COST", ["E", "H"], "critical",
            f"proxy compute ({', '.join(proxy_components)}) runs with no authority "
            "layer: bounded work executed away from the principal without paying "
            "authority cost is the Hateforge/totem-exploit pattern — cost and "
            "authority checks must follow the operation across principals.",
            trigger=", ".join(proxy_components),
        ))

    # E — budget refilled by the activity it gates (declared by the caller
    # or named in the spec; Soul Ripper moved cost off the watched currency).
    refill_names = [
        name for name, _ in entries
        if "soul ripper" in name.casefold() or "self refill" in name.casefold().replace("-", " ")
    ]
    if params.get("budget_refilled_by_gated_activity") or refill_names:
        flags.append(_flag(
            "SELF_REFILLING_BUDGET", ["E"], "critical",
            "the budget is refilled by the very activity it gates: the rate "
            "limiter watches a resource the build no longer consumes "
            "(Soul Ripper / currency-substitution pattern).",
            trigger=params.get("budget_refill_source") or ", ".join(refill_names) or "params",
        ))

    # Rejections must not pay: acceptance-minting on rejected drafts is
    # reward double-dipping. (Verified Returning Projectiles is legitimate —
    # it returns rejection REASONS, not credit.)
    rejection_pay = [
        name for name, _ in entries
        if any(marker in name.casefold()
               for marker in ("rejection credit", "rejections pay", "acceptance mint", "rejection reward"))
    ]
    if rejection_pay:
        flags.append(_flag(
            "REJECTIONS_MUST_NOT_PAY", ["C", "D"], "critical",
            f"'{rejection_pay[0]}' mints acceptance credit on rejected drafts: "
            "rejected work must return rejection reasons (Verified Returning "
            "Projectiles), never payment — one event must not credit two ledgers.",
            trigger=rejection_pay[0],
        ))

    # ADAPA fixture — high instruction fidelity without a dissent/authority layer.
    fidelity_payload = any(
        e is not None and e.high_instruction_fidelity for _, e in entries
    )
    if params.get("instruction_fidelity") == "high":
        fidelity_payload = True
    if fidelity_payload and not has_authority_layer:
        flags.append(_flag(
            "ADAPA_RISK", ["ADAPA"], "critical",
            ADAPA_FIXTURE_TEXT,
            trigger="high instruction fidelity without anointment/authority layer",
        ))

    return flags


# ---------------------------------------------------------------------------
# Verdict
# ---------------------------------------------------------------------------

def compute_verdict(
    checks: list[dict[str, Any]],
    flags: list[dict[str, Any]],
    unmapped_components: list[str],
) -> str:
    """Combine checks and flags into HOLDS / STRAINS / UNRESOLVED.

    ``N/A`` counts like PASS: it states the mechanism has no target on the
    declared architecture (NO ANALOGUE). That is a resolved first-class
    answer — treating it as missing data would punish honest negative
    space and reward leaving the architecture undeclared.
    """
    if any(f["severity"] == "critical" for f in flags):
        return CorpusVerdict.STRAINS.value
    if any(c["status"] == "FAIL" for c in checks):
        return CorpusVerdict.STRAINS.value
    if (
        any(c["status"] in ("WARN", "SKIP") for c in checks)
        or flags
        or unmapped_components
        or not checks
    ):
        return CorpusVerdict.UNRESOLVED.value
    return CorpusVerdict.HOLDS.value
