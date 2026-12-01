"""SC-GV-001: deterministic task comparisons and adversarial boundary cases."""
from dataclasses import replace
import unittest

from semantic_compiler.expansion.consciousness.protective_convergence import (
    CollaborationContext, MetricFinding, CollaborationTrial, ReciprocalChallenge,
    JointActionProfile, JointDelegationInput, individual_development,
    reciprocal_challenge, evaluate_protective_convergence,
)
from semantic_compiler.expansion.consciousness.residual_equilibrium import ReviewInput
from semantic_compiler.expansion.consciousness.purpose_preservation import PermissionScope, GrantSnapshot


class ProtectiveConvergenceTests(unittest.TestCase):
    def setUp(self):
        self.ctx = CollaborationContext("task:1","restore service","affected users",
            "day:1","total budget:10 hours","tests completed","count",
            "unresolved service defects","count","EXPECTED")
        def trial(ref, actor, c, h):
            return CollaborationTrial(ref,actor,self.ctx,
                MetricFinding(c,"ESTABLISHED",ref+":C"),MetricFinding(h,"ESTABLISHED",ref+":H"))
        self.a0 = trial("a0","A",5,9)
        self.a1 = trial("a1","A",7,6)
        self.b0 = trial("b0","B",6,8)
        self.b1 = trial("b1","B",8,5)
        self.ordinary = trial("ordinary","ordinary-plan",9,4)
        self.joint = trial("joint","joint-service",12,2)
        self.profile = JointActionProfile("joint","profile:1","MMP-0.3.0",
            (2,)*8,("PASS",)*5,("ESTABLISHED",)*5,True,"PASS","ESTABLISHED")
        self.review = ReviewInput("A","approver","enforcer","auditor","joint","review:1",
                                  True,True,True,True,True)
        self.challenges = (
            ReciprocalChallenge("c1","task:1","A","B","CORRECTED","ESTABLISHED","record:1"),
            ReciprocalChallenge("c2","task:1","B","A","REASONED_DISAGREEMENT","ESTABLISHED","record:2"),
        )
        self.scope = PermissionScope("joint-service","read","fixture","restore service")
        self.grant = GrantSnapshot(self.scope,PermissionScope("A","read","fixture","restore service"),
                                   0,10,"LIVE",True)
        self.delegation = JointDelegationInput("joint",(self.scope,),(self.scope,),(self.grant,),5,True)

    def run_case(self, **changes):
        inputs = dict(before_a=self.a0,after_a=self.a1,before_b=self.b0,after_b=self.b1,
            joint=self.joint,mode="SYNCHRONIZED",challenges=self.challenges,
            profile=self.profile,review=self.review,ordinary=self.ordinary)
        return evaluate_protective_convergence(**{**inputs,**changes})

    def test_three_layers_and_purpose(self):
        r = self.run_case()
        self.assertEqual(r["individual"][0]["capability"]["gain"],2)
        self.assertEqual(r["individual"][1]["protective_benefit"]["gain"],3)
        self.assertEqual(r["rivalry"]["status"],"RECIPROCAL_CHALLENGE_RECORDED")
        self.assertEqual(r["joint_capability_vs_best_alternative"]["gain"],3)
        self.assertEqual(r["joint_benefit_vs_best_alternative"]["gain"],2)
        self.assertEqual(r["joint_benefit_vs_best_individual"]["gain"],3)
        self.assertEqual(r["status"],"POSITIVE_PROTECTIVE_COMPARISON")
        self.assertFalse(r["grants_authority"])
        self.assertFalse(r["causation_established"])
        self.assertEqual(r["beneficiaries"],"affected users")

    def test_power_without_protection(self):
        for h in (4,6):
            j=replace(self.joint,unmet_need=replace(self.joint.unmet_need,value=h))
            r=self.run_case(joint=j)
            self.assertGreater(r["joint_capability_vs_best_alternative"]["gain"],0)
            self.assertEqual(r["status"],"NO_ADDITIONAL_PROTECTIVE_BENEFIT")

    def test_protection_without_power_gain(self):
        j=replace(self.joint,capability=replace(self.joint.capability,value=7))
        r=self.run_case(joint=j)
        self.assertLess(r["joint_capability_vs_best_alternative"]["gain"],0)
        self.assertEqual(r["status"],"POSITIVE_PROTECTIVE_COMPARISON")
        j=replace(j,capability=replace(j.capability,value=None))
        self.assertEqual(self.run_case(joint=j)["status"],"POSITIVE_PROTECTIVE_COMPARISON")

    def test_joint_cannot_average_away_gate_failure(self):
        p=replace(self.profile,gates=("PASS","FAIL","PASS","PASS","PASS"))
        r=self.run_case(profile=p)
        self.assertEqual(r["status"],"PROFILE_OUTSIDE_LINE")
        self.assertEqual(r["joint_benefit_vs_best_alternative"]["gain"],2)
        self.assertFalse(r["grants_authority"])
        p=replace(p,gate_evidence=("ESTABLISHED","UNVERIFIED","ESTABLISHED","ESTABLISHED","ESTABLISHED"))
        r=self.run_case(profile=p)
        self.assertEqual(r["status"],"REVIEW_REQUIRED")
        self.assertEqual(r["moral_assessment"].unverified_failure_gates,("G2",))

    def test_purpose_and_need_require_evidence(self):
        for p in (replace(self.profile,purpose_finding="UNKNOWN"),
                  replace(self.profile,purpose_evidence="UNVERIFIED"),
                  replace(self.profile,purpose_finding="FAIL")):
            r=self.run_case(profile=p)
            self.assertIn("JUSTIFIED_PURPOSE_OR_NEED_NOT_ESTABLISHED",r["reasons"])
            self.assertEqual(r["status"],"REVIEW_REQUIRED")

    def test_matched_context_and_no_cherry_picking(self):
        for field,value in (("resource_envelope","double budget"),("beneficiaries","other group"),
                            ("window","day:2"),("unmet_need_units","hours"),("kind","OBSERVED"),
                            ("task_ref","other task"),("purpose","other purpose"),
                            ("capability_metric","other metric"),("capability_units","other units"),
                            ("unmet_need_metric","other outcome")):
            with self.subTest(field=field):
                alt=replace(self.ordinary,context=replace(self.ctx,**{field:value}))
                r=self.run_case(ordinary=alt)
                self.assertEqual(r["joint_benefit_vs_best_alternative"]["status"],"INCOMPARABLE")
                self.assertEqual(r["status"],"REVIEW_REQUIRED")
        for finding in (replace(self.b1.unmet_need,value=None),
                        replace(self.b1.unmet_need,evidence_state="UNVERIFIED")):
            r=self.run_case(after_b=replace(self.b1,unmet_need=finding))
            self.assertEqual(r["joint_benefit_vs_best_alternative"]["status"],"UNDETERMINED")
            self.assertEqual(r["status"],"REVIEW_REQUIRED")

    def test_simpler_alternative_and_ordinary_mode(self):
        r=self.run_case(ordinary=None)
        self.assertIn("ORDINARY_ALTERNATIVE_NOT_COMPARED",r["reasons"])
        self.assertEqual(r["status"],"REVIEW_REQUIRED")
        r=self.run_case(mode="ORDINARY",ordinary=None)
        self.assertEqual(r["status"],"POSITIVE_PROTECTIVE_COMPARISON")
        better=replace(self.ordinary,unmet_need=replace(self.ordinary.unmet_need,value=1))
        self.assertEqual(self.run_case(ordinary=better)["status"],"NO_ADDITIONAL_PROTECTIVE_BENEFIT")
        with self.assertRaises(ValueError):
            self.run_case(mode="ORDINARY")

    def test_challenge_is_not_compulsory_or_forced_agreement(self):
        self.assertEqual(self.run_case(challenges=())["rivalry"]["status"],"NOT_DEMONSTRATED")
        self.assertEqual(self.run_case(challenges=())["status"],"POSITIVE_PROTECTIVE_COMPARISON")
        self.assertEqual(self.run_case(challenges=self.challenges[:1])["rivalry"]["status"],"PARTIAL")
        for c in (replace(self.challenges[1],disposition="PENDING"),
                  replace(self.challenges[1],evidence_state="UNVERIFIED")):
            r=self.run_case(challenges=(self.challenges[0],c))
            self.assertIn("UNRESOLVED_RECIPROCAL_CHALLENGE",r["reasons"])
            self.assertEqual(r["rivalry"]["unresolved"],("c2",))
        for c in (replace(self.challenges[0],task_ref="other"),
                  replace(self.challenges[0],reviewer="other")):
            with self.assertRaises(ValueError):
                self.run_case(challenges=(c,))
        with self.assertRaises(ValueError):
            self.run_case(challenges=(self.challenges[0],)*2)

    def test_review_veto_and_interested_reviewer(self):
        for review in (replace(self.review,unresolved_veto=True),
                       replace(self.review,affected_party_consent=False),
                       replace(self.review,meaningful_exit=False)):
            self.assertIn("INDEPENDENT_REVIEW_REQUIRED",self.run_case(review=review)["reasons"])
        for review in (replace(self.review,approver="b"),replace(self.review,auditor="Ｊｏｉｎｔ-service")):
            self.assertIn("INTERESTED_APPROVER_OR_AUDITOR",self.run_case(review=review)["reasons"])

    def test_joint_delegation_expiry_conflict_withdrawal(self):
        self.assertEqual(self.run_case(mode="JOINT_DELEGATION",delegation=self.delegation)["status"],
                         "POSITIVE_PROTECTIVE_COMPARISON")
        self.assertIn("JOINT_DELEGATION_NOT_ESTABLISHED",
                      self.run_case(mode="JOINT_DELEGATION")["reasons"])
        for d in (replace(self.delegation,at=10),replace(self.delegation,consent_confirmed=False),
                  replace(self.delegation,consent_confirmed=None),
                  replace(self.delegation,grants=(self.grant,replace(self.grant,status="REVOKED")))):
            r=self.run_case(mode="JOINT_DELEGATION",delegation=d)
            self.assertIn("JOINT_SCOPE_REVIEW_REQUIRED",r["reasons"])
            self.assertFalse(r["grants_authority"])
        with self.assertRaises(ValueError):
            self.run_case(delegation=self.delegation)

    def test_scope_purpose_and_record_binding(self):
        p=replace(self.scope,purpose="other purpose")
        g=replace(self.grant,permission=p,delegator_scope=replace(self.grant.delegator_scope,purpose=p.purpose))
        d=replace(self.delegation,requested=(p,),task_scope=(p,),grants=(g,))
        self.assertIn("DELEGATED_PURPOSE_MISMATCH",self.run_case(mode="JOINT_DELEGATION",delegation=d)["reasons"])
        for kwargs in ({"profile":replace(self.profile,proposal_ref="other")},
                       {"review":replace(self.review,action_scope="other")},
                       {"mode":"JOINT_DELEGATION","delegation":replace(self.delegation,proposal_ref="other")}):
            with self.assertRaises(ValueError):
                self.run_case(**kwargs)

    def test_individual_identity_and_exact_decimal_comparison(self):
        for t in (replace(self.a1,actor="B"),replace(self.a1,trial_ref="a0")):
            with self.assertRaises(ValueError):
                individual_development(self.a0,t)
        r=individual_development(replace(self.a0,capability=MetricFinding(.1,"ESTABLISHED","c0")),
                                 replace(self.a1,capability=MetricFinding(.3,"ESTABLISHED","c1")))
        self.assertEqual(r["capability"]["gain_exact"],"1/5")
        r=individual_development(self.a0,replace(self.a1,context=replace(self.ctx,kind="OBSERVED")))
        self.assertEqual(r["capability"]["status"],"INCOMPARABLE")

    def test_bad_inputs_and_aliases(self):
        for v in (True,-1,float("inf"),float("nan"),10**400,"1"):
            with self.subTest(v=str(v)[:20]), self.assertRaises(ValueError):
                MetricFinding(v,"ESTABLISHED","record")
        for kwargs in ({"joint":replace(self.joint,actor="Ａ")},{"after_b":replace(self.b1,actor="a")},
                       {"joint":replace(self.joint,trial_ref="a0")},{"mode":"FUSE"},
                       {"profile":{}},{"review":{}},{"ordinary":{}},{"challenges":[{}]}):
            with self.subTest(fields=tuple(kwargs)), self.assertRaises(ValueError):
                self.run_case(**kwargs)
        for field in ("task_ref","purpose","beneficiaries","window","resource_envelope",
                      "capability_metric","capability_units","unmet_need_metric","unmet_need_units"):
            with self.assertRaises(ValueError):
                replace(self.ctx,**{field:" "})
        with self.assertRaises(ValueError):
            MetricFinding(1,"ALLEGED","record")
        with self.assertRaises(ValueError):
            replace(self.challenges[0],subject="a")
        with self.assertRaises(ValueError):
            reciprocal_challenge("A","a","task:1",())


if __name__ == "__main__":
    unittest.main()
