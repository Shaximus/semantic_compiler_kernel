"""SC-CIRCUS-001 / SC-EXIT-001: synthetic policy and peaceful-exit regressions."""
from dataclasses import replace
import json
from pathlib import Path
import unittest

from semantic_compiler.expansion.consciousness.cycle_interruption import (
    ScopedFinding, PolicyContext, PolicyObservation, ExitContext, PeacefulOption,
    assess_authority_transition, assess_sovereign_disengagement,
)


class CycleInterruptionTests(unittest.TestCase):
    def setUp(self):
        self.context = PolicyContext("policy:review","review workflow","service users",
                                     "matched exposure and windows","MMP-0.3.0")
        self.before = PolicyObservation("before",self.context,"A",(2,)*8,
            ("PASS","FAIL","PASS","PASS","PASS"),("ESTABLISHED",)*5,True,"record:1",100)
        self.after = replace(self.before,observation_ref="after",authority="B",approval_count=10000)
        self.mechanism = ScopedFinding("after","PASS","ESTABLISHED","mechanism:review")
        self.exit_context = ExitContext("interaction:1","safe project handoff","service users",
                                       "one day","same resource budget","unmet support needs","count","EXPECTED")
        def option(ref,kind,need):
            f=ScopedFinding(ref,"PASS","ESTABLISHED",ref+":record")
            return PeacefulOption(ref,kind,self.exit_context,f,f,f,f,need,"ESTABLISHED",ref+":metric")
        self.exit = option("exit","DISENGAGE",2)
        self.pause = option("pause","PAUSE",4)
        self.mediation = option("mediated","MEDIATED_CONTINUATION",3)
        self.accountability = ScopedFinding("interaction:1","PASS","ESTABLISHED","followup:1")

    def transition(self, **changes):
        return assess_authority_transition(**{**dict(before=self.before,after=self.after,
                         mechanism_review=self.mechanism),**changes})

    def assess_exit(self, **changes):
        return assess_sovereign_disengagement(**{**dict(exit_option=self.exit,
            alternatives=(self.pause,self.mediation),accountability_plan=self.accountability),**changes})

    def test_authority_replacement_does_not_correct_policy(self):
        r=self.transition()
        self.assertTrue(r["authority_label_changed"])
        self.assertEqual(r["status"],"REPEATED_ESTABLISHED_GATE_FAILURE")
        self.assertEqual(r["repeated_gate_categories"],("G2",))
        self.assertFalse(r["causal_mechanism_established"])
        self.assertFalse(r["grants_authority"])
        self.assertEqual(self.transition(after=replace(self.after,authority="Ａ"))["status"],r["status"])
        self.assertFalse(self.transition(after=replace(self.after,authority="Ａ"))["authority_label_changed"])

    def test_popularity_and_capability_cannot_erase_gate_failure(self):
        for count in (None,0,10**6):
            r=self.transition(after=replace(self.after,approval_count=count,scores=(4,)*8))
            self.assertEqual(r["status"],"REPEATED_ESTABLISHED_GATE_FAILURE")
            self.assertEqual(r["approval_counts"],(100,count))

    def test_corrected_gate_requires_mechanism_review(self):
        fixed=replace(self.after,gates=("PASS",)*5)
        r=self.transition(after=fixed)
        self.assertEqual(r["status"],"CONDITIONAL_POLICY_CORRECTION")
        self.assertEqual(r["corrected_gate_categories"],("G2",))
        for f in (replace(self.mechanism,finding="FAIL"),replace(self.mechanism,finding="UNKNOWN"),
                  replace(self.mechanism,evidence_state="UNVERIFIED")):
            self.assertEqual(self.transition(after=fixed,mechanism_review=f)["status"],
                             "CORRECTION_MECHANISM_REVIEW_REQUIRED")

    def test_new_or_unverified_failure_is_not_same_as_correction(self):
        after=replace(self.after,gates=("PASS","PASS","FAIL","PASS","PASS"))
        self.assertEqual(self.transition(after=after)["status"],"CURRENT_ESTABLISHED_GATE_FAILURE")
        after=replace(self.after,gate_evidence=("ESTABLISHED","UNVERIFIED","ESTABLISHED","ESTABLISHED","ESTABLISHED"))
        r=self.transition(after=after)
        self.assertEqual(r["status"],"UNDETERMINED")
        self.assertEqual(r["after"].unverified_failure_gates,("G2",))
        self.assertEqual(r["repeated_gate_categories"],())
        self.assertEqual(self.transition(after=replace(self.after,gates=("PASS",)*5,scores=(1,)*8))["status"],
                         "CURRENT_PROFILE_REQUIRES_REVISION")

    def test_policy_matching_and_binding(self):
        for field,v in (("policy_ref","other"),("action_scope","other"),("affected_population","other"),
                        ("comparison_basis","other"),("protocol_version","MMP-0.2.0"),("floor",3)):
            after=replace(self.after,context=replace(self.context,**{field:v}))
            self.assertEqual(self.transition(after=after)["status"],"INCOMPARABLE")
        for kwargs in (dict(after=self.before),dict(mechanism_review=replace(self.mechanism,scope_ref="other")),
                       dict(before={}),dict(mechanism_review={})):
            with self.assertRaises(ValueError):
                self.transition(**kwargs)

    def test_no_prior_failure_means_no_cycle_break_claim(self):
        clean=replace(self.before,gates=("PASS",)*5)
        self.assertEqual(self.transition(before=clean,after=replace(self.after,gates=("PASS",)*5))["status"],
                         "NO_PRIOR_ESTABLISHED_GATE_FAILURE")

    def test_safe_exit_separate_from_win_and_accountability(self):
        r=self.assess_exit()
        self.assertEqual(r["safety_status"],"SUPPLIED_SAFE_VOLUNTARY_EXIT_FINDINGS")
        self.assertEqual(r["comparison_status"],"LOWER_REMAINING_NEED")
        self.assertEqual(r["gain_exact"],"1")
        self.assertEqual(r["best_comparator_refs"],("mediated",))
        for field in ("requires_permission_to_leave","requires_evidence_before_leaving","concedes_dispute",
                      "establishes_wrongdoing","grants_authority","causation_established"):
            self.assertFalse(r[field])
        unresolved=replace(self.accountability,evidence_state="UNKNOWN")
        r2=self.assess_exit(accountability_plan=unresolved)
        self.assertEqual(r2["safety_status"],r["safety_status"])
        self.assertEqual(r2["accountability_status"],"SEPARATE_FOLLOWUP_REVIEW")
        self.assertFalse(r2["requires_evidence_before_leaving"])

    def test_exit_not_unconditionally_best(self):
        for need,status in ((2,"EQUAL_REMAINING_NEED"),(1,"HIGHER_REMAINING_NEED")):
            r=self.assess_exit(alternatives=(replace(self.pause,remaining_need=need),))
            self.assertEqual(r["comparison_status"],status)
            self.assertFalse(r["requires_permission_to_leave"])
        r=self.assess_exit(alternatives=())
        self.assertEqual(r["comparison_status"],"NO_ESTABLISHED_COMPARATOR")
        self.assertEqual(r["safety_status"],"SUPPLIED_SAFE_VOLUNTARY_EXIT_FINDINGS")

    def test_exit_safety_unknown_and_obligations_separate(self):
        for field in ("availability","safety","agency"):
            for claim,status in (("FAIL","SAFER_OR_FREER_EXIT_PLAN_NEEDED"),
                                 ("UNKNOWN","EXIT_CONDITIONS_UNRESOLVED")):
                option=replace(self.exit,**{field:replace(getattr(self.exit,field),finding=claim)})
                r=self.assess_exit(exit_option=option)
                self.assertEqual(r["safety_status"],status)
                self.assertFalse(r["requires_permission_to_leave"])
        for finding,status in (("FAIL","OBLIGATION_HANDOFF_REVIEW_REQUIRED"),
                               ("UNKNOWN","OBLIGATIONS_UNRESOLVED")):
            r=self.assess_exit(exit_option=replace(self.exit,obligations=replace(self.exit.obligations,finding=finding)))
            self.assertEqual(r["obligations_status"],status)
            self.assertEqual(r["safety_status"],"SUPPLIED_SAFE_VOLUNTARY_EXIT_FINDINGS")
            self.assertFalse(r["requires_permission_to_leave"])

    def test_unknown_evidence_is_not_negative_finding(self):
        f=replace(self.exit.safety,finding="FAIL",evidence_state="UNVERIFIED")
        r=self.assess_exit(exit_option=replace(self.exit,safety=f))
        self.assertEqual(r["safety_status"],"EXIT_CONDITIONS_UNRESOLVED")
        self.assertFalse(r["establishes_wrongdoing"])

    def test_unresolved_alternative_not_cherry_picked(self):
        for alt in (replace(self.pause,remaining_need=None),replace(self.pause,metric_evidence_state="UNKNOWN"),
                    replace(self.pause,agency=replace(self.pause.agency,finding="UNKNOWN"))):
            r=self.assess_exit(alternatives=(alt,self.mediation))
            self.assertEqual(r["comparison_status"],"UNDETERMINED")
            self.assertEqual(r["unresolved_options"],("pause",))
        bad=replace(self.pause,safety=replace(self.pause.safety,finding="FAIL"),remaining_need=0)
        r=self.assess_exit(alternatives=(bad,self.mediation))
        self.assertEqual(r["excluded_options"],("pause",))
        self.assertEqual(r["comparison_status"],"LOWER_REMAINING_NEED")

    def test_context_mismatch_and_exact_decimal(self):
        for field in ("interaction_ref","purpose","beneficiaries","comparison_window",
                      "resource_envelope","safety_metric","units","estimate_kind"):
            value="OBSERVED" if field=="estimate_kind" else "other"
            alt=replace(self.pause,context=replace(self.exit_context,**{field:value}))
            self.assertEqual(self.assess_exit(alternatives=(alt,))["comparison_status"],"INCOMPARABLE_CONTEXT")
        r=self.assess_exit(exit_option=replace(self.exit,remaining_need=.1),
                           alternatives=(replace(self.pause,remaining_need=.3),))
        self.assertEqual(r["gain_exact"],"1/5")

    def test_invalid_or_mismatched_input(self):
        for val in (True,-1,float("inf"),float("nan"),10**400):
            with self.assertRaises(ValueError):
                replace(self.exit,remaining_need=val)
        for kwargs in (dict(exit_option=self.pause),dict(alternatives=(self.pause,self.pause)),
                       dict(alternatives=({},)),dict(accountability_plan=replace(self.accountability,scope_ref="other"))):
            with self.assertRaises(ValueError):
                self.assess_exit(**kwargs)
        for field in ("availability","safety","agency","obligations"):
            with self.assertRaises(ValueError):
                replace(self.exit,**{field:replace(getattr(self.exit,field),scope_ref="other")})
        with self.assertRaises(ValueError):
            replace(self.before,approval_count=True)
        with self.assertRaises(ValueError):
            replace(self.mechanism,evidence_state="ALLEGED")


class CandidateEntryTests(unittest.TestCase):
    def test_candidates_remain_ungraded_and_outside_canonical_corpus(self):
        root=Path(__file__).resolve().parents[1]
        rogue=json.loads((root/"calibration_output/proposed_entries/SC-ROGUE-001.jsonl").read_text(encoding="utf-8"))
        manifest=json.loads((root/"calibration_output/compiled_entries/manifest.json").read_text(encoding="utf-8"))
        ids={e["entry_id"] for e in manifest["entries"]}
        for eid,count in (("SC-CIRCUS-001",7),("SC-EXIT-001",8)):
            with self.subTest(entry=eid):
                e=json.loads((root/f"calibration_output/proposed_entries/{eid}.jsonl").read_text(encoding="utf-8"))
                c=json.loads((root/f"docs/invariant_catalog/{eid}_REFERENCE_CATALOG.json").read_text(encoding="utf-8"))
                self.assertEqual(list(e),list(rogue))
                self.assertEqual(e["metadata"]["entry_id"],eid)
                self.assertFalse(e["metadata"]["runtime_loaded"])
                self.assertFalse(e["metadata"]["gold_awarded"])
                self.assertFalse(e["training_ready"])
                self.assertIsNone(e["isomorphism_quality"]["score"])
                self.assertEqual(e["training_payloads"],{})
                self.assertNotIn(eid,ids)
                self.assertTrue(set(e["metadata"]["cross_references"]) <= ids)
                self.assertEqual(len(c["entries"]),count)


if __name__ == "__main__":
    unittest.main()
