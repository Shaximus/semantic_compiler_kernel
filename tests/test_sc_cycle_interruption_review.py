"""SC-CIRCUS-001 / SC-EXIT-001: regressions from the RC6 implementation review.

Each test pins a condition that no test noticed when it was switched off, or a
behaviour changed in response to the review (G1: accountability record optional;
G2: named and optionally time-checked order; G3: negative review has its own status).
"""
from dataclasses import replace
import unittest

from semantic_compiler.expansion.consciousness.cycle_interruption import (
    ScopedFinding, PolicyContext, PolicyObservation, ExitContext, PeacefulOption,
    assess_authority_transition, assess_sovereign_disengagement,
)
from semantic_compiler.expansion.consciousness.purpose_preservation import (
    GrantSnapshot, PermissionScope,
)

EXIT_FINDINGS = ("availability", "safety", "agency", "obligations")
RESULT_KEYS = ("safety_status", "exit_findings", "obligations_status", "comparison_status",
               "gain_exact", "best_comparator_refs", "excluded_options", "unresolved_options")


class _Fixture(unittest.TestCase):
    def setUp(self):
        self.context = PolicyContext("policy:review", "review workflow", "service users",
                                     "matched exposure and windows", "MMP-0.3.0")
        self.before = PolicyObservation("before", self.context, "A", (2,) * 8,
                                        ("PASS", "FAIL", "PASS", "PASS", "PASS"), ("ESTABLISHED",) * 5,
                                        True, "record:1", 100)
        self.after = replace(self.before, observation_ref="after", authority="B", approval_count=10000)
        self.corrected = replace(self.after, gates=("PASS",) * 5)
        self.mechanism = ScopedFinding("after", "PASS", "ESTABLISHED", "mechanism:review")
        self.exit_context = ExitContext("interaction:1", "safe project handoff", "service users", "one day",
                                        "same resource budget", "unmet support needs", "count", "EXPECTED")

        def option(ref, kind, need):
            f = ScopedFinding(ref, "PASS", "ESTABLISHED", ref + ":record")
            return PeacefulOption(ref, kind, self.exit_context, f, f, f, f, need, "ESTABLISHED", ref + ":metric")
        self.exit = option("exit", "DISENGAGE", 2)
        self.pause = option("pause", "PAUSE", 4)
        self.mediation = option("mediated", "MEDIATED_CONTINUATION", 3)
        self.accountability = ScopedFinding("interaction:1", "PASS", "ESTABLISHED", "followup:1")

    def transition(self, **changes):
        return assess_authority_transition(**{**dict(before=self.before, after=self.after,
                                                     mechanism_review=self.mechanism), **changes})

    def assess_exit(self, **changes):
        return assess_sovereign_disengagement(**{**dict(
            exit_option=self.exit, alternatives=(self.pause, self.mediation),
            accountability_plan=self.accountability), **changes})


class ExitAssessmentReviewTests(_Fixture):
    def test_exit_plan_with_an_established_failure_gets_no_favourable_comparison(self):
        self.assertEqual(self.assess_exit()["comparison_status"], "LOWER_REMAINING_NEED")
        for field in EXIT_FINDINGS:
            with self.subTest(field=field):
                bad = replace(self.exit, **{field: ScopedFinding("exit", "FAIL", "ESTABLISHED", "exit:record")})
                r = self.assess_exit(exit_option=bad)
                self.assertEqual(r["comparison_status"], "EXIT_PLAN_REVIEW_REQUIRED")
                self.assertIsNone(r["gain_exact"])
                self.assertEqual(r["best_comparator_refs"], ())

    def test_exit_plan_with_an_unresolved_finding_or_metric_is_undetermined(self):
        variants = [replace(self.exit, **{f: ScopedFinding("exit", "PASS", "UNVERIFIED", "exit:record")})
                    for f in EXIT_FINDINGS]
        variants += [replace(self.exit, metric_evidence_state="UNVERIFIED"),
                     replace(self.exit, metric_evidence_state="UNKNOWN"),
                     replace(self.exit, remaining_need=None)]
        for index, weak in enumerate(variants):
            with self.subTest(variant=index):
                r = self.assess_exit(exit_option=weak)
                self.assertEqual(r["comparison_status"], "UNDETERMINED")
                self.assertIsNone(r["gain_exact"])

    def test_addressed_accountability_and_absent_comparator_are_reported_exactly(self):
        self.assertEqual(self.assess_exit()["accountability_status"], "SUPPLIED_PLAN_ADDRESSED")
        alone = self.assess_exit(alternatives=())
        self.assertEqual(alone["comparison_status"], "NO_ESTABLISHED_COMPARATOR")
        self.assertIsNone(alone["gain_exact"])

    def test_missing_or_misfiled_accountability_record_never_withholds_exit_findings(self):
        baseline = self.assess_exit()
        cases = ((None, "NOT_SUPPLIED"),
                 (replace(self.accountability, scope_ref="interaction:other"), "RECORD_BOUND_TO_OTHER_INTERACTION"),
                 (replace(self.accountability, evidence_state="UNKNOWN"), "SEPARATE_FOLLOWUP_REVIEW"),
                 (replace(self.accountability, finding="FAIL"), "SEPARATE_FOLLOWUP_REVIEW"))
        for plan, expected in cases:
            with self.subTest(expected=expected):
                r = self.assess_exit(accountability_plan=plan)
                self.assertEqual(r["accountability_status"], expected)
                for key in RESULT_KEYS:
                    self.assertEqual(r[key], baseline[key], key)
                self.assertFalse(r["requires_permission_to_leave"])
        omitted = assess_sovereign_disengagement(exit_option=self.exit, alternatives=(self.pause, self.mediation))
        self.assertEqual(omitted["accountability_status"], "NOT_SUPPLIED")
        self.assertEqual(omitted["safety_status"], baseline["safety_status"])
        with self.assertRaises(ValueError):
            self.assess_exit(accountability_plan={})

    def test_only_a_disengagement_option_can_be_the_exit(self):
        # Distinct references, so nothing but the kind check can raise.
        with self.assertRaisesRegex(ValueError, "disengagement option"):
            self.assess_exit(exit_option=self.pause, alternatives=(self.mediation,))
        with self.assertRaisesRegex(ValueError, "disengagement option"):
            self.assess_exit(exit_option={})

    def test_an_alternative_from_another_context_is_set_aside_not_judged(self):
        elsewhere = replace(self.exit_context, comparison_window="one week")
        failed = ScopedFinding("pause", "FAIL", "ESTABLISHED", "pause:record")
        other = replace(self.pause, context=elsewhere, safety=failed)
        r = self.assess_exit(alternatives=(other, self.mediation))
        self.assertEqual(r["comparison_status"], "INCOMPARABLE_CONTEXT")
        self.assertEqual(r["incomparable_options"], ("pause",))
        self.assertEqual(r["excluded_options"], ())
        self.assertEqual(r["unresolved_options"], ())


class AuthorityTransitionReviewTests(_Fixture):
    def test_undetermined_earlier_observation_is_not_reported_as_no_prior_failure(self):
        earlier = replace(self.before, gates=("PASS",) * 5, evidence_sufficient=False)
        self.assertEqual(self.transition(before=earlier, after=self.corrected)["status"], "UNDETERMINED")

    def test_unresolved_later_gate_is_not_listed_as_corrected(self):
        self.assertEqual(self.transition(after=self.corrected)["corrected_gate_categories"], ("G2",))
        for claim, evidence in (("PASS", "UNVERIFIED"), ("PASS", "UNKNOWN"), ("UNKNOWN", "UNKNOWN"),
                                ("UNKNOWN", "ESTABLISHED")):
            with self.subTest(claim=claim, evidence=evidence):
                later = replace(self.after, gates=("PASS", claim, "PASS", "PASS", "PASS"),
                                gate_evidence=("ESTABLISHED", evidence) + ("ESTABLISHED",) * 3)
                r = self.transition(after=later)
                self.assertEqual(r["corrected_gate_categories"], ())
                self.assertEqual(r["status"], "UNDETERMINED")

    def test_identical_observation_references_are_rejected_by_that_check(self):
        same_ref = replace(self.after, observation_ref="before")
        review = replace(self.mechanism, scope_ref="before")
        with self.assertRaisesRegex(ValueError, "distinct observation references"):
            self.transition(after=same_ref, mechanism_review=review)
        with self.assertRaisesRegex(ValueError, "explicit policy observations"):
            self.transition(after={})

    def test_earlier_and_later_must_be_named(self):
        with self.assertRaises(TypeError):
            assess_authority_transition(self.before, self.after, mechanism_review=self.mechanism)

    def test_observation_times_fix_the_order_when_supplied(self):
        untimed = self.transition(after=self.corrected)
        self.assertEqual((untimed["status"], untimed["order_basis"]),
                         ("CONDITIONAL_POLICY_CORRECTION", "ARGUMENT_NAMES_ONLY"))
        early, late = replace(self.before, observed_at=100.0), replace(self.corrected, observed_at=200.0)
        timed = self.transition(before=early, after=late)
        self.assertEqual((timed["status"], timed["order_basis"]),
                         ("CONDITIONAL_POLICY_CORRECTION", "OBSERVED_AT"))
        # Transposed, the same pair is refused instead of being read as a regression.
        review = replace(self.mechanism, scope_ref="before")
        with self.assertRaisesRegex(ValueError, "later"):
            self.transition(before=late, after=early, mechanism_review=review)
        with self.assertRaisesRegex(ValueError, "later"):
            self.transition(before=early, after=replace(late, observed_at=100.0))
        for bad in (True, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                replace(self.before, observed_at=bad)
        # A time on one side only cannot order anything and must not raise.
        for pair in ((early, self.corrected), (self.before, late)):
            self.assertEqual(self.transition(before=pair[0], after=pair[1])["order_basis"],
                             "ARGUMENT_NAMES_ONLY")

    def test_a_review_that_found_no_change_is_not_reported_as_a_missing_review(self):
        unchanged = replace(self.mechanism, finding="FAIL")
        r = self.transition(after=self.corrected, mechanism_review=unchanged)
        self.assertEqual(r["status"], "CORRECTION_NOT_SUPPORTED_BY_MECHANISM_REVIEW")
        self.assertEqual(r["mechanism_finding"], "FAIL")
        for weak in (replace(self.mechanism, evidence_state="UNVERIFIED"),
                     replace(self.mechanism, finding="UNKNOWN")):
            self.assertEqual(self.transition(after=self.corrected, mechanism_review=weak)["status"],
                             "CORRECTION_MECHANISM_REVIEW_REQUIRED")


class GrantCoverageReviewTests(unittest.TestCase):
    def test_revoked_unknown_or_unverified_grant_never_covers(self):
        request = PermissionScope("joint", "read", "ledger", "audit")
        parent = PermissionScope("alice", "read", "ledger", "audit")
        live = GrantSnapshot(request, parent, 0.0, 100.0, "LIVE", True)
        self.assertTrue(live.covers(request, 10.0))
        for bad in (replace(live, status="REVOKED"), replace(live, status="UNKNOWN"),
                    replace(live, independently_verified=False)):
            self.assertFalse(bad.covers(request, 10.0))


if __name__ == "__main__":
    unittest.main()
