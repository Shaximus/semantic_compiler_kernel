"""
Measured ground truth for the gem → inference isomorphism (dense-27B rig).

This module is the compiler's single source of measured numbers for the
production inference rig. Every record carries:

- the number,
- the hardware and stack it was measured on,
- the receipt path (benchmark JSON / log, with line refs where they exist),
- an evidence label: MEASURED (a receipt exists on this machine),
  DERIVED (computed from measured receipts by a stated method), or
  CLAIMED (asserted somewhere, no local receipt — must never silently
  upgrade to MEASURED).

Discipline rule (founder standard): claimed vs measured, labelled every
time, with the hardware it came from. A projection that contradicts a
MEASURED record is a defect in the projection, not in the measurement.

Provenance session: fleet_state/INFERENCE_ENGINEER_LOG.md (2026-08-02),
receipts under /home/shax/Projects/pentarchy/local-inference/.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

# Evidence labels ------------------------------------------------------------

MEASURED = "MEASURED"
DERIVED = "DERIVED"
CLAIMED = "CLAIMED"


@dataclass(frozen=True)
class MeasuredRate:
    """One measured operating point of a speculative-decode stack."""

    label: str
    tokens_per_second: float          # accepted (emitted) tokens/s, decode phase
    acceptance_rate: float            # per-position draft acceptance rate
    speculative_k: Optional[int]      # draft length K (None = not speculative)
    hardware: str
    stack: str
    receipt: str
    evidence: str = MEASURED
    note: str = ""

    @property
    def lambda_per_round(self) -> float:
        """Emitted tokens per verifier round, including the bonus token."""
        if self.speculative_k is None:
            return 1.0
        return 1.0 + self.speculative_k * self.acceptance_rate

    @property
    def round_time_ms(self) -> float:
        """Mean verifier-round wall time implied by tok/s and lambda."""
        return 1000.0 * self.lambda_per_round / self.tokens_per_second


# ---------------------------------------------------------------------------
# 27B production rig — RTX PRO 6000 Blackwell (sm_120), vLLM 0.24.0
# ---------------------------------------------------------------------------

_HW_27B = "RTX PRO 6000 Blackwell 96GB (sm_120)"
_STACK_27B = "vLLM 0.24.0, Qwen3.5-27B dense hybrid-GDN, online fp8_per_channel, TRITON_ATTN, MTP"
_BENCH = "/home/shax/Projects/pentarchy/local-inference/benchmarks"
_EXP = "/home/shax/Projects/pentarchy/local-inference/experiments"

PROD_27B_K6_FP8 = MeasuredRate(
    "prod-27B-K6-fp8-single", 131.139, 0.560606, 6, _HW_27B, _STACK_27B,
    f"{_BENCH}/qwen27_mtp_production_k6_triton_fp8_per_channel_single_final_20260731.json",
    note="10 runs, stdev 0.049; content_sha256 95f9d0e9…; lambda 4.364 matches live log 'Mean acceptance length: 4.37'",
)

PROD_27B_K7_FP8 = MeasuredRate(
    "prod-27B-K7-fp8-single", 123.72, 0.510204, 7, _HW_27B, _STACK_27B,
    f"{_BENCH}/qwen27_mtp_fp8_per_channel_k7_single_20260730.json",
    note="K=7 measured SLOWER than K=6 — over-inversion boundary on the 27B",
)

PROD_27B_K6_BF16 = MeasuredRate(
    "prod-27B-K6-bf16-single", 88.872, 0.560606, 6, _HW_27B,
    "vLLM 0.24.0, Qwen3.5-27B dense, bf16 weights, TRITON_ATTN, MTP",
    f"{_BENCH}/qwen27_rerun_bf16_k6_20260802.json",
    note="same content_sha256 95f9d0e9… as fp8 run — decode-path equivalence receipt; fp8/bf16 round ratio 1.476x",
)

# 27B K-variation receipts. CONFIG CONFOUND WARNING (discovered 2026-08-03):
# the K=4..7 receipts span TWO tuning-session configs whose K=6 rates differ
# by 7% (plain 125.43 vs dual_triton_no_prefix 134.17). Cross-config K
# comparisons are INVALID; round-cost slopes must be taken within-config.
# The prior 3.67 ms/step "two-point slope" mixed configs — that inflation
# was config mixing, not acceptance decay.

_STACK_27B_PLAIN = "vLLM 0.24.0, Qwen3.5-27B dense, online fp8_per_channel (2026-07-30 tuning config)"
_STACK_27B_DUAL = "vLLM 0.24.0, Qwen3.5-27B dense, online fp8, dual_triton_no_prefix (2026-07-31 tuning config)"

#: Within-config set A (plain, 2026-07-30): K5/K6/K7, same day, same sha.
PLAIN_27B_KSET: tuple[MeasuredRate, ...] = (
    MeasuredRate("27B-plain-K5", 122.513, 0.600000, 5, _HW_27B, _STACK_27B_PLAIN,
                 f"{_BENCH}/qwen27_mtp_fp8_per_channel_k5_single_20260730.json"),
    MeasuredRate("27B-plain-K6", 125.432, 0.560606, 6, _HW_27B, _STACK_27B_PLAIN,
                 f"{_BENCH}/qwen27_mtp_fp8_per_channel_k6_single_20260730.json"),
    MeasuredRate("27B-plain-K7", 123.720, 0.510204, 7, _HW_27B, _STACK_27B_PLAIN,
                 f"{_BENCH}/qwen27_mtp_fp8_per_channel_k7_single_20260730.json"),
)

#: Within-config set B (dual_triton_no_prefix, 2026-07-31): K4/K6.
DUAL_27B_KSET: tuple[MeasuredRate, ...] = (
    MeasuredRate("27B-dual-K4", 127.129, 0.673077, 4, _HW_27B, _STACK_27B_DUAL,
                 f"{_BENCH}/qwen27_mtp_fp8_per_channel_k4_dual_triton_no_prefix_single_20260731.json"),
    MeasuredRate("27B-dual-K6", 134.171, 0.577519, 6, _HW_27B, _STACK_27B_DUAL,
                 f"{_BENCH}/qwen27_mtp_fp8_per_channel_k6_dual_triton_no_prefix_single_20260731.json"),
)

#: Measured 27B acceptance-by-K curve (acceptance is a model/workload
#: property; the mild config sensitivity at K6 is 0.5606 vs 0.5775).
ACCEPTANCE_27B_BY_K = {4: 0.673077, 5: 0.600000, 6: 0.560606, 7: 0.510204}

#: Aggregate scaling curve at K=6 online fp8 (3 repeats per concurrency).
#: tokens_per_second is the best repeat's aggregate decode rate.
AGGREGATE_27B_K6_FP8: tuple[MeasuredRate, ...] = (
    MeasuredRate("prod-27B-K6-fp8-c1", 117.493, 0.5, 6, _HW_27B, _STACK_27B,
                 f"{_BENCH}/qwen27_mtp_k6_online_fp8_concurrency_20260730.json"),
    MeasuredRate("prod-27B-K6-fp8-c2", 227.547, 0.5, 6, _HW_27B, _STACK_27B,
                 f"{_BENCH}/qwen27_mtp_k6_online_fp8_concurrency_20260730.json"),
    MeasuredRate("prod-27B-K6-fp8-c3", 329.901, 0.486395, 6, _HW_27B, _STACK_27B,
                 f"{_BENCH}/qwen27_mtp_k6_online_fp8_concurrency_20260730.json"),
    MeasuredRate("prod-27B-K6-fp8-c4", 433.806, 0.493127, 6, _HW_27B, _STACK_27B,
                 f"{_BENCH}/qwen27_mtp_k6_online_fp8_concurrency_20260730.json",
                 note="repeats 433.187 / 430.706 / 433.806"),
)

# ---------------------------------------------------------------------------
# 4B sidecar K-sweep — RTX 3080 Ti (sm_86), vLLM 0.24.0, INT8
# The only full K=1..7 curve on this machine; 5 repeats per point.
# ---------------------------------------------------------------------------

_HW_4B = "RTX 3080 Ti 12GB (sm_86)"
_STACK_4B = "vLLM 0.24.0, Qwen3.5-4B-INT8 (compressed-tensors), TRITON_ATTN resident KV, MTP"

K_SWEEP_4B_INT8_3080TI: tuple[MeasuredRate, ...] = tuple(
    MeasuredRate(
        f"4B-INT8-K{k}", tps, acc, k, _HW_4B, _STACK_4B,
        f"{_EXP}/li02_probe/k_sweep_results/qwen4b_int8_k{k}_3080ti.json",
    )
    for k, tps, acc in (
        (1, 161.601, 0.864078),
        (2, 187.602, 0.804054),
        (3, 206.080, 0.710383),
        (4, 207.130, 0.638889),
        (5, 196.709, 0.549020),
        (6, 194.402, 0.514184),
        (7, 173.666, 0.437690),
    )
)

# ---------------------------------------------------------------------------
# DFlash parallel-drafter pilot — RTX 3080 Ti, vLLM 0.26.0 sidecar, 4B-INT8
# Pre-declared gate for the 27B window request: >= 1.4x vs best MTP.
# ---------------------------------------------------------------------------

_STACK_4B_026 = "vLLM 0.26.0 sidecar, Qwen3.5-4B-INT8, TRITON_ATTN, V2 runner"

DFLASH_PILOT_4B: tuple[MeasuredRate, ...] = (
    MeasuredRate("4B-026-nospec", 107.5, 0.0, None, _HW_4B, _STACK_4B_026,
                 f"{_EXP}/dflash_pilot/pass2.log",
                 note="104.1-109.9 range from pass2 log; qualify JSON lacked spec metrics for nospec"),
    MeasuredRate("4B-026-mtp4", 210.972, 0.669811, 4, _HW_4B, _STACK_4B_026,
                 f"{_EXP}/dflash_pilot/results/pilot_mtp4.json"),
    MeasuredRate("4B-026-mtp6", 188.965, 0.5, 6, _HW_4B, _STACK_4B_026,
                 f"{_EXP}/dflash_pilot/results/pilot_mtp6.json"),
    MeasuredRate("4B-026-dflash8", 287.240, 0.405556, 8, _HW_4B,
                 _STACK_4B_026 + ", z-lab/Qwen3.5-4B-DFlash drafter",
                 f"{_EXP}/dflash_pilot/results/pilot_dflash8.json",
                 note="1.362x vs best-MTP (mtp4) — NARROWLY UNDER the pre-declared 1.4x gate; reported as a miss"),
    MeasuredRate("4B-026-dflash15", 282.248, 0.231008, 15, _HW_4B,
                 _STACK_4B_026 + ", z-lab/Qwen3.5-4B-DFlash drafter",
                 f"{_EXP}/dflash_pilot/results/pilot_dflash15.json",
                 note="block 15 adds nothing over block 8 — acceptance decay 0.406→0.231/pos"),
)

#: The pre-declared DFlash gate, fixed BEFORE the pilot ran. Never move it.
DFLASH_GATE_RATIO_VS_BEST_MTP = 1.4

# ---------------------------------------------------------------------------
# 27B DFlash on the 0.26 sidecar — RTX PRO 6000, 1M YaRN
# Sources: e11 cadence legs (ladder/fable worktree), dflash026_ab A/B window,
# CORRECTION_LEDGER_2026-08-06.md C7, and the 2026-08-08 leg-off + promotion.
# ---------------------------------------------------------------------------

_STACK_27B_DFLASH = ("vLLM 0.26.0 sidecar, Qwen3.5-27B dense, online fp8_per_channel, "
                     "TRITON_ATTN, 1M YaRN, z-lab/Qwen3.5-27B-DFlash drafter")

#: K-sweep at 1M (ledger C7 values; receipts in experiments/dflash026_ab/).
#: Acceptance rates were not carried in the ledger — 0.0 with a note; never derive.
DFLASH_27B_KSWEEP_026: tuple[MeasuredRate, ...] = tuple(
    MeasuredRate(
        f"27B-026-dflash{k}-1M", tps, 0.0, k, _HW_27B, _STACK_27B_DFLASH,
        f"{_EXP}/dflash026_ab/",
        note="ledger C7 sweep value; acceptance not recorded in ledger — do not derive",
    )
    for k, tps in ((6, 156.9), (8, 179.4), (10, 192.8), (12, 201.4))
)

#: 2026-08-08 three-way leg-off (this host, one harness, seed 1234, 192 tokens).
#: A vs B isolates the YaRN override form (output-identical sha); B vs C
#: isolates DFlash K=16 vs the provider-recommended qwen3_next_mtp K=2.
_BENCH27 = "/home/shax/Projects/pentarchy/local-inference/benchmarks"
DFLASH_27B_LEGOFF_20260808: tuple[MeasuredRate, ...] = (
    MeasuredRate("27B-026-legA-dflash16-oldyarn", 203.341, 0.299242, 16, _HW_27B, _STACK_27B_DFLASH,
                 f"{_BENCH27}/leg_A_20260808.json",
                 note="e11/ladder-fable receipt form; reproduces the 203.627 branch receipt"),
    MeasuredRate("27B-026-legB-dflash16-officialyarn", 203.336, 0.299242, 16, _HW_27B, _STACK_27B_DFLASH,
                 f"{_BENCH27}/leg_B_20260808.json",
                 note="provider-official rope_parameters YaRN form; output sha identical to leg A (35280d79); WINNER"),
    MeasuredRate("27B-026-legC-provider-mtp2", 109.648, 0.84507, 2, _HW_27B,
                 "vLLM 0.26.0 sidecar, Qwen3.5-27B dense, online fp8_per_channel, TRITON_ATTN, 1M YaRN, native MTP head",
                 f"{_BENCH27}/leg_C_20260808.json",
                 note="provider-recommended qwen3_next_mtp K=2 — high acceptance, half the throughput; REJECTED for this rig"),
)

#: Promoted production (systemd 60-dflash-k16-official-yarn.conf), re-qualified live.
DFLASH_27B_K16_1M_PROD = MeasuredRate(
    "27B-026-dflash16-1M-production", 203.446, 0.299242, 16, _HW_27B, _STACK_27B_DFLASH,
    f"{_BENCH27}/qualify_k16_official_yarn_production_20260808.json",
    note="production promotion of leg B, 2026-08-08; prior best production was ~116 tok/s",
)

#: Prior production (55-dflash-n8, K=8) measured on the same harness the same day.
DFLASH_27B_K8_1M_PRIOR = MeasuredRate(
    "27B-026-dflash8-1M-prior-prod", 178.315, 0.503289, 8, _HW_27B, _STACK_27B_DFLASH,
    "session task log bash-ny6km4gr (2026-08-08); receipt file overwritten by the K=16 production run",
    note="qualify harness on the 55-n8 config during the first (failed-sudo) promote attempt",
)

# ---------------------------------------------------------------------------
# AgentWorld-35B-A3B (MoE 35B/3B-active, 256 experts, hybrid GDN) — 0.26 sidecar
# Onboarded 2026-08-08. KV cache 4.79M tokens (10 attn layers, 2 KV heads).
# ---------------------------------------------------------------------------

_STACK_AW = ("vLLM 0.26.0 sidecar, Qwen-AgentWorld-35B-A3B (MoE 3B-active), "
             "online fp8_per_channel, TRITON_ATTN, 1M YaRN official form")

AGENTWORLD_35B_20260808: tuple[MeasuredRate, ...] = (
    MeasuredRate("aw-35b-nospec-fp8", 227.113, 0.0, None, _HW_27B, _STACK_AW,
                 f"{_BENCH27}/leg_aw_nospec_fp8_20260808.json",
                 note="fastest single-stream receipt on this host; acceptance N/A (nospec)"),
    MeasuredRate("aw-35b-mtp2-fp8", 133.642, 0.0, 2, _HW_27B, _STACK_AW + ", native MTP K=2",
                 f"{_BENCH27}/leg_aw_mtp_fp8_20260808.json",
                 note="MEASURED-REJECTED: 0.0000 acceptance (382 drafts, 0 accepted) — "
                      "qwen3_next_mtp does not transfer to this finetune on vLLM 0.26"),
)

# ---------------------------------------------------------------------------
# heretic-v2 27B (abliterated finetune of Qwen3.5-27B, same dense geometry)
# Onboarded 2026-08-08. Base DFlash drafter transfers at reduced acceptance.
# ---------------------------------------------------------------------------

_STACK_HERETIC = ("vLLM 0.26.0 sidecar, Qwen3.5-27B-heretic-v2 dense, "
                  "online fp8_per_channel, TRITON_ATTN, 1M YaRN official form")

HERETIC_27B_20260808: tuple[MeasuredRate, ...] = (
    MeasuredRate("heretic-27b-dflash16", 145.735, 0.203804, 16, _HW_27B,
                 _STACK_HERETIC + ", z-lab/Qwen3.5-27B-DFlash drafter",
                 f"{_BENCH27}/leg_h_dflash16_20260808.json",
                 note="base drafter transfers; acceptance 0.204 vs 0.299 on base (finetune drift)"),
    MeasuredRate("heretic-27b-nospec", 50.024, 0.0, None, _HW_27B, _STACK_HERETIC,
                 f"{_BENCH27}/leg_h_nospec_20260808.json",
                 note="dense-nospec reality band; below the harness's 81 tok/s MTP-era gate"),
    MeasuredRate("heretic-27b-mtp2", 40.745, 0.0, 2, _HW_27B, _STACK_HERETIC + ", native MTP K=2",
                 f"{_BENCH27}/leg_h_mtp2_20260808.json",
                 note="zero acceptance on the finetune (same qwen3_next_mtp finetune-break as AgentWorld); "
                      "slower than nospec — speculation overhead as pure cost"),
)

# ---------------------------------------------------------------------------
# PCIe / bus latency (GPU0 <-> GPU1 round trip, median of 300)
# Kills the build plan's "PCIe latency" objection to cross-GPU drafting;
# the REAL objections are heterogeneous-spec-decode absence + compute inversion.
# ---------------------------------------------------------------------------

PCIE_ROUNDTRIP_MS = {
    "5KB": 0.018,
    "64KB": 0.035,
    "1MB": 0.268,
}
PCIE_RECEIPT = "fleet_state/INFERENCE_ENGINEER_LOG.md (PCIe draft-loop myth test, 2026-08-02); GPU_PEER_LINK_RESULTS.csv"

# ---------------------------------------------------------------------------
# Playbook claims under test (CLAIMED — no local receipt; kept for refutation)
# Source: /home/shax/Downloads/omni-trigger-aurabot.md (2026-07-25), §2.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ClaimedRate:
    label: str
    tokens_per_second_low: float
    tokens_per_second_high: float
    source: str
    evidence: str = CLAIMED
    status: str = "UNTESTED"


PLAYBOOK_BASELINE_82 = ClaimedRate(
    "playbook-qwen-baseline", 82.0, 82.0,
    "omni-trigger-aurabot.md §2 'Current Measured Qwen Baseline 82 tok/s (PID 3645)'",
    status="SUPERSEDED — production measures 126-134 tok/s single-stream (see PROD_27B_K6_FP8)",
)

PLAYBOOK_CREDIBLE_SINGLE = ClaimedRate(
    "playbook-credible-single-stream", 550.0, 700.0,
    "omni-trigger-aurabot.md §2 'Credible Single-Stream Target ~550-700'",
    status="DISPROVEN on this hardware — see throughput_law.claim_feasible()",
)

PLAYBOOK_CEILING_SINGLE = ClaimedRate(
    "playbook-single-stream-ceiling", 850.0, 1000.0,
    "omni-trigger-aurabot.md §2 'Single Active Stream Ceiling ~850-1,000'",
    status="DISPROVEN on this hardware — see throughput_law.claim_feasible()",
)

COMMUNITY_400_500 = ClaimedRate(
    "community-400-500-single-stream", 400.0, 500.0,
    "research-lane claim, 400-500 tok/s single-stream 27B",
    status="DISPROVEN — structurally above 342.5 (zero-draft ceiling, corrected within-config model); "
           "the parallel-drafter band at measured-to-optimistic lambda is ~143-299",
)


def all_measured_rates() -> tuple[MeasuredRate, ...]:
    """Every measured operating point known to the compiler."""
    return (
        (PROD_27B_K6_FP8, PROD_27B_K7_FP8, PROD_27B_K6_BF16)
        + PLAIN_27B_KSET
        + DUAL_27B_KSET
        + AGGREGATE_27B_K6_FP8
        + K_SWEEP_4B_INT8_3080TI
        + DFLASH_PILOT_4B
        + DFLASH_27B_KSWEEP_026
        + DFLASH_27B_LEGOFF_20260808
        + (DFLASH_27B_K16_1M_PROD, DFLASH_27B_K8_1M_PRIOR)
        + AGENTWORLD_35B_20260808
        + HERETIC_27B_20260808
    )


__all__ = [
    "MEASURED", "DERIVED", "CLAIMED",
    "MeasuredRate", "ClaimedRate",
    "PROD_27B_K6_FP8", "PROD_27B_K7_FP8", "PROD_27B_K6_BF16",
    "PLAIN_27B_KSET", "DUAL_27B_KSET", "ACCEPTANCE_27B_BY_K",
    "AGGREGATE_27B_K6_FP8", "K_SWEEP_4B_INT8_3080TI", "DFLASH_PILOT_4B",
    "DFLASH_GATE_RATIO_VS_BEST_MTP",
    "DFLASH_27B_KSWEEP_026", "DFLASH_27B_LEGOFF_20260808",
    "DFLASH_27B_K16_1M_PROD", "DFLASH_27B_K8_1M_PRIOR",
    "AGENTWORLD_35B_20260808",
    "HERETIC_27B_20260808",
    "PCIE_ROUNDTRIP_MS", "PCIE_RECEIPT",
    "PLAYBOOK_BASELINE_82", "PLAYBOOK_CREDIBLE_SINGLE",
    "PLAYBOOK_CEILING_SINGLE", "COMMUNITY_400_500",
    "all_measured_rates",
]


# ---------------------------------------------------------------------------
# Qwen3.8-27B campaign — 2026-08-19 (house instrument: prose single-stream,
# qualify_mtp_endpoint.py seed 1234 / warmup 2 / repeats 5; MEDIAN quoted)
# ---------------------------------------------------------------------------

_HW_38 = "RTX PRO 6000 Blackwell 96GB (sm_120)"
_STACK_38_STOCK = "vLLM 0.27.1 STOCK wheel (PyPI, cache-bypassed 2026-08-19), Qwen3.8-27B NVFP4, DSpark drafter"
_STACK_38_EXP = "vLLM 0.27.1 exp lane (ReplaySSM port), Qwen3.8-27B NVFP4, DSpark drafter"

#: Venv-provenance receipt: the prior 'clean' venv was contaminated (exp source
#: hunks + poisoned pip wheel cache). Certified-stock reinstall alone moved the
#: champion-recipe number 69.938 -> 82.708 (+18%). Prior stock-labeled receipts
#: from that venv measured a patched binary.
QWEN38_STOCK_K7 = MeasuredRate(
    "qwen38-stock-K7-dspark", 82.708, 0.185886, 7, _HW_38, _STACK_38_STOCK,
    f"{_BENCH}/qwen38stock_c1-nvfp4-dspark-k7_20260819_1230.json",
    note="positive control on certified-stock venv; byte-identical x5, stdev 0.497",
)

QWEN38_STOCK_K7_CUTLASS = MeasuredRate(
    "qwen38-stock-K7-dspark-fi-cutlass", 93.861, 0.19338, 7, _HW_38,
    _STACK_38_STOCK + ", VLLM_HAS_FLASHINFER_CUBIN=1 + linear_backend=flashinfer_cutlass",
    f"{_BENCH}/qwen38stock_c2-kernel-unlock-k7_20260819_1234.json",
    note="2026-08-19 campaign champion; kernel unlock +13.5% over c1",
)

#: K-curve bracketed on prose: 81.471 (K3, acc .3368) < 93.861 (K7) > 85.762
#: (K10, acc .1170). Accepted/round peaks at K7 (~1.35).
QWEN38_STOCK_K3 = MeasuredRate(
    "qwen38-stock-K3-dspark-fi-cutlass", 81.471, 0.336842, 3, _HW_38, _STACK_38_STOCK,
    f"{_BENCH}/qwen38stock_c4-k3_20260819_1238.json")
QWEN38_STOCK_K10 = MeasuredRate(
    "qwen38-stock-K10-dspark-fi-cutlass", 85.762, 0.117045, 10, _HW_38, _STACK_38_STOCK,
    f"{_BENCH}/qwen38stock_c5-k10_20260819_1242.json")

QWEN38_FP8_MTP3 = MeasuredRate(
    "qwen38-fp8-mtp3-defkernel", 81.547, 0.452675, 3, _HW_38,
    "vLLM 0.27.1 STOCK, Qwen3.8-27B official FP8, native MTP",
    f"{_BENCH}/qwen38stock_c6b-fp8-mtp3-defkernel_20260819_1246.json",
    note="accept/round 1.36 ~= K7 DSpark but slower base compute; dominated. "
         "fi-cutlass REFUSES FP8 ScaledMM (boot receipt c6).",
)

#: EXP-lane champion (185 tok/s on predictable workload) measured on the HOUSE
#: prose instrument for the first time: BELOW the stock champion. Parallel
#: verify is worthless when prose acceptance collapses to ~1.25/round — the
#: binding constraint on this instrument is DRAFTER PROSE ACCEPTANCE.
QWEN38_EXP_K10_HOUSE = MeasuredRate(
    "qwen38-exp-replayssm-K10-house", 90.037, 0.124706, 10, _HW_38, _STACK_38_EXP,
    f"{_BENCH}/qwen38stock_cA-exp-champion-house_20260819_1656.json")

#: W4A16 tap-layer patch (bf16-aux-taps-fix.md §3.2): acceptance did NOT move
#: (0.1146 vs 0.1247 baseline) — the aux-precision lever is dead on prose;
#: remaining unlock is the trained aux adapter (offline training, recommended).
QWEN38_EXP_W4A16_TAPS = MeasuredRate(
    "qwen38-exp-w4a16-taps-K10", 86.352, 0.114607, 10, _HW_38,
    _STACK_38_EXP + " + W4A16 tap MLPs (REVERTED after measurement)",
    f"{_BENCH}/qwen38stock_cB1b-w4a16-taps-defkernel-k10_20260819_1702.json")

# Breakpoint receipts (boot/behavior, not rates):
# - upstream 0.27.1 gates --use-replayssm to Nemotron-H; Qwen rejected at
#   config validation: benchmarks/qwen38stock_c3-replayssm-k7_20260819_1237.json
# - async-scheduling on K7 champion: 91.386 AND content digest changed vs c2
#   (coherence fail — never enable): qwen38stock_c7-async-sched-k7_*.json

#: Cospri's Malice trigger-stack (custom software, scripts/cospri/): context
#: n-gram trigger overriding DSpark drafts. MEASURED-NEGATIVE on house prose:
#: override mode 74.079 (acc 0.0949 — payload precision negative), count-only
#: mode 83.956 with 181/600 rounds triggering (30% availability; the per-round
#: GPU->CPU sync alone costs ~7% vs the 90.037 baseline). Also established:
#: content digests vary BOOT-TO-BOOT on this stack (fi-cutlass autotune);
#: within-boot they are byte-identical — cross-boot digest equality is NOT a
#: valid invariant here.
QWEN38_COSPRI_OVERRIDE = MeasuredRate(
    "qwen38-cospri-override-K10", 74.079, 0.094898, 10, _HW_38,
    _STACK_38_EXP + " + cospri trigger-stack (override mode)",
    f"{_BENCH}/qwen38stock_cC1b-cospri-stack-k10_20260819_1822.json",
    note="trigger payloads mostly wrong on prose; acceptance fell 0.125->0.095")
QWEN38_COSPRI_COUNT = MeasuredRate(
    "qwen38-cospri-count-K10", 83.956, 0.128571, 10, _HW_38,
    _STACK_38_EXP + " + cospri trigger-stack (count-only)",
    f"{_BENCH}/qwen38stock_cC1c-cospri-count_20260819_1826.json",
    note="181/600 rounds triggered (30%); sync overhead ~7% vs 90.037 baseline")
