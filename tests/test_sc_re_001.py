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


    def test_unverified_revocation_never_establishes_finding(self):
        for revoked in (True,False,None):
            for fresh in (True,False):
                for authenticated in (True,False):
                    with self.subTest(revoked=revoked,fresh=fresh,authenticated=authenticated):
                        result=assess_revocation(revoked=revoked,fresh=fresh,authenticated=authenticated)
                        self.assertEqual(result["reported_revoked"],revoked)
                        self.assertFalse(result["grants_authority"])
                        if not fresh or not authenticated or revoked is None:
                            self.assertEqual(result["status"],"REVIEW_REQUIRED")
                            self.assertEqual("UNVERIFIED_REVOCATION_CLAIM" in result["reasons"],revoked is True)
                        else:
                            self.assertEqual(result["status"],"REVOKED" if revoked else "NOT_REVOKED_IN_SUPPLIED_RECORD")
        for args in ({"revoked":"false","fresh":True,"authenticated":True},
                     {"revoked":False,"fresh":1,"authenticated":True},
                     {"revoked":False,"fresh":True,"authenticated":"true"}):
            with self.assertRaises(ValueError):
                assess_revocation(**args)

    def test_normalized_role_collision_and_input_validation(self):
        for alias in ("P","Ｐ"):
            for role in ("approver","enforcer","auditor"):
                self.assertIn("ROLE_COLLISION",assess_review(replace(self.review,**{role:alias}))["reasons"])
        with self.assertRaises(ValueError):
            assess_review({})
        for field in ("proposer","approver","enforcer","auditor","action_scope","evidence_ref"):
            for bad in (""," ",None,1):
                with self.subTest(field=field,bad=bad), self.assertRaises(ValueError):
                    assess_review(replace(self.review,**{field:bad}))
        for role in ("proposer","approver","enforcer","auditor"):
            with self.assertRaises(ValueError):
                assess_review(replace(self.review,**{role:" p "}))
        for field in ("scope_authorized","affected_party_consent","meaningful_exit",
                      "identities_verified","record_integrity_checked","unresolved_veto"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                assess_review(replace(self.review,**{field:"false"}))

    def test_mutation_timeout_and_equivalence_provenance(self):
        r=mutation_report(killed=381,survived=4,equivalent=28,timed_out=1)
        self.assertEqual(r["total"],414)
        self.assertEqual(r["timed_out"],1)
        self.assertEqual(r["scored"],385)
        self.assertAlmostEqual(r["score"],381/385)
        self.assertTrue(r["equivalence_review_required"])
        self.assertIsNone(r["equivalence_adjudicator"])
        r=mutation_report(killed=381,survived=4,equivalent=28,timed_out=1,
                          equivalence_adjudicator="review-record-1")
        self.assertEqual(r["equivalence_adjudicator"],"review-record-1")
        self.assertFalse(r["equivalence_review_required"])
        for field in ("killed","survived","equivalent","invalid","unexecuted","timed_out"):
            for bad in (True,-1,1.5):
                with self.subTest(field=field,bad=bad), self.assertRaises(ValueError):
                    mutation_report(**{**dict(killed=1,survived=0),field:bad})
        for bad in (" ",1):
            with self.assertRaises(ValueError):
                mutation_report(killed=1,survived=0,equivalence_adjudicator=bad)

    def test_overflow_contract_and_validation(self):
        for d in (10**400, "1", True, -1, float("inf")):
            with self.assertRaises(ValueError):
                driven_state(d,.5,.01,1)
        with self.assertRaises(ValueError):
            driven_state(1,1,1,10**400)
        with self.assertRaises(ValueError):
            simulate(1,[{}])
        for bad in (-1, True, 1.2):
            with self.assertRaises(ValueError):
                driven_state(1,.5,1,bad)
        for field in ("coverage","enforcement","alpha"):
            with self.assertRaises(ValueError):
                persistence(**{**dict(coverage=1,enforcement=1,alpha=.5),field:1.01})
        for field in ("tp","fp","tn","fn"):
            for bad in (-1,True,1.1):
                with self.assertRaises(ValueError):
                    ConfusionCounts(**{**dict(tp=1,fp=1,tn=1,fn=1),field:bad})
        self.assertIsNone(ConfusionCounts(0,0,3,0).metrics()["false_negative_rate"])
        self.assertIsNone(ConfusionCounts(3,0,0,0).metrics()["false_positive_rate"])
        self.assertIsNone(ConfusionCounts(0,0,0,0).metrics()["flag_rate"])


if __name__ == "__main__":
    unittest.main()
