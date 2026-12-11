"""
Dense-27B rig isomorphism map — every playbook gem, verdicted and receipted.

This module is the executable completion of the omni-trigger playbook's
gem table (/home/shax/Downloads/omni-trigger-aurabot.md §3, 2026-07-25)
against the production rig as it actually measures:

    Qwen3.5-27B DENSE hybrid-GDN (NOT MoE), vLLM 0.24.0, online fp8,
    TRITON_ATTN resident KV, MTP K=6, RTX PRO 6000 Blackwell (sm_120);
    sidecar Qwen3.5-4B(-INT8) on RTX 3080 Ti (sm_86).
    Production single-stream: 126-134 tok/s MEASURED (not the playbook's 82).

Sources: docs/founder_reference_gems/TRIAGE_DENSE_27B_20260802.md (the
working triage this module makes executable), fleet_state/
INFERENCE_ENGINEER_LOG.md (receipts), expansion/gem_decode/measured.py
(numbers), expansion/gem_decode/throughput_law.py (calculators).

Design rule (founder mandate, fifth attempt): a NO ANALOGUE entry is a
first-class result. The thesis under test is that a principle compressed
in one domain decompresses correctly into another; where it does NOT,
this map says so, says why, and cites the measurement. An isomorphism
map with no negative space is not a map — it is marketing.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, unique
from typing import Optional


@unique
class RigVerdict(Enum):
    """Verdict vocabulary for one gem mapping on one concrete rig."""

    ACTIVE = "ACTIVE"                # shipped and running in production
    TESTED = "TESTED"                # a measured number exists
    QUEUED = "QUEUED"                # cheap safe experiment defined, not yet run
    WINDOW = "WINDOW"                # needs a production/27B downtime window
    RESEARCH = "RESEARCH"            # no cheap experiment exists yet
    REJECTED = "REJECTED"            # measured against — killing number recorded
    MERGED = "MERGED"                # same lever as another row (see notes)
    NO_ANALOGUE = "NO_ANALOGUE"      # the mechanism has no target on this rig


#: Why a NO_ANALOGUE verdict holds. Categories, not prose, so tests can
#: assert every negative entry is actually explained.
NO_ANALOGUE_REASONS = {
    "moe_only": "dense model — no expert routing exists, the mechanism has no target",
    "not_shipped": "no serving-stack implementation of this mechanism exists on this stack",
    "not_throughput": "real mechanism, but it maps to ops/resilience, not tokens/second",
    "hardware": "the rig lacks the physical substrate the mechanism requires",
}


@dataclass(frozen=True)
class RigMappingRow:
    """One gem's fate on the dense-27B rig."""

    row_id: int
    gem: str
    playbook_translation: str        # what §3 of the playbook asserted
    mechanism: str                   # the inference-side mechanism, precisely
    verdict: RigVerdict
    number: str = ""                 # the measured/derived number, with units
    receipt: str = ""                # path[:line] receipts for the number
    no_analogue_category: Optional[str] = None
    notes: str = ""


_LOG = "fleet_state/INFERENCE_ENGINEER_LOG.md"
_EXP = "/home/shax/Projects/pentarchy/local-inference/experiments"
_BENCH = "/home/shax/Projects/pentarchy/local-inference/benchmarks"


DENSE27B_MAP: tuple[RigMappingRow, ...] = (
    RigMappingRow(
        1, "Cyclone", "Continuous decode/event loop",
        "vLLM continuous-batching decode loop (substrate)",
        RigVerdict.ACTIVE,
        notes="not separable from the engine; the sustained carrier clock exists by construction",
    ),
    RigMappingRow(
        2, "Faster Attacks Support", "Higher scheduler issue rate",
        "async/overlap scheduling on the serving engine",
        RigVerdict.QUEUED,
        receipt=f"{_EXP}/dflash_pilot/ (combo matrix, armed 2026-08-02)",
        notes="0.26 sidecar 4B: async-scheduling on/off, single-stream + c=4 — in the overnight combo queue",
    ),
    RigMappingRow(
        3, "Increased Critical Strikes", "Router-confidence qualification",
        "raising the rate at which carrier events qualify for expensive expert routing",
        RigVerdict.NO_ANALOGUE, no_analogue_category="moe_only",
        notes="Qwen3.5-27B is dense: there is no router whose confidence could qualify anything. "
              "The acceptance-calibration reading of 'crit chance' is covered by rows 4/10/27.",
    ),
    RigMappingRow(
        4, "Cast on Critical Strike", "Confidence-gated secondary execution",
        "speculative accept/reject gate triggering verified emission",
        RigVerdict.MERGED,
        notes="MERGED into row 27 (speculative width): the accept gate is the spec-decode "
              "substrate itself (ACTIVE); its only tunable lever on this stack is width K",
    ),
    RigMappingRow(
        5, "Inspiration Support", "Warm-cache adaptive state",
        "compile/JIT warm caches accumulating efficiency across repeated execution",
        RigVerdict.TESTED,
        number="sidecar boot 4+ min cold -> 2.5 min warm; prod jit_monitor shows spikes on cold shapes only",
        receipt=_LOG,
        notes="weak lever: moves latency spikes, not steady-state tok/s — low priority, honestly recorded",
    ),
    RigMappingRow(
        6, "Frostbolt", "Draft-token / hidden-state carrier",
        "prepared reusable state consumed by later verification (MTP hidden-state chain; "
        "DFlash drafter literally reads target layers [1,5,...,29])",
        RigVerdict.TESTED,
        number="round law T_round(K)=9.66+1.92K ms (4B OLS, r^2 0.996); 27B MEASURED 20.44+2.14K ms "
               "(within-config fit — corrected 2026-08-03 from a config-confounded derivation)",
        receipt=f"{_EXP}/li02_probe/k_sweep_results/ (7 points x 5 repeats); {_LOG}",
    ),
    RigMappingRow(
        7, "Ice Nova", "Batched target-model verification",
        "one target forward verifying all draft positions (the round's fixed cost)",
        RigVerdict.ACTIVE,
        number="verify+overhead = 45.6% of round at K=6 on the 4B, 61.4% on the 27B — the scales "
               "genuinely differ; the 27B round is verify-dominated (within-config fits)",
        receipt=f"{_EXP}/li02_probe/k_sweep_results/; {_LOG}",
    ),
    RigMappingRow(
        8, "Spell Echo Support", "CUDA-graph replay & decode microsteps",
        "cudagraph capture/replay eliminating launch overhead per round",
        RigVerdict.ACTIVE,
        receipt="production config: cudagraph_mode FULL_AND_PIECEWISE",
        notes="variant sweep (FULL vs PIECEWISE vs F_AND_P) queued on the 4B sidecar",
    ),
    RigMappingRow(
        9, "Unleash Support", "Accumulated speculative seals",
        "idle compute accumulating repeat capacity consumed in a burst",
        RigVerdict.NO_ANALOGUE, no_analogue_category="not_shipped",
        notes="no serving-stack analog: vLLM has no idle-accumulated 'seal' primitive. The nearest "
              "real mechanism — client-side pre-warm of likely next prompts — is an orchestration-layer "
              "combination that additionally requires prefix caching ON (row 13), not a serving gem",
    ),
    RigMappingRow(
        10, "Greater Multiple Projectiles", "Multi-head draft generator",
        "parallel drafter emitting a block per target pass (DFlash class) vs serial MTP chain",
        RigVerdict.TESTED,
        number="dflash8 287.24 tok/s = 1.362x best-MTP (210.97) — FAILED the pre-declared >=1.4x gate; "
               "1.520x vs prod-style mtp6 (188.97). 4B-INT8, 3080 Ti, vLLM 0.26 sidecar",
        receipt=f"{_EXP}/dflash_pilot/results/pilot_dflash8.json; pilot_mtp4.json; pilot_mtp6.json",
        notes="top single-stream lever (draft is 54.7% of the 4B round, 38.6% of the 27B round) but "
              "the gate verdict is honest: 27B window NOT auto-triggered; lane open pending generative "
              "quality compare and the 27B drafter's CLAIMED (unverified here) higher acceptance — "
              "211 tok/s conversion requires lambda >= 4.95 at t_draft <= 3 ms (computed)",
    ),
    RigMappingRow(
        11, "Fork Support", "Branch at high-entropy tokens",
        "tree speculation: branch the draft at high-entropy positions",
        RigVerdict.RESEARCH,
        notes="no tree spec-decode for this stack in vLLM 0.24/0.26; SGLang EAGLE-3 head exists for "
              "the 27B (VirVen/Qwen3.5-27B-EAGLE3-v2, vLLM-unverified) -> WINDOW candidate; no 4B "
              "EAGLE3 head known for a cheap pilot",
    ),
    RigMappingRow(
        12, "Chain Support", "Continue surviving candidates",
        "surviving-branch continuation inside tree verification",
        RigVerdict.RESEARCH,
        notes="a component of row 11's tree verify — not separable as its own lever on this stack",
    ),
    RigMappingRow(
        13, "Returning Projectiles", "Reuse prefix KV state",
        "prefix caching: returned work re-enters via the traversed KV path",
        RigVerdict.QUEUED,
        receipt="vllm#42406 (hybrid-GDN prefix caching lands properly in 0.25, MRv2)",
        notes="disabled in prod (single-stream tuning). The real-world win is agentic shared-prefix "
              "loops. CAUTION measured upstream: DFlash + prefix caching acceptance collapse "
              "(vllm#47930) — rows 10 and 13 do not compose freely",
    ),
    RigMappingRow(
        14, "Blood Magic Support", "Move VRAM residency into pinned host RAM",
        "KV lane: host-offloaded KV as extra reserve; weights lane: host-resident experts",
        RigVerdict.REJECTED,
        number="KV lane KILLED: offload engagement = the LI-02 crash trigger (CUDA illegal access, "
               "flashinfer.py:1064) — reproduced cross-hardware (sm_86+sm_120), cross-scale (4B+27B), "
               "cross-quant (INT8+fp8)",
        receipt=f"{_EXP}/li02_probe/stage1_server.log (18:11:42); /var/log/qwen27-mtp.log:1743-1744,2649-2670",
        notes="on vLLM 0.24 FLASHINFER+spec-decode, host RAM is a FALSE FLOOR, not an alternate ledger "
              "(Discipline doc corollary). Weights lane is NO ANALOGUE (moe_only) on a dense model. "
              "The Blood Magic docs remain canon for stacks where offload actually works — stack-versioned",
    ),
    RigMappingRow(
        15, "Enlighten Support", "BCC compression operator",
        "compressed persistent reserve lowering resident cost of always-on services",
        RigVerdict.RESEARCH,
        notes="BLOCKED: BCC receipts are stubs at preprint HEAD; no on-GPU decompress path exists in "
              "vLLM; no cheap experiment. The Enlighten doc's 5.96x ratio stays CLAIMED-pending-receipt",
    ),
    RigMappingRow(
        16, "Arcanist Brand", "Bind predicted experts to future layer",
        "expert staging lifecycle (host-resident -> DMA -> VRAM-hot -> evicted)",
        RigVerdict.NO_ANALOGUE, no_analogue_category="moe_only",
        notes="dense model: no experts exist to stage. ARCANIST_BRAND_EXPERT_STAGING.md remains "
              "canon for a future MoE target",
    ),
    RigMappingRow(
        17, "Brand Recall", "Emergency cache relocation",
        "forced synchronous expert-cache recall",
        RigVerdict.NO_ANALOGUE, no_analogue_category="moe_only",
    ),
    RigMappingRow(
        18, "Haste", "Shared scheduler & cadence optimization",
        "scheduler cadence tuning (max_num_batched_tokens) for aggregate throughput",
        RigVerdict.QUEUED,
        notes="sweep 2048/4096/8192 at c=4 on the sidecar; production's 8192 is unvalidated for "
              "aggregate traffic — in the overnight combo queue",
    ),
    RigMappingRow(
        19, "Precision", "Shared router accuracy service",
        "a persistent service improving routing-qualification accuracy",
        RigVerdict.NO_ANALOGUE, no_analogue_category="moe_only",
        notes="no router on a dense model. The acceptance-calibration reading (drafter accuracy) is "
              "not a persistent service on this stack — it is the drafter itself (rows 6/10)",
    ),
    RigMappingRow(
        20, "Clarity", "Cache-refill & queue replenishment",
        "KV block recycling / freed-block replenishment",
        RigVerdict.ACTIVE,
        notes="vLLM block manager internal; no user-facing lever exists to tune",
    ),
    RigMappingRow(
        21, "Discipline", "VRAM/RAM headroom reserve",
        "resident-KV admission law: max_num_seqs * max_model_len <= gpu_kv_pool_tokens",
        RigVerdict.TESTED,
        number="executable law, 4 measured boundary cases (2 crash-side, 2 safe-side); "
               "coverage 0.62/0.40 crash vs 1.37/1.11 safe",
        receipt="docs/founder_reference_gems/DISCIPLINE_RESIDENT_KV_HEADROOM.md (receipts inside)",
        notes="drove the LI-02 decision package; the strongest gem->law decompression on the rig",
    ),
    RigMappingRow(
        22, "Generosity Support", "Dedicate services to target worker",
        "second GPU (3080 Ti) donating its capacity to the primary model's draft loop",
        RigVerdict.REJECTED,
        number="PCIe round-trip 0.018 ms (5KB) / 0.268 ms (1MB) — the plan's latency fear was WRONG; "
               "real killers: no shipped heterogeneous spec-decode, and compute inversion "
               "(2.1B drafter ~7 ms on sm_86 vs ~2-3 ms locally on sm_120)",
        receipt=f"{_LOG} (PCIe draft-loop myth test); {_BENCH}/GPU_PEER_LINK_RESULTS.csv",
        notes="the gem's own failure mode applies: the support entity has no decode rate worth "
              "donating. Side door kept: 3080 Ti serves async off-loop work (embeddings/rerank/sidecar)",
    ),
    RigMappingRow(
        23, "Spell Totem Support", "Delegate to isolated worker/container",
        "disaggregated prefill/decode across two capable devices",
        RigVerdict.NO_ANALOGUE, no_analogue_category="hardware",
        notes="needs two 27B-capable devices; the 3080 Ti (12 GB) cannot host 27B prefill. The "
              "Docker-Totem mapping (PROXY_EXECUTION_DOCKER_AND_WORKERS.md) remains canon in general",
    ),
    RigMappingRow(
        24, "Multiple Totems Support", "Parallel worker replicas",
        "N model replicas sharing one GPU vs one engine at concurrency N",
        RigVerdict.QUEUED,
        notes="scaling-shape test: 2x4B servers at half-VRAM vs 1x4B c=4 on the 3080 Ti; the 27B "
              "variant (2x fp8 @ ~0.43 gmu, reduced ctx) is a WINDOW candidate vs seqs=5",
    ),
    RigMappingRow(
        25, "Temporal Rift", "Checkpoint & state rollback",
        "state checkpoint/rollback for serving processes",
        RigVerdict.NO_ANALOGUE, no_analogue_category="not_throughput",
        notes="real ops-resilience mechanism (rollback plans exist and are used), but it maps to "
              "recovery, not tokens/second — recording it as a throughput gem would be a category error",
    ),
    RigMappingRow(
        26, "Cospri's Malice", "Pre-bound trigger host",
        "the pre-captured speculative round: qualifying carrier auto-invokes the payload",
        RigVerdict.ACTIVE,
        notes="= the cudagraph-captured spec-decode round (with row 8); the trigger binding is the "
              "capture, not a device — the playbook's Cospri-on-3080Ti reading died with row 22",
    ),
    RigMappingRow(
        27, "Dying Sun", "Speculative fan-out overdrive",
        "temporarily widening speculative width K (dynamic-K)",
        RigVerdict.TESTED,
        number="static optimum MEASURED: 4B K=4 (207.13 tok/s; K=6 gives 194.40), 27B K=6 (131.14; "
               "K=7 gives 123.72). Optimum-K tracks the acceptance curve and must be re-swept per drafter",
        receipt=f"{_EXP}/li02_probe/k_sweep_results/; {_BENCH}/qwen27_mtp_production_k6_triton_fp8_per_channel_single_final_20260731.json; "
                f"{_BENCH}/qwen27_mtp_fp8_per_channel_k7_single_20260730.json",
        notes="dynamic-K itself: RESEARCH (RFC-only upstream, cudagraph-thrash risk). The static "
              "marginal-yield law (throughput_law.marginal_yield_boundary) is ~80% of the gem's value",
    ),
    RigMappingRow(
        28, "Awakened variants", "Hardened CUDA kernels",
        "newer engine/kernel versions of the same mechanics (vLLM 0.26 vs 0.24)",
        RigVerdict.TESTED,
        number="4B mtp K=4: 210.97 (0.26) vs 207.13 (0.24) — neutral-within-noise, config-confounded; "
               "the CLAIMED 8-12% fused-GDN gain is NOT visible at 4B. Greedy outputs CHANGE across "
               "versions (sha 16173f7c vs a0321644)",
        receipt=f"{_EXP}/dflash_pilot/results/; {_LOG}",
        notes="upgrade requires the full statistical quality gate — hash parity is off the table; "
              "production stays on 0.24 (open regressions #36872/#47297/#46249)",
    ),
    RigMappingRow(
        29, "(derived) Truncated-vocab draft head", "— not in the playbook —",
        "reduced-vocabulary draft lm_head cutting the per-step draft cost",
        RigVerdict.RESEARCH,
        number="MTP step cost is lm_head-re-read dominated: 1.92 ms/step (4B), lm_head share ~1.2 ms "
               "of it (0.63 GB INT8 at bandwidth)",
        receipt=f"{_EXP}/li02_probe/k_sweep_results/; {_LOG}",
        notes="derived from the K-sweep physics — attacks the measured draft share (54.7% of the 4B "
              "round; 38.6% on the 27B) directly; requires drafter training (community/train lane); "
              "SGLang --speculative-draft-vocab-size pointer is UNVERIFIED",
    ),
)


#: The playbook §3 gem list (omni-trigger-aurabot.md, 2026-07-25) — the
#: coverage contract this map must satisfy completely.
PLAYBOOK_GEMS: tuple[str, ...] = (
    "Cyclone", "Faster Attacks Support", "Increased Critical Strikes",
    "Cast on Critical Strike", "Inspiration Support", "Frostbolt", "Ice Nova",
    "Spell Echo Support", "Unleash Support", "Greater Multiple Projectiles",
    "Fork Support", "Chain Support", "Returning Projectiles",
    "Blood Magic Support", "Enlighten Support", "Arcanist Brand",
    "Brand Recall", "Haste", "Precision", "Clarity", "Discipline",
    "Generosity Support", "Spell Totem Support", "Multiple Totems Support",
    "Temporal Rift", "Cospri's Malice", "Dying Sun", "Awakened variants",
)


# ---------------------------------------------------------------------------
# Playbook §5 cadence checks — recalibration record
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CadenceRecalibration:
    check_id: str
    playbook_status: str             # what §5 reported on 2026-07-25
    rig_status: str                  # what measurement says now
    detail: str


CADENCE_RECALIBRATIONS: tuple[CadenceRecalibration, ...] = (
    CadenceRecalibration(
        "draft_rate_vs_verifier_capacity", "PASS (draft 4200 vs capacity 5000)",
        "REPLACED-BY-MEASUREMENT",
        "the abstract rates were placeholders; the real quantity is the measured round split at K=6 — "
        "serial draft 54.7% on the 4B, 38.6% on the 27B (within-config fits; the scales differ)",
    ),
    CadenceRecalibration(
        "prefetch_lead_vs_latency", "PASS (lead 0.05s vs 0.03s)",
        "N/A-MOE",
        "dense rig: no experts to prefetch — now an executable N/A in checks.py when "
        "target_architecture=dense; the playbook PASS was evaluated against a rig that does not exist",
    ),
    CadenceRecalibration(
        "concurrency_vs_kv_vram_budget", "PASS (12 seqs within budget 32)",
        "VALIDATED-AS-LAW",
        "upgraded from scalar comparison to the Discipline resident-KV law with 4 measured "
        "boundary cases (FRG_DISCIPLINE_RESIDENT_KV_001)",
    ),
    CadenceRecalibration(
        "trigger_frequency_vs_recovery", "PASS (150/s vs 180/s)",
        "DORMANT",
        "no serving-stack analog identified on this rig; the check stays parameter-driven SKIP "
        "until a mechanism exists that it could measure",
    ),
    CadenceRecalibration(
        "flask_fanout_breakpoint", "PASS (fan-out 4 within 5)",
        "DORMANT",
        "meaningful only when tree speculation exists on this stack (rows 11/12: RESEARCH); "
        "the playbook numbers had no mechanism behind them",
    ),
)


# ---------------------------------------------------------------------------
# Playbook §2 collapse conditions — measured corrections
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CollapseCondition:
    name: str
    playbook_form: str
    rig_status: str
    correction: str


COLLAPSE_CONDITIONS: tuple[CollapseCondition, ...] = (
    CollapseCondition(
        "Cache Staging Collapse", "VRAM expert-cache hit rate falls below staging breakpoint",
        "NO_ANALOGUE (moe_only)", "dense rig has no expert cache",
    ),
    CollapseCondition(
        "Acceptance Collapse", "speculative acceptance falls materially below ~80%",
        "REFUTED-RECALIBRATED",
        "production runs AT ITS OPTIMUM with 51-56% acceptance (per-position tail 0.32-0.39). "
        "The correct boundary is marginal yield: collapse is when the next draft position costs "
        "more round time than its expected accepted yield — executable as "
        "throughput_law.marginal_yield_boundary; 4B collapses past K=4, 27B past K=6",
    ),
    CollapseCondition(
        "Verification Bottleneck", "branch verification cost grows linearly with branch count",
        "CONFIRMED-MEASURED (serial form)",
        "T_round(K) = t_fixed + t_step*K is linear in K (r^2 0.996 on 7 points; 27B plain-config "
        "r^2 0.99999 on 3); t_step 1.92 ms (4B) / 2.14 ms (27B) — both MEASURED within-config",
    ),
    CollapseCondition(
        "Inter-Node Latency", "network packet movement enters the per-token critical path",
        "UNTESTED-HERE / intra-node form REFUTED",
        "single-node rig — inter-node untestable. The plan's intra-node PCIe version of this fear "
        "is REFUTED: GPU0<->GPU1 round-trip 0.018-0.268 ms, negligible vs the 1.9-3.7 ms step",
    ),
    CollapseCondition(
        "Draft Model Over-Inversion", "draft generation slower than the verifier capacity it saves",
        "CONFIRMED-MEASURED (with a curve)",
        "K=7 measured slower than K=6 on the 27B (123.72 vs 131.14); 4B over-inverts from K=5 "
        "(196.71 vs 207.13 at K=4) — the gem survives with a measured boundary instead of a vibe",
    ),
)


# ---------------------------------------------------------------------------
# Playbook §2 red-line targets — status against the round-cost law
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RedLineStatus:
    target: str
    playbook_value: str
    status: str
    killing_number: str


RED_LINE_STATUS: tuple[RedLineStatus, ...] = (
    RedLineStatus(
        "current baseline", "82 tok/s (PID 3645)",
        "SUPERSEDED",
        "production measures 131.139 tok/s single-stream (10 runs, stdev 0.049) — the playbook "
        "baseline was stale the day the audit shipped",
    ),
    RedLineStatus(
        "credible single-stream", "550-700 tok/s",
        "DEAD (structural)",
        "zero-draft-cost ceiling at lambda 7 is 342.5 tok/s: 1000*7/20.44 ms fixed round cost — "
        "no drafter improvement can reach 550 in this architecture family on this hardware "
        "(the corrected within-config model strengthened this kill from the earlier 449.6 bound)",
    ),
    RedLineStatus(
        "single-stream ceiling", "850-1,000 tok/s",
        "DEAD (structural)", "same bound: 342.5 tok/s at lambda 7 with a FREE drafter",
    ),
    RedLineStatus(
        "historical Cospri projection", "290-419 tok/s",
        "DEAD (structural above 342.5; measured-acceptance below)",
        "measured-lambda ceiling is 195.0 tok/s (lambda 4.571, t_draft 3 ms); reaching 290 needs "
        "lambda >= 6.8/round, far above anything measured on this machine",
    ),
    RedLineStatus(
        "credible aggregate", "1,800-2,500 tok/s",
        "OPEN (untested)",
        "measured aggregate: 433.8 tok/s at c=4 (K=6 fp8). Path: LI-02 seqs=5 flip -> short-context "
        "profile -> batched-tokens cadence (row 18) -> replicas (row 24) — each gated on measurement",
    ),
)


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------

def dense27b_map() -> tuple[RigMappingRow, ...]:
    """The full verdicted map."""
    return DENSE27B_MAP


def map_row(gem: str) -> Optional[RigMappingRow]:
    """Look up one gem's row by (case-insensitive) name or prefix."""
    needle = gem.strip().casefold()
    for row in DENSE27B_MAP:
        hay = row.gem.casefold()
        if needle == hay or needle in hay or hay in needle:
            return row
    return None


def coverage_report() -> dict[str, object]:
    """Coverage of the playbook gem list, by verdict class."""
    rows = {g: map_row(g) for g in PLAYBOOK_GEMS}
    missing = sorted(g for g, r in rows.items() if r is None)
    by_verdict: dict[str, list[str]] = {}
    for g, r in rows.items():
        if r is not None:
            by_verdict.setdefault(r.verdict.value, []).append(g)
    return {
        "playbook_gems": len(PLAYBOOK_GEMS),
        "covered": len(PLAYBOOK_GEMS) - len(missing),
        "missing": missing,
        "by_verdict": {k: sorted(v) for k, v in sorted(by_verdict.items())},
        "no_analogue": sorted(
            r.gem for r in DENSE27B_MAP if r.verdict is RigVerdict.NO_ANALOGUE
        ),
    }


__all__ = [
    "RigVerdict", "RigMappingRow", "NO_ANALOGUE_REASONS",
    "DENSE27B_MAP", "PLAYBOOK_GEMS",
    "CadenceRecalibration", "CADENCE_RECALIBRATIONS",
    "CollapseCondition", "COLLAPSE_CONDITIONS",
    "RedLineStatus", "RED_LINE_STATUS",
    "dense27b_map", "map_row", "coverage_report",
]
