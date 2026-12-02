"""Checks of the public mathematical illustrations and their explicit bounds."""
import math
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import fixtures as F  # noqa: E402


class PublicFixtures(unittest.TestCase):
    def test_fixed_and_dependent_objectives(self):
        result = F.objective()
        fixed = result["fixed_chi_and_delta"]
        self.assertTrue(fixed["slope_equals_chi"])
        self.assertEqual(fixed["argmax_omega"], 1.0)
        self.assertFalse(fixed["interior_maximum"])
        self.assertEqual(list(result["argmax_under_example_dependencies"].values()), [0.5, 0.6667, 1.0])
        interval = result["illustrative_interval"]
        self.assertEqual(interval["sum"], 1.0)
        self.assertTrue(interval["symmetric_about_one_half"])
        self.assertEqual(interval["square_roots"], [round(math.sqrt(0.06), 4), round(math.sqrt(0.94), 4)])

    def test_variance_equivalence_and_singular_boundary(self):
        result = F.correlation()
        self.assertTrue(result["matches_covariance_quadratic_form_on_grid"])
        self.assertEqual(result["grid_points"], 20)
        self.assertAlmostEqual(result["N_33"]["rho_0_sd_over_sigma"], 1 / math.sqrt(33), places=12)
        self.assertAlmostEqual(result["N_33"]["rho_0_5_sd_over_sigma"], math.sqrt(17 / 33), places=12)
        self.assertTrue(result["monte_carlo_N_33_rho_0_5"]["within_1_percent_of_formula"])
        effective = result["effective_independent_count"]
        self.assertEqual((effective["N_33_rho_0_5"], effective["N_8_rho_0_5"], effective["N_33_rho_1"]), (1.941, 1.778, 1.0))
        self.assertLess(effective["N_1000000_rho_0_5"], effective["one_over_rho_at_0_5"])
        boundary = result["negative_correlation"]
        self.assertEqual(boundary["lowest_possible_rho_for_N_33"], -1 / 32)
        self.assertEqual(boundary["variance_of_mean_there"], 0.0)
        self.assertIsNone(boundary["finite_variance_equivalent_count_at_boundary"])

    def test_antiphase_is_ordered_despite_first_harmonic_zero(self):
        clusters = F.antiphase()["two_locked_clusters"]
        self.assertEqual(clusters, {"R_first_harmonic": 0.0, "R_second_harmonic": 1.0})

    def test_component_map_is_many_to_one_on_declared_grid(self):
        result = F.compression()
        self.assertEqual(result["psi_of_(0.8, 0.5, 0.1)"], 0.3)
        self.assertEqual(result["psi_of_(0.5, 0.8, 0.1)"], 0.3)
        self.assertEqual(result["triples_on_a_tenths_grid_with_psi_0_3"], 19)

    def test_uniform_positive_weight_rescaling(self):
        result = F.laplacian_scaling()
        self.assertEqual(result["ratio_after_scaling_all_weights"], {"0.5": 0.5, "3.0": 3.0, "10.0": 10.0})
        self.assertEqual(set(result["normalized_laplacian_lambda2_ratio"].values()), {1.0})
        self.assertTrue(result["edge_pattern_unchanged_by_scaling"])

    def test_noise_controls_have_different_estimators(self):
        result = F.noise_controls()
        self.assertTrue(result["negative_control"]["mse_within_0_001_of_noise_variance"])
        self.assertGreater(result["negative_control"]["mse"], 0)
        self.assertEqual(result["positive_control"]["uniform_noise_bounds"], [-0.5, 0.5])
        self.assertEqual(result["positive_control"]["error_without_noise"], 0.3)
        self.assertLess(result["positive_control"]["error_with_noise"], 0.001)

    def test_three_schedule_rankings_depend_on_metric(self):
        result = F.schedules()
        self.assertEqual(len(result["objective_A_largest_minimum_gap_between_updates"]), 3)
        self.assertFalse(result["same_schedule_best_for_both"])
        self.assertIn("periodic", result["best_for_objective_A"])
        self.assertIn("golden ratio", result["best_for_objective_B"])

    def test_scalar_delay_gain_tradeoff(self):
        result = F.delay_stability()
        self.assertEqual(result["stable_cases_with_nonzero_delay"], ["gain 0.5, delay 1", "gain 0.5, delay 2"])
        for delay in (1, 2):
            self.assertLess(result["results"][f"gain 0.5, delay {delay}"]["spectral_radius"], 1)
            self.assertGreater(result["results"][f"gain 1.5, delay {delay}"]["spectral_radius"], 1)

    def test_tautology_dependency_directions_are_distinct(self):
        result = F.tautology()
        self.assertEqual(result["delta_defined_as"], "chi * Omega - Psi")
        self.assertLess(result["largest_violation_of_the_master_relation"], result["absolute_tolerance"])
        other = result["psi_defined_from_inputs"]
        self.assertEqual(other["psi_defined_as"], "chi * Omega - Delta")
        self.assertTrue(other["holds_for_every_triple"])
        self.assertEqual(other["triples"], 10000)

    def test_standard_reset_scale(self):
        result = F.landauer()
        self.assertEqual(result["boltzmann_constant_J_per_K"], 1.380649e-23)
        self.assertTrue(math.isclose(result["k_B_T_ln2_joules"], 2.871e-21, rel_tol=1e-3))
        self.assertIn("initial energy landscape restored", result["per"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
