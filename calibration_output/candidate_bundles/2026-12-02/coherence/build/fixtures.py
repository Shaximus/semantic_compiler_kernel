"""Public, seeded numerical illustrations for coherence candidates.

All inputs are declared in this module. No attachment, conversation, reviewer
record or private seed is read. These finite examples do not validate a source
artifact, a deployed agent system or a natural-language compiler expectation.
"""
from __future__ import annotations

import math

import numpy as np

SEED = 20261202


# ------------------------------------------------------------ CHECK-OBJECTIVE (C07)
def objective() -> dict:
    omega = np.linspace(0.0, 1.0, 10001)
    chi, delta = 0.8, 0.1
    psi = chi * omega - delta
    slope = np.diff(psi) / np.diff(omega)

    def argmax(values):
        return round(float(omega[int(np.argmax(values))]), 4)

    low, high = 0.06, 0.94
    return {
        "fixed_chi_and_delta": {"chi": chi, "delta": delta, "slope_min": round(float(slope.min()), 9),
                                "slope_max": round(float(slope.max()), 9), "slope_equals_chi": bool(np.allclose(slope, chi)),
                                "argmax_omega": argmax(psi), "interior_maximum": 0.0 < argmax(psi) < 1.0},
        "argmax_under_example_dependencies": {
            "chi(Omega) = 0.8 * (1 - Omega), Delta fixed": argmax(0.8 * (1 - omega) * omega - delta),
            "chi fixed, Delta(Omega) = 0.6 * Omega^2": argmax(chi * omega - 0.6 * omega ** 2),
            "chi fixed, Delta(Omega) = 0.3 * Omega^2": argmax(chi * omega - 0.3 * omega ** 2)},
        "illustrative_interval": {"low": low, "high": high, "sum": round(low + high, 10),
                                          "symmetric_about_one_half": math.isclose(low + high, 1.0),
                                          "square_roots": [round(math.sqrt(low), 4), round(math.sqrt(high), 4)]},
    }


# ------------------------------------------------------------ CHECK-CORRELATION (C02, C01)
def _var_of_mean(n: int, rho: float) -> float:
    cov = np.full((n, n), rho); np.fill_diagonal(cov, 1.0)
    w = np.full(n, 1.0 / n)
    return float(w @ cov @ w)


def correlation() -> dict:
    def formula(n, rho):
        return rho + (1 - rho) / n

    def n_eff(n, rho):
        denominator = 1 + (n - 1) * rho
        return None if denominator == 0 else n / denominator

    grid = [(n, rho) for n in (2, 8, 33, 100) for rho in (0.0, 0.2, 0.5, 0.9, 1.0)]
    exact = all(math.isclose(_var_of_mean(n, r), formula(n, r), rel_tol=1e-12, abs_tol=1e-12) for n, r in grid)
    rng = np.random.default_rng(SEED)
    n, rho, draws = 33, 0.5, 400_000
    shared = rng.standard_normal(draws)[:, None]
    own = rng.standard_normal((draws, n))
    errors = math.sqrt(rho) * shared + math.sqrt(1 - rho) * own
    simulated_sd = float(errors.mean(axis=1).std())
    rho_min = -1.0 / (n - 1)
    return {
        "formula_tested": "Var(mean) / sigma^2 = rho + (1 - rho) / N",
        "matches_covariance_quadratic_form_on_grid": exact, "grid_points": len(grid),
        "N_33": {"rho_0_sd_over_sigma": math.sqrt(formula(33, 0.0)), "rho_0_5_sd_over_sigma": math.sqrt(formula(33, 0.5)),
                 "rho_0_5_large_N_limit": math.sqrt(0.5)},
        "monte_carlo_N_33_rho_0_5": {"draws": draws, "sd_over_sigma": round(simulated_sd, 4),
                                     "within_1_percent_of_formula": abs(simulated_sd - math.sqrt(formula(33, 0.5))) < 0.01 * math.sqrt(formula(33, 0.5))},
        "effective_independent_count": {"formula_tested": "N_eff = N / (1 + (N - 1) * rho)",
                                        "N_33_rho_0_5": round(n_eff(33, 0.5), 3), "N_8_rho_0_5": round(n_eff(8, 0.5), 3),
                                        "N_8_rho_0_2": round(n_eff(8, 0.2), 3), "N_33_rho_1": n_eff(33, 1.0),
                                        "N_1000000_rho_0_5": round(n_eff(10 ** 6, 0.5), 6), "one_over_rho_at_0_5": 1 / 0.5},
        "negative_correlation": {"lowest_possible_rho_for_N_33": round(rho_min, 6),
                                 "variance_of_mean_there": round(abs(_var_of_mean(33, rho_min)), 12),
                                 "finite_variance_equivalent_count_at_boundary": n_eff(33, rho_min),
                                 "variance_of_mean_at_rho_0": round(_var_of_mean(33, 0.0), 6)},
        "assumptions": ["arithmetic mean", "equal finite nonzero variances", "one common admissible pairwise correlation"],
    }


# ------------------------------------------------------------ CHECK-ANTIPHASE (C01)
def antiphase() -> dict:
    theta = 0.7
    phases = np.array([theta] * 50 + [theta + math.pi] * 50)
    rng = np.random.default_rng(SEED)
    random_phases = rng.uniform(0, 2 * math.pi, 100)
    r = lambda p, k: round(float(abs(np.exp(1j * k * p).mean())), 12 if p is phases else 3)
    return {"two_locked_clusters": {"R_first_harmonic": r(phases, 1), "R_second_harmonic": r(phases, 2)},
            "100_random_phases": {"R_first_harmonic": r(random_phases, 1), "R_second_harmonic": r(random_phases, 2)}}


# ------------------------------------------------------------ CHECK-COMPRESSION (C08)
def compression() -> dict:
    a = round(0.8 * 0.5 - 0.1, 10); b = round(0.5 * 0.8 - 0.1, 10)
    same = [(c / 10, o / 10, d / 10) for c in range(1, 11) for o in range(1, 11) for d in range(0, 11) if c * o - 10 * d == 30]
    return {"psi_of_(0.8, 0.5, 0.1)": a, "psi_of_(0.5, 0.8, 0.1)": b, "equal": a == b,
            "triples_on_a_tenths_grid_with_psi_0_3": len(same), "examples": same[:6]}


# ------------------------------------------------------------ CHECK-SCALING (C08)
def laplacian_scaling() -> dict:
    rng = np.random.default_rng(SEED)
    n = 12
    w = np.triu(rng.uniform(0.2, 1.0, (n, n)) * (rng.uniform(size=(n, n)) < 0.45), 1)
    for i in range(n - 1):
        w[i, i + 1] = max(w[i, i + 1], 0.3)
    w = w + w.T

    def lam2(weights, normalized=False):
        deg = weights.sum(axis=1); lap = np.diag(deg) - weights
        if normalized:
            s = np.diag(1 / np.sqrt(deg)); lap = s @ lap @ s
        return float(np.sort(np.linalg.eigvalsh(lap))[1])

    base = lam2(w); scales = (0.5, 3.0, 10.0)
    return {"nodes": n, "edges": int((w > 0).sum() // 2), "lambda2": round(base, 6),
            "ratio_after_scaling_all_weights": {str(a): round(lam2(a * w) / base, 9) for a in scales},
            "normalized_laplacian_lambda2_ratio": {str(a): round(lam2(a * w, True) / lam2(w, True), 9) for a in scales},
            "edge_pattern_unchanged_by_scaling": all(bool(((a * w > 0) == (w > 0)).all()) for a in scales)}


# ------------------------------------------------------------ noise controls (C06)
def noise_controls() -> dict:
    rng = np.random.default_rng(SEED)
    draws, s = 400_000, 0.3
    eps = rng.normal(0.0, 0.2, draws)
    mse_added_noise = float(((s + eps - s) ** 2).mean())
    threshold = 0.5
    silent = float((np.full(draws, s) > threshold).mean())
    dither = rng.uniform(-0.5, 0.5, draws)
    dithered = float(((s + dither) > threshold).mean())
    return {"negative_control": {"task": "report an exactly known signal", "noise_sd": 0.2, "draws": draws,
                                 "mse": round(mse_added_noise, 5), "mse_within_0_001_of_noise_variance": abs(mse_added_noise - 0.04) < 0.001},
            "positive_control": {"task": "estimate a signal of 0.3 through a detector that only reports whether its input exceeds 0.5",
                                 "draws": draws, "uniform_noise_bounds": [-0.5, 0.5],
                                 "estimate_without_noise": silent, "error_without_noise": round(abs(silent - s), 4),
                                 "estimate_with_uniform_noise": round(dithered, 6), "error_with_noise": round(abs(dithered - s), 6)}}


# ------------------------------------------------------------ schedules (C06)
def schedules() -> dict:
    phi = (1 + math.sqrt(5)) / 2
    horizon = 2000.0

    def min_gap(period_b, offset):
        b = offset + period_b * np.arange(int(horizon / period_b))
        return float(np.abs(b - np.round(b)).min())

    def distinct_relative_phases(period_b, offset):
        b = offset + period_b * np.arange(200)
        return int(len(np.unique(np.round(b % 1.0, 9))))

    rows = {"periods 1 and 2, offset 0.5 (periodic)": (2.0, 0.5), "periods 1 and 1.5, offset 0.25 (periodic)": (1.5, 0.25),
            "periods 1 and golden ratio, offset 0.5": (phi, 0.5)}
    a = {k: round(min_gap(*v), 5) for k, v in rows.items()}
    b = {k: distinct_relative_phases(*v) for k, v in rows.items()}
    return {"objective_A_largest_minimum_gap_between_updates": a, "best_for_objective_A": max(a, key=a.get),
            "objective_B_distinct_relative_phases_in_200_updates": b, "best_for_objective_B": max(b, key=b.get),
            "same_schedule_best_for_both": max(a, key=a.get) == max(b, key=b.get)}


# ------------------------------------------------------------ delay (C04)
def delay_stability() -> dict:
    def radius(k, d):
        size = d + 1
        m = np.zeros((size, size)); m[0, 0] = 1.0; m[0, d] -= k
        for i in range(1, size):
            m[i, i - 1] = 1.0
        return float(np.abs(np.linalg.eigvals(m)).max())

    table = {f"gain {k}, delay {d}": {"spectral_radius": round(radius(k, d), 4), "stable": radius(k, d) < 1.0}
             for k in (0.5, 1.5) for d in (0, 1, 2)}
    return {"system": "x[t+1] = x[t] - k * x[t-d]", "results": table,
            "stable_cases_with_nonzero_delay": sorted(k for k, v in table.items() if v["stable"] and not k.endswith("delay 0"))}


# ------------------------------------------------------------ tautology (C03)
def tautology() -> dict:
    rng = np.random.default_rng(SEED)
    chi, omega, psi = (rng.uniform(-100, 100, 10_000) for _ in range(3))
    delta = chi * omega - psi                                  # Delta defined as the residual
    worst = float(np.abs(psi - (chi * omega - delta)).max())
    # Test the other dependency direction separately: define Psi from the
    # three inputs rather than deriving Delta as a residual.
    free_delta = rng.uniform(-100, 100, 10_000)
    defined_psi = chi * omega - free_delta
    direct_worst = float(np.abs(defined_psi - (chi * omega - free_delta)).max())
    return {"triples": 10_000, "values_drawn_from": "uniform(-100, 100)", "delta_defined_as": "chi * Omega - Psi",
            "absolute_tolerance": 1e-9,
            "largest_violation_of_the_master_relation": worst, "holds_for_every_triple": worst < 1e-9,
            "psi_defined_from_inputs": {"triples": 10_000, "psi_defined_as": "chi * Omega - Delta",
                                        "values_drawn_from": "uniform(-100, 100)", "absolute_tolerance": 1e-9,
                                        "largest_violation_of_the_master_relation": direct_worst,
                                        "holds_for_every_triple": direct_worst < 1e-9}}


# ------------------------------------------------------------ Landauer scale (C05)
def landauer() -> dict:
    k_b = 1.380649e-23                      # J/K, exact by SI definition
    return {"boltzmann_constant_J_per_K": k_b, "temperature_K": 300.0, "k_B_T_ln2_joules": k_b * 300.0 * math.log(2),
            "per": "initially unbiased symmetric bit reset isothermally with the initial energy landscape restored"}


ALL = {"objective": objective, "correlation": correlation, "antiphase": antiphase, "compression": compression,
       "laplacian_scaling": laplacian_scaling, "noise_controls": noise_controls, "schedules": schedules,
       "delay_stability": delay_stability, "tautology": tautology, "landauer": landauer}
