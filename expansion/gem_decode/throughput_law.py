"""
Speculative-decode throughput law (gem_decode calculation layer).

The playbook audit of 2026-07-25 "passed" its cadence checks by comparing
abstract caller-supplied rates. Nothing in the compiler could COMPUTE a
throughput from round physics, so stale projections (82 tok/s baseline,
550-700 credible single-stream) survived four mandates unchallenged.
This module is the correction: mappings that predict throughput must
produce a number, and that number must face the measured one.

Physics (all measured on this machine, receipts in measured.py):

    lambda(K, a)   = 1 + K*a                    emitted tokens per round
    T_round(K)     = t_fixed + t_step * K       serial-draft round time [ms]
    tok/s          = 1000 * lambda / T_round

The 4B K=1..7 sweep fits t_fixed=9.66ms, t_step=1.92ms (OLS, 7 points,
5 repeats each). The 27B has two measured points (K=6, K=7); its two-point
slope is contaminated by acceptance decay (the same contamination measured
on the 4B: two-point 2.39 vs full-fit 1.92, ratio 1.245), so the 27B model
is DERIVED: slope = two_point / contamination_ratio.

PoE grammar: K is the projectile count on the GMP link. The acceptance
curve a(K) is accuracy decay per extra projectile. The collapse boundary
is NOT a flat acceptance percentage (the playbook's ~80% is refuted by
production running at its optimum with 51-56% acceptance) — it is the
marginal-yield boundary: fire another projectile only while its expected
accepted yield exceeds its marginal round cost.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional, Sequence

from semantic_compiler.expansion.gem_decode.measured import (
    DERIVED,
    MEASURED,
    DUAL_27B_KSET,
    K_SWEEP_4B_INT8_3080TI,
    MeasuredRate,
    PLAIN_27B_KSET,
    PROD_27B_K6_FP8,
    PROD_27B_K7_FP8,
)


def lambda_per_round(k: int, acceptance_rate: float) -> float:
    """Expected emitted tokens per verifier round (bonus token included)."""
    if k < 0:
        raise ValueError("speculative K cannot be negative")
    if not 0.0 <= acceptance_rate <= 1.0:
        raise ValueError("acceptance_rate must be within [0, 1]")
    return 1.0 + k * acceptance_rate


def round_time_ms(tokens_per_second: float, lam: float) -> float:
    """Round wall time implied by an observed tok/s and lambda."""
    if tokens_per_second <= 0:
        raise ValueError("tokens_per_second must be positive")
    return 1000.0 * lam / tokens_per_second


@dataclass(frozen=True)
class RoundCostModel:
    """T_round(K) = t_fixed_ms + t_step_ms * K, with provenance."""

    t_fixed_ms: float
    t_step_ms: float
    hardware: str
    evidence: str          # MEASURED (fit over >=3 points) or DERIVED
    receipt: str
    r_squared: Optional[float] = None

    def predict_round_ms(self, k: int) -> float:
        return self.t_fixed_ms + self.t_step_ms * k

    def predict_tok_s(self, k: int, acceptance_rate: float) -> float:
        return 1000.0 * lambda_per_round(k, acceptance_rate) / self.predict_round_ms(k)

    def serial_draft_fraction(self, k: int) -> float:
        """Fraction of the round spent in serial drafting at width K."""
        return (self.t_step_ms * k) / self.predict_round_ms(k)

    def perfect_acceptance_ceiling(self, k: int) -> float:
        """tok/s if every drafted token were accepted (a=1.0) at width K.

        This is the hard ceiling of the serial-draft architecture at K —
        no acceptance improvement can pass it.
        """
        return 1000.0 * (k + 1) / self.predict_round_ms(k)

    def zero_draft_ceiling(self, lam: float) -> float:
        """tok/s with a FREE drafter (t_draft=0) at emitted-lambda ``lam``.

        Bounds every parallel-drafter architecture on this hardware: the
        fixed verify+overhead cost alone caps throughput at lam/t_fixed.
        """
        return 1000.0 * lam / self.t_fixed_ms

    def parallel_drafter_tok_s(self, lam: float, t_draft_ms: float) -> float:
        """Projected tok/s replacing serial drafting with one parallel pass."""
        return 1000.0 * lam / (self.t_fixed_ms + t_draft_ms)


def derived_round_points(points: Sequence[MeasuredRate]) -> list[tuple[int, float]]:
    """(K, T_round_ms) pairs derived from measured operating points."""
    out: list[tuple[int, float]] = []
    for p in points:
        if p.speculative_k is None:
            continue
        out.append((p.speculative_k, p.round_time_ms))
    return out


def fit_round_cost(points: Sequence[MeasuredRate]) -> RoundCostModel:
    """OLS fit of T_round(K) over measured points (needs >= 3 distinct K)."""
    pairs = derived_round_points(points)
    if len({k for k, _ in pairs}) < 3:
        raise ValueError(
            "fit_round_cost needs >=3 distinct K points; "
            "use two_point_slope + a contamination correction instead"
        )
    n = len(pairs)
    mean_k = sum(k for k, _ in pairs) / n
    mean_t = sum(t for _, t in pairs) / n
    sxx = sum((k - mean_k) ** 2 for k, _ in pairs)
    sxy = sum((k - mean_k) * (t - mean_t) for k, t in pairs)
    slope = sxy / sxx
    intercept = mean_t - slope * mean_k
    ss_tot = sum((t - mean_t) ** 2 for _, t in pairs)
    ss_res = sum((t - (intercept + slope * k)) ** 2 for k, t in pairs)
    r2 = 1.0 - (ss_res / ss_tot if ss_tot > 0 else 0.0)
    hw = points[0].hardware if points else "unknown"
    receipts = "; ".join(sorted({p.receipt for p in points}))
    return RoundCostModel(intercept, slope, hw, MEASURED, receipts, r2)


def two_point_slope(points: Sequence[MeasuredRate], k_a: int, k_b: int) -> float:
    """Naive marginal step cost between two measured K points [ms/step].

    CONTAMINATED by acceptance decay between the points (measured 4B:
    two-point 2.39 vs full-fit 1.92). Never present this as t_step without
    the correction; it exists so the contamination itself is computable.
    """
    by_k = {p.speculative_k: p for p in points if p.speculative_k is not None}
    if k_a not in by_k or k_b not in by_k or k_a == k_b:
        raise ValueError(f"need two distinct measured points, got K={k_a}, K={k_b}")
    return (by_k[k_b].round_time_ms - by_k[k_a].round_time_ms) / (k_b - k_a)


def contamination_ratio_4b() -> float:
    """Measured two-point-vs-full-fit slope inflation on the 4B K-sweep."""
    fit = fit_round_cost(K_SWEEP_4B_INT8_3080TI)
    naive = two_point_slope(K_SWEEP_4B_INT8_3080TI, 6, 7)
    return naive / fit.t_step_ms


def model_4b_3080ti() -> RoundCostModel:
    """The measured 4B round-cost model (OLS over the K=1..7 sweep)."""
    return fit_round_cost(K_SWEEP_4B_INT8_3080TI)


def model_27b_pro6000() -> RoundCostModel:
    """The MEASURED 27B round-cost model (within-config slopes, prod anchor).

    CORRECTION HISTORY (2026-08-03, this branch): the first version of this
    function DERIVED t_step = 2.95 ms by dividing the 3.67 ms "two-point
    slope" by the 4B contamination ratio. More receipts refuted it: the
    3.67 slope mixed a 2026-07-31 K6 receipt with a 2026-07-30 K7 receipt
    from a config measuring 7% slower at equal K — the inflation was CONFIG
    MIXING, not acceptance decay. Within-config slopes agree across two
    independent config families:

        plain (07-30) OLS over K=5,6,7:      ~2.15 ms/step
        dual_no_prefix (07-31) K=4 -> K=6:   ~2.12 ms/step

    t_step is their dof-weighted pool; t_fixed anchors on the production
    K=6 receipt (131.139 tok/s). The refuted model predicted a K=4 optimum
    on the 27B; measurement says K=6 (dual: K4 127.13 < K6 134.17), and
    THIS model reproduces the measured optimum. The compiler was wrong;
    the compiler got fixed. Falsifier: a within-config 27B K-sweep whose
    OLS slope disagrees with 2.13 +/- 0.1 refutes this model.
    """
    plain_fit = fit_round_cost(PLAIN_27B_KSET)          # 2 dof
    dual_slope = two_point_slope(DUAL_27B_KSET, 4, 6)   # 1 dof (within-config)
    t_step = (2.0 * plain_fit.t_step_ms + 1.0 * dual_slope) / 3.0
    t_fixed = PROD_27B_K6_FP8.round_time_ms - 6 * t_step
    return RoundCostModel(
        t_fixed, t_step, PROD_27B_K6_FP8.hardware, MEASURED,
        "within-config slopes: " + PLAIN_27B_KSET[0].receipt
        + " (+K6,K7 same config); " + DUAL_27B_KSET[0].receipt
        + " (+K6 same config); anchor: " + PROD_27B_K6_FP8.receipt,
    )


def optimum_k(points: Sequence[MeasuredRate]) -> MeasuredRate:
    """The measured-throughput-optimal K point (argmax tok/s)."""
    spec = [p for p in points if p.speculative_k is not None]
    if not spec:
        raise ValueError("no speculative points supplied")
    return max(spec, key=lambda p: p.tokens_per_second)


def marginal_yield_boundary(
    model: RoundCostModel,
    acceptance_by_k: dict[int, float],
) -> int:
    """Largest K whose PREDICTED tok/s still improves on K-1.

    This is the executable form of the acceptance-collapse condition:
    collapse is when the next draft position costs more round time than
    its expected accepted yield — NOT a flat acceptance percentage.
    """
    ks = sorted(acceptance_by_k)
    if not ks:
        raise ValueError("empty acceptance curve")
    best_k = ks[0]
    best = model.predict_tok_s(best_k, acceptance_by_k[best_k])
    for k in ks[1:]:
        cur = model.predict_tok_s(k, acceptance_by_k[k])
        if cur <= best:
            break
        best, best_k = cur, k
    return best_k


@dataclass(frozen=True)
class ClaimVerdict:
    """Executable verdict on a claimed throughput number."""

    claimed_tok_s: float
    feasible: bool
    binding_constraint: str
    binding_number: float
    detail: str


def claim_feasible(
    model: RoundCostModel,
    claimed_tok_s: float,
    lambda_measured_max: float,
    lambda_hypothetical_max: Optional[float] = None,
    t_draft_parallel_ms: float = 0.0,
) -> ClaimVerdict:
    """Check a claimed single-stream tok/s against the round-cost law.

    Two boundaries, reported separately and honestly:

    1. STRUCTURAL: with a FREE drafter and ``lambda_hypothetical_max``
       (default = measured max), the fixed round cost alone caps tok/s at
       lam_hyp / t_fixed. A claim above this is impossible on this
       hardware in this architecture family, full stop.
    2. MEASURED-ACCEPTANCE: with lambda capped at the best MEASURED
       lambda and the stated draft cost, the reachable ceiling is
       lam_meas / (t_fixed + t_draft). A claim above THIS is disproven
       for every acceptance profile measured on this machine, but would
       become reachable if a drafter with materially higher measured
       acceptance appeared. Say which boundary killed the claim.
    """
    lam_hyp = lambda_hypothetical_max if lambda_hypothetical_max is not None else lambda_measured_max
    structural = model.zero_draft_ceiling(lam_hyp)
    measured_ceiling = model.parallel_drafter_tok_s(lambda_measured_max, t_draft_parallel_ms)

    if claimed_tok_s > structural:
        return ClaimVerdict(
            claimed_tok_s, False, "fixed_round_cost", structural,
            f"claim {claimed_tok_s:g} tok/s exceeds the zero-draft-cost ceiling "
            f"{structural:.1f} tok/s (lambda {lam_hyp:g} / t_fixed {model.t_fixed_ms:.2f} ms) — "
            f"impossible in this architecture family on {model.hardware}",
        )
    if claimed_tok_s > measured_ceiling:
        min_lambda = claimed_tok_s * (model.t_fixed_ms + t_draft_parallel_ms) / 1000.0
        return ClaimVerdict(
            claimed_tok_s, False, "measured_acceptance", measured_ceiling,
            f"claim {claimed_tok_s:g} tok/s needs lambda >= {min_lambda:.2f}/round; "
            f"best measured lambda on this machine is {lambda_measured_max:g} "
            f"(ceiling {measured_ceiling:.1f} tok/s at t_draft {t_draft_parallel_ms:g} ms) — "
            "disproven for measured acceptance profiles; would require a drafter "
            "with materially higher MEASURED acceptance, which does not exist here",
        )
    return ClaimVerdict(
        claimed_tok_s, True, "within_law", measured_ceiling,
        f"claim {claimed_tok_s:g} tok/s is within the measured-acceptance ceiling "
        f"{measured_ceiling:.1f} tok/s",
    )


def speedup_ratio(candidate: MeasuredRate, baseline: MeasuredRate) -> float:
    """Measured speed ratio between two operating points."""
    return candidate.tokens_per_second / baseline.tokens_per_second


def gate_verdict(ratio: float, gate: float) -> str:
    """PASS/FAIL against a PRE-DECLARED gate. The gate never moves."""
    return "PASS" if ratio >= gate else "FAIL"


__all__ = [
    "lambda_per_round", "round_time_ms",
    "RoundCostModel", "fit_round_cost", "derived_round_points",
    "two_point_slope", "contamination_ratio_4b",
    "model_4b_3080ti", "model_27b_pro6000",
    "optimum_k", "marginal_yield_boundary",
    "ClaimVerdict", "claim_feasible",
    "speedup_ratio", "gate_verdict",
]
