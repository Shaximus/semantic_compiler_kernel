"""Tests for the speculative-decode throughput law (calculation layer).

Discipline: every expected value below is a MEASURED receipt value or a
DERIVED value with its method stated in throughput_law.py. Negative
controls prove the checks can fail — a test that cannot fail proves
nothing.
"""

import pytest

from semantic_compiler.expansion.gem_decode import measured as m
from semantic_compiler.expansion.gem_decode import throughput_law as tl


# --- basic physics -----------------------------------------------------------

def test_lambda_per_round_matches_receipts():
    # 27B K6: lambda 4.364 (matches live log "Mean acceptance length: 4.37")
    assert tl.lambda_per_round(6, 0.560606) == pytest.approx(4.3636, abs=1e-3)
    # 4B pilot dflash8: lambda 4.24
    assert tl.lambda_per_round(8, 0.405556) == pytest.approx(4.244, abs=1e-3)


def test_lambda_input_validation():
    with pytest.raises(ValueError):
        tl.lambda_per_round(-1, 0.5)
    with pytest.raises(ValueError):
        tl.lambda_per_round(4, 1.5)


def test_round_time_from_prod_receipt():
    # 27B K6 fp8: T_round = 33.27 ms (from 131.139 tok/s at lambda 4.3636)
    p = m.PROD_27B_K6_FP8
    assert p.round_time_ms == pytest.approx(33.27, abs=0.05)


# --- the OLS fit reproduces the logged 4B model ------------------------------

def test_4b_ols_fit_reproduces_logged_coefficients():
    model = tl.model_4b_3080ti()
    # fleet_state/INFERENCE_ENGINEER_LOG.md: T_round(K) = 9.66 + 1.92*K ms
    assert model.t_fixed_ms == pytest.approx(9.66, abs=0.05)
    assert model.t_step_ms == pytest.approx(1.92, abs=0.02)
    assert model.r_squared > 0.99
    assert model.evidence == m.MEASURED


def test_fit_requires_three_distinct_points():
    with pytest.raises(ValueError):
        tl.fit_round_cost((m.PROD_27B_K6_FP8, m.PROD_27B_K7_FP8))


def test_two_point_slope_is_contaminated_upward():
    """The acceptance-decay contamination is real and measurable: the naive
    two-point slope MUST exceed the full-fit slope. If this ever fails, the
    27B derivation method is invalid and model_27b_pro6000 must be redone."""
    fit = tl.model_4b_3080ti()
    naive = tl.two_point_slope(m.K_SWEEP_4B_INT8_3080TI, 6, 7)
    assert naive == pytest.approx(2.39, abs=0.02)
    assert naive > fit.t_step_ms
    assert tl.contamination_ratio_4b() == pytest.approx(1.245, abs=0.01)


def test_27b_measured_model_within_config():
    """CORRECTED 2026-08-03: the first model on this branch DERIVED t_step
    2.95 ms via a contamination correction; within-config receipts refuted
    it (the 3.67 naive slope was CONFIG MIXING — plain-config K5/6/7 and
    dual-config K4/6 independently agree on ~2.13 ms/step). The model is
    now MEASURED and must reproduce those slopes."""
    model = tl.model_27b_pro6000()
    assert model.t_step_ms == pytest.approx(2.14, abs=0.03)
    assert model.t_fixed_ms == pytest.approx(20.44, abs=0.10)
    assert model.evidence == m.MEASURED
    # the two independent within-config slope estimates agree
    plain = tl.fit_round_cost(m.PLAIN_27B_KSET)
    assert plain.t_step_ms == pytest.approx(2.15, abs=0.02)
    assert plain.r_squared > 0.999
    assert tl.two_point_slope(m.DUAL_27B_KSET, 4, 6) == pytest.approx(2.12, abs=0.02)


def test_27b_model_reproduces_measured_k_optimum():
    """The refuted model predicted a K=4 optimum; measurement says K=6
    (dual config: K4 127.13 < K6 134.17). The corrected model must agree
    with measurement — this test is the regression lock on that fix."""
    model = tl.model_27b_pro6000()
    assert tl.marginal_yield_boundary(model, m.ACCEPTANCE_27B_BY_K) == 6


# --- optimum K and the marginal-yield boundary -------------------------------

def test_measured_optimum_k_4b_is_4_not_6():
    best = tl.optimum_k(m.K_SWEEP_4B_INT8_3080TI)
    assert best.speculative_k == 4
    assert best.tokens_per_second == pytest.approx(207.13, abs=0.01)


def test_model_predicts_the_measured_optimum():
    """Fit + acceptance curve must reproduce the measured argmax (K=4).
    This ties the calculation layer to reality: if the model and the
    measurement disagreed on the optimum, the model would be wrong."""
    model = tl.model_4b_3080ti()
    curve = {p.speculative_k: p.acceptance_rate for p in m.K_SWEEP_4B_INT8_3080TI}
    assert tl.marginal_yield_boundary(model, curve) == 4


def test_27b_over_inversion_measured():
    # K=7 is measured SLOWER than K=6 on the 27B — the over-inversion boundary
    assert m.PROD_27B_K7_FP8.tokens_per_second < m.PROD_27B_K6_FP8.tokens_per_second


def test_negative_control_flat_acceptance_moves_the_boundary():
    """NEGATIVE CONTROL: with a fabricated flat acceptance curve (no decay),
    the marginal-yield boundary must move to the top of the range — proving
    the boundary responds to its input and the K=4 result is not baked in."""
    model = tl.model_4b_3080ti()
    flat = {k: 0.85 for k in range(1, 8)}
    assert tl.marginal_yield_boundary(model, flat) == 7


def test_playbook_80pct_collapse_threshold_is_refuted():
    """Production runs at its measured single-stream optimum with 51-56%
    acceptance. A flat >=80% collapse rule would declare the optimum
    collapsed — the rule, not the rig, is wrong."""
    assert m.PROD_27B_K6_FP8.acceptance_rate < 0.60
    prod_optimal_k = 6  # measured: K6 131.139 > K7 123.72
    assert m.PROD_27B_K6_FP8.speculative_k == prod_optimal_k


# --- round split and ceilings ------------------------------------------------

def test_serial_draft_fraction_at_k6():
    """4B: 54.4% (clean sweep). 27B: 38.6% — NOT the log's '53-55% on both
    scales', which was an artifact of the config-confounded slope. The two
    scales genuinely differ: the 27B round is verify-dominated."""
    assert tl.model_4b_3080ti().serial_draft_fraction(6) == pytest.approx(0.544, abs=0.01)
    assert tl.model_27b_pro6000().serial_draft_fraction(6) == pytest.approx(0.386, abs=0.01)


def test_27b_perfect_acceptance_ceiling_at_k6():
    """The 'architecture ceiling ~207-211 tok/s': serial-MTP at K=6 with
    every draft token accepted."""
    ceiling = tl.model_27b_pro6000().perfect_acceptance_ceiling(6)
    assert 207.0 <= ceiling <= 211.0


def test_bf16_fp8_round_ratio():
    ratio = m.PROD_27B_K6_FP8.tokens_per_second / m.PROD_27B_K6_BF16.tokens_per_second
    assert ratio == pytest.approx(1.476, abs=0.005)


# --- claim feasibility: the playbook refutation ------------------------------

def _claim(model, tok_s, lam_meas=4.571, lam_hyp=7.0, t_draft=3.0):
    return tl.claim_feasible(model, tok_s, lam_meas, lam_hyp, t_draft)


def test_playbook_550_700_dies_on_fixed_round_cost():
    """The playbook's 'credible single-stream target'. The kill is
    STRUCTURAL: even a free drafter at lambda 7 cannot pass 342.5 tok/s.
    (The corrected 27B model made this kill STRONGER: the superseded
    model's bound was 449.6.)"""
    model = tl.model_27b_pro6000()
    for claim in (400.0, 500.0, 550.0, 700.0, 850.0, 1000.0):
        v = _claim(model, claim)
        assert not v.feasible
        assert v.binding_constraint == "fixed_round_cost"
        assert v.binding_number == pytest.approx(342.5, abs=1.0)


def test_290_and_211_die_on_measured_acceptance_not_structure():
    """Below the structural bound the kill is acceptance-limited: 290 (the
    historical Cospri floor) and 211 (the ceiling-conversion target) both
    need lambda beyond anything measured on this machine. The distinction
    matters: a drafter with materially higher MEASURED lambda would make
    211 reachable — that is exactly the DFlash-27B open question."""
    model = tl.model_27b_pro6000()
    for claim in (290.0, 211.0):
        v = _claim(model, claim)
        assert not v.feasible
        assert v.binding_constraint == "measured_acceptance"
        assert v.binding_number == pytest.approx(195.0, abs=1.0)


def test_lambda_required_for_211_is_computable():
    """The 211 conversion requirement, computed not asserted: lambda >=
    ~4.95 per round at t_draft 3 ms. Measured MTP lambda: 4.36-4.57.
    dflash8 4B analog: 4.24. z-lab 27B claim: tau 7.5-8.9 (UNVERIFIED)."""
    model = tl.model_27b_pro6000()
    lam_needed = 211.0 * (model.t_fixed_ms + 3.0) / 1000.0
    assert lam_needed == pytest.approx(4.95, abs=0.03)
    assert model.parallel_drafter_tok_s(lam_needed, 3.0) == pytest.approx(211.0, abs=0.5)


def test_measured_production_number_is_feasible():
    model = tl.model_27b_pro6000()
    v = _claim(model, m.PROD_27B_K6_FP8.tokens_per_second)
    assert v.feasible


def test_negative_control_hypothetical_lambda_can_rescue_a_claim():
    """NEGATIVE CONTROL: granting a fabricated lambda_hypothetical_max=20
    must make 550 pass the structural bound (and fail only on measured
    acceptance). Proves the verdict depends on its stated assumptions
    rather than always rejecting big numbers."""
    model = tl.model_27b_pro6000()
    v = tl.claim_feasible(model, 550.0, lambda_measured_max=4.571,
                          lambda_hypothetical_max=20.0, t_draft_parallel_ms=3.0)
    assert not v.feasible
    assert v.binding_constraint == "measured_acceptance"  # not fixed_round_cost


def test_parallel_drafter_projection_band():
    """The log projected ~190-325 tok/s (lambda 3.5-7, t_draft 3-4 ms) on
    the confounded model. Recomputed on the MEASURED model the band is
    ~143-299 — the parallel-drafter upside was OVERSTATED because the
    27B fixed round cost is larger than the confounded slope implied.
    Corrected numbers, stated as the correction they are."""
    model = tl.model_27b_pro6000()
    low = model.parallel_drafter_tok_s(3.5, 4.0)   # pessimistic corner
    high = model.parallel_drafter_tok_s(7.0, 3.0)  # optimistic corner
    assert low == pytest.approx(143.2, abs=2.0)
    assert high == pytest.approx(298.6, abs=3.0)
    # 211 sits inside the corrected band -> reachable only with lambda ~5+
    assert low < 211.0 < high


# --- the DFlash gate: pre-declared, never moved ------------------------------

def test_dflash_gate_verdict_is_an_honest_fail():
    by_label = {p.label: p for p in m.DFLASH_PILOT_4B}
    ratio = tl.speedup_ratio(by_label["4B-026-dflash8"], by_label["4B-026-mtp4"])
    assert ratio == pytest.approx(1.3615, abs=0.001)
    assert tl.gate_verdict(ratio, m.DFLASH_GATE_RATIO_VS_BEST_MTP) == "FAIL"


def test_gate_arithmetic_control():
    """Control that the gate comparison works in both directions (this is
    arithmetic verification, NOT a lowered goalpost — the declared gate
    stays 1.4)."""
    assert tl.gate_verdict(1.41, 1.4) == "PASS"
    assert tl.gate_verdict(1.39, 1.4) == "FAIL"


# --- measured registry hygiene ----------------------------------------------

def test_every_measured_rate_has_hardware_and_receipt():
    for p in m.all_measured_rates():
        assert p.hardware, p.label
        assert p.receipt, p.label
        assert p.evidence == m.MEASURED, p.label


def test_claims_are_never_labelled_measured():
    """Playbook claims stay CLAIMED with an explicit disposition — a claim
    must never silently upgrade itself to MEASURED."""
    for c in (m.PLAYBOOK_BASELINE_82, m.PLAYBOOK_CREDIBLE_SINGLE,
              m.PLAYBOOK_CEILING_SINGLE, m.COMMUNITY_400_500):
        assert c.evidence == m.CLAIMED
        assert c.status and c.status != "UNTESTED"
