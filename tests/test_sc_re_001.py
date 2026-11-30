"""Deterministic reference and fault-injection tests for SC-RE-001."""
from dataclasses import replace
import math
import unittest

from semantic_compiler.expansion.consciousness.residual_equilibrium import (
    ControlInput, ConfusionCounts, ReviewInput, assess_review, assess_revocation,
    driven_state, estimate_prevalence, expected_flag_rate, fixed_point,
    mutation_report, persistence, simulate, uniform_upper_bound,
)


class RecurrenceTests(unittest.TestCase):
    def test_closed_decay(self):
        self.assertAlmostEqual(driven_state(.5, .5, 0, 8), .5 / 256)

    def test_driven_fixed_point(self):
        for q, target in ((.5, .02), (.8, .05), (.95, .2)):
            with self.subTest(q=q):
                self.assertAlmostEqual(fixed_point(q, .01)["value"], target)
                self.assertAlmostEqual(driven_state(.5, q, .01, 1000), target)

    def test_noncontractive_cases(self):
        self.assertEqual(fixed_point(1, 0)["kind"], "CONTINUUM")
        self.assertIsNone(fixed_point(1, .01)["value"])
        self.assertAlmostEqual(driven_state(.5, 1, .01, 12), .62)

    def test_coupling_and_outage(self):
        self.assertEqual(persistence(0, 1), 1)
        self.assertEqual(persistence(1, 0), 1)
        normal, outage = ControlInput(1, 1, .01), ControlInput(1, 0, .01)
        trace = simulate(.5, [normal]*12 + [outage]*12 + [normal]*16)
        self.assertEqual(len(trace), 41)
        self.assertAlmostEqual(trace[12], .0201171875)
        self.assertAlmostEqual(trace[24], .1401171875)
        self.assertAlmostEqual(trace[40], .02, places=5)

    def test_uniform_bound(self):
        controls = [ControlInput(1, .8, .01), ControlInput(1, 1, .005)]*10
        for n, d in enumerate(simulate(.5, controls)):
            self.assertLessEqual(d, uniform_upper_bound(.5, .6, .01, n) + 1e-12)
        with self.assertRaises(ValueError):
            uniform_upper_bound(.5, 1, .01, 5)

    def test_no_implicit_saturation(self):
        self.assertEqual(driven_state(1, 1, 1, 2), 3)

    def test_invalid_inputs(self):
        for q in (math.nan, math.inf, -.1, 1.1, True):
            with self.subTest(q=q), self.assertRaises(ValueError):
                driven_state(.5, q, .01, 1)
        with self.assertRaises(ValueError):
            driven_state(.5, .5, .01, -1)
        with self.assertRaises(ValueError):
            persistence(1, 1, 0)


class MeasurementTests(unittest.TestCase):
    def test_compression_counterexample(self):
        full = ConfusionCounts(18, 8, 72, 2).metrics()
        lossy = ConfusionCounts(10, 8, 72, 10).metrics()
        self.assertEqual(full["specificity"], lossy["specificity"])
        self.assertLess(lossy["sensitivity"], full["sensitivity"])
        self.assertLess(lossy["flag_rate"], full["flag_rate"])

    def test_blind_detector(self):
        self.assertEqual(expected_flag_rate(.5, 0, 1), 0)
        self.assertIsNone(estimate_prevalence(0, 0, 1)["estimate"])
        self.assertIsNone(ConfusionCounts(0, 0, 0, 0).metrics()["sensitivity"])

    def test_conditional_inversion(self):
        flag = expected_flag_rate(.2, .9, .9)
        self.assertAlmostEqual(flag, .26)
        self.assertAlmostEqual(estimate_prevalence(flag, .9, .9)["estimate"], .2)
        self.assertEqual(estimate_prevalence(0, .9, .9)["status"], "INCOMPATIBLE_CALIBRATION")

    def test_invalid_counts(self):
        with self.assertRaises(ValueError):
            ConfusionCounts(True, 0, 0, 0)


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.review = ReviewInput("p", "a", "e", "u", "test:one", "record:one",
                                  True, True, True, True, True)

    def test_reference_pass_never_grants_authority(self):
        result = assess_review(self.review)
        self.assertEqual(result["status"], "REFERENCE_CHECK_PASS")
        self.assertFalse(result["grants_authority"])
        self.assertFalse(result["identities_independently_verified"])

    def test_role_collision(self):
        for role in ("approver", "enforcer", "auditor"):
            with self.subTest(role=role):
                result = assess_review(replace(self.review, **{role: "p"}))
                self.assertIn("ROLE_COLLISION", result["reasons"])

    def test_independent_veto(self):
        result = assess_review(replace(self.review, unresolved_veto=True))
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        self.assertEqual(result["action_scope"], "test:one")
        self.assertIn("UNRESOLVED_VETO", result["reasons"])

    def test_consent_exit_evidence_and_scope(self):
        for field in ("scope_authorized", "affected_party_consent", "meaningful_exit",
                      "identities_verified", "record_integrity_checked"):
            with self.subTest(field=field):
                self.assertEqual(assess_review(replace(self.review, **{field: False}))["status"], "REVIEW_REQUIRED")

    def test_revocation_no_fail_open(self):
        for revoked, fresh, authenticated in ((None, True, True), (False, False, True), (False, True, False)):
            result = assess_revocation(revoked=revoked, fresh=fresh, authenticated=authenticated)
            self.assertEqual(result["status"], "REVIEW_REQUIRED")
            self.assertFalse(result["grants_authority"])
        self.assertEqual(assess_revocation(revoked=True, fresh=True, authenticated=True)["status"], "REVOKED")
        self.assertFalse(assess_revocation(revoked=False, fresh=True, authenticated=True)["grants_authority"])

    def test_mutation_denominator(self):
        result = mutation_report(killed=9, survived=1, equivalent=2, invalid=1, unexecuted=3)
        self.assertEqual(result["total"], 16)
        self.assertEqual(result["score"], .9)
        self.assertFalse(result["comprehensive_correctness_proven"])
        self.assertIsNone(mutation_report(killed=0, survived=0)["score"])


if __name__ == "__main__":
    unittest.main()
