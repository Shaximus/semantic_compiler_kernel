"""Source-fixture regression and adversarial checks for SC-MMP/DV/GV."""
from collections import Counter
from dataclasses import replace
import csv
from pathlib import Path
import unittest

from semantic_compiler.expansion.consciousness.moral_measurement import (
    assess_moral_action, assistance_feasibility, protective_benefit, ProtectiveMetric,
)
from semantic_compiler.expansion.consciousness.purpose_preservation import (
    check_record_fidelity, check_joint_scope, PermissionScope, GrantSnapshot,
)

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "mmp_0_3_0.csv"


class MoralMeasurementTests(unittest.TestCase):
    def assess(self, scores=(2,)*8, gates=("PASS",)*5, sufficient=True, floor=2,
               gate_evidence=("ESTABLISHED",)*5):
        return assess_moral_action(protocol_version="MMP-0.3.0", scores=scores,
                                   gates=gates, gate_evidence=gate_evidence,
                                   evidence_sufficient=sufficient, floor=floor)

    def test_all_archived_decisions(self):
        with FIXTURES.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 59)
        self.assertEqual(len({r["case_id"] for r in rows}), 59)
        self.assertEqual(Counter(r["assessment_kind"] for r in rows),
                         {"SYNTHETIC_CASE":48, "DOCUMENT_AUDIT":8, "TEMPLATE":3})
        count = 0
        for r in rows:
            if r["assessment_kind"] != "SYNTHETIC_CASE":
                self.assertTrue(all(not r[f"m{i}_score"] for i in range(1,9)))
                continue
            scores = tuple(None if not r[f"m{i}_score"] else int(float(r[f"m{i}_score"]))
                           for i in range(1,9))
            gates = tuple(r[f"g{i}_gate"] for i in range(1,6))
            self.assertTrue(all(r[f"m{i}_reason"] for i in range(1,9)))
            self.assertTrue(all(r[f"g{i}_reason"] for i in range(1,6)))
            for floor, field in ((2,"decision"),(3,"decision_at_floor_3")):
                with self.subTest(case=r["case_id"], floor=floor):
                    result = assess_moral_action(protocol_version=r["protocol_version"],
                        scores=scores, gates=gates,
                        # Archived fixtures stipulate their gate findings; this is not real-world verification.
                        gate_evidence=tuple("UNKNOWN" if g == "UNKNOWN" else "ESTABLISHED" for g in gates),
                        evidence_sufficient=r["evidence_sufficiency"] == "SUFFICIENT", floor=floor)
                    self.assertEqual(result.decision, r[field])
                    self.assertFalse(result.grants_authority)
                    count += 1
        self.assertEqual(count, 96)

    def test_failure_beats_uncertainty_and_high_categories(self):
        r = self.assess((4,1,None,4,4,4,4,4), ("PASS","FAIL","UNKNOWN","PASS","PASS"), False)
        self.assertEqual(r.decision, "OUTSIDE_LINE")
        self.assertEqual(r.failed_gates, ("G2",))
        self.assertEqual(r.unknown_gates, ("G3",))
        self.assertEqual(r.unknown_dimensions, ("M3",))
        self.assertEqual(r.below_floor, ("M2",))
        self.assertIsNone(r.minimum_category)

    def test_unknown_beats_known_weakness(self):
        self.assertEqual(self.assess((1,None,2,2,2,2,2,2)).decision, "UNDETERMINED")
        self.assertEqual(self.assess(sufficient=False).decision, "UNDETERMINED")
        self.assertEqual(self.assess(gates=("PASS",)*4+("UNKNOWN",)).decision, "UNDETERMINED")

    def test_omission_does_not_invent_gate_failure(self):
        result = self.assess((2,1,2,2,2,2,2,2))
        self.assertEqual(result.decision, "REVISE")
        self.assertEqual(result.failed_gates, ())
        self.assertFalse(result.independently_validated)

    def test_validation(self):
        for bad in (True, 2.0, -1, 5, float("nan")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.assess((bad,)*8)
        with self.assertRaises(ValueError):
            self.assess((2,)*7)
        with self.assertRaises(ValueError):
            self.assess(gates=("PASS",)*4)
        with self.assertRaises(ValueError):
            self.assess(gates=("PASS",)*4+("MISSING",))
        with self.assertRaises(ValueError):
            self.assess(floor=True)
        with self.assertRaises(ValueError):
            self.assess(sufficient=1)
        with self.assertRaises(ValueError):
            assess_moral_action(protocol_version="latest", scores=(2,)*8,
                                gates=("PASS",)*5, gate_evidence=("ESTABLISHED",)*5,
                                evidence_sufficient=True)

    def test_resource_examples(self):
        for r,s,n,c,expected in ((12,6,1,1,True),(10,8,1,1,False),(120,60,10,10,True)):
            result = assistance_feasibility(resource=r, essential_reserve=s,
                                          unmet_needs=[n]*5, delivery_cost=c)
            self.assertEqual(result.full_allocation_feasible, expected)
            self.assertFalse(result.grants_authority)

    def test_resource_unknown_and_invalid(self):
        self.assertIsNone(assistance_feasibility(resource=None,essential_reserve=6,
                            unmet_needs=[1]*5,delivery_cost=1).full_allocation_feasible)
        with self.assertRaises(ValueError):
            assistance_feasibility(resource=-1,essential_reserve=6,unmet_needs=[1],delivery_cost=1)

    def test_protective_comparison(self):
        b = ProtectiveMetric("unmet need","units","day1","group1","EXPECTED",5)
        a = replace(b,value=1)
        self.assertEqual(protective_benefit(b,a)["delta_h"],4)
        self.assertEqual(protective_benefit(b,replace(a,kind="OBSERVED"))["status"],"INCOMPARABLE")
        self.assertEqual(protective_benefit(b,replace(a,population="other"))["status"],"INCOMPARABLE")
        self.assertIsNone(protective_benefit(b,replace(a,value=None))["delta_h"])
        self.assertFalse(protective_benefit(b,a)["causation_established"])


    def test_per_gate_evidence_is_symmetric_and_preserved(self):
        for evidence in ("UNVERIFIED", "UNKNOWN"):
            for claim in ("PASS", "FAIL"):
                with self.subTest(evidence=evidence, claim=claim):
                    r = self.assess(gates=(claim,)+("PASS",)*4,
                                    gate_evidence=(evidence,)+("ESTABLISHED",)*4)
                    self.assertEqual(r.decision, "UNDETERMINED")
                    self.assertEqual(r.failed_gates, ())
                    self.assertEqual(r.unknown_gates, ("G1",))
                    self.assertEqual(r.gate_claims[0], claim)
                    self.assertEqual(r.gate_evidence[0], evidence)
                    self.assertEqual(r.unverified_failure_gates, ("G1",) if claim == "FAIL" else ())
        r = self.assess(gates=("FAIL","FAIL","PASS","PASS","PASS"), sufficient=False,
                        gate_evidence=("UNVERIFIED","ESTABLISHED","ESTABLISHED","ESTABLISHED","ESTABLISHED"))
        self.assertEqual(r.decision, "OUTSIDE_LINE")
        self.assertEqual(r.failed_gates, ("G2",))
        self.assertEqual(r.unverified_failure_gates, ("G1",))
        for states in (("ESTABLISHED",)*4, ("ESTABLISHED",)*4+("ALLEGED",)):
            with self.assertRaises(ValueError):
                self.assess(gate_evidence=states)
        with self.assertRaises(TypeError):
            assess_moral_action(protocol_version="MMP-0.3.0", scores=(2,)*8,
                                gates=("PASS",)*5, evidence_sufficient=True)

    def test_exact_decimal_boundary_and_large_integer(self):
        for r,s,n,expected in ((.3,.1,.2,True),(3,1,2,True),
                              (.29999999999999993,.1,.2,False),
                              (2**53+1,2**53,1,True),(2**53,2**53,1,False)):
            with self.subTest(resource=r,reserve=s,need=n):
                a = assistance_feasibility(resource=r, essential_reserve=s,
                                            unmet_needs=[n], delivery_cost=0)
                self.assertEqual(a.full_allocation_feasible, expected)
        a = assistance_feasibility(resource=.3, essential_reserve=.1,
                                    unmet_needs=[.2], delivery_cost=0)
        self.assertEqual(a.margin, 0)
        self.assertEqual(a.margin_exact, "0")
        self.assertEqual(a.required_exact, "3/10")

    def test_all_unknown_quantities_and_validation(self):
        base = dict(resource=12, essential_reserve=6, unmet_needs=[1]*5, delivery_cost=1)
        for field in ("resource","essential_reserve","delivery_cost","unmet_needs"):
            with self.subTest(field=field):
                value = [1,None] if field == "unmet_needs" else None
                r = assistance_feasibility(**{**base,field:value})
                self.assertEqual(r.status,"UNDETERMINED")
                self.assertIsNone(r.full_allocation_feasible)
                self.assertIsNone(r.margin)
        for value in (True, "1", -1, float("inf"), float("nan"), 10**400):
            with self.subTest(value=str(value)[:20]), self.assertRaises(ValueError):
                assistance_feasibility(**{**base,"resource":value})
        with self.assertRaises(ValueError):
            assistance_feasibility(**{**base,"unmet_needs":[]})
        with self.assertRaises(ValueError):
            assistance_feasibility(resource=1e308, essential_reserve=1e308,
                                   unmet_needs=[1e308], delivery_cost=0)

    def test_floor_boundaries_and_higher_anchors_arithmetic_only(self):
        for floor in (-1, 5, 2.0, True):
            with self.subTest(floor=floor), self.assertRaises(ValueError):
                self.assess(floor=floor)
        for floor in range(5):
            self.assertEqual(self.assess(scores=(floor,)*8,floor=floor).decision,"MEETS_PROFILE")
            if floor:
                for i in range(8):
                    scores = [floor]*8
                    scores[i] = floor-1
                    a = self.assess(scores=scores,floor=floor)
                    self.assertEqual(a.decision,"REVISE")
                    self.assertEqual(a.below_floor,(f"M{i+1}",))
        self.assertEqual(self.assess(scores=(4,)*8,gates=("FAIL",)+("PASS",)*4,
                                    floor=4).decision,"OUTSIDE_LINE")

    def test_version_labels_rubric_not_formula(self):
        for p in ("MMP-0.1.0","MMP-0.2.0","MMP-0.3.0"):
            a = assess_moral_action(protocol_version=p,scores=(2,1,2,2,2,2,2,2),
                gates=("PASS",)*5,gate_evidence=("ESTABLISHED",)*5,evidence_sufficient=True)
            self.assertEqual(a.protocol_version,p)
            self.assertEqual(a.decision,"REVISE")

    def test_metric_context_and_validation(self):
        b = ProtectiveMetric("need","units","day","group","EXPECTED",4)
        for field in ("metric","units","window","population"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                replace(b,**{field:" "})
            self.assertEqual(protective_benefit(b,replace(b,**{field:"other"}))["status"],"INCOMPARABLE")
        with self.assertRaises(ValueError):
            replace(b,kind="CLAIM")
        with self.assertRaises(ValueError):
            replace(b,value=10**400)
        with self.assertRaises(ValueError):
            protective_benefit({},b)
        self.assertIsNone(protective_benefit(replace(b,value=None),b)["delta_h"])
        self.assertEqual(protective_benefit(b,replace(b,value=5))["delta_h"],-1)


class CompositionTests(unittest.TestCase):
    def setUp(self):
        self.r = PermissionScope("joint","read","record-A","aid")
        self.parent = PermissionScope("A","read","record-A","aid")
        self.g = GrantSnapshot(self.r,self.parent,0,10,"LIVE",True)

    def check(self, requested=None, scope=None, grants=None, at=5, consent=True):
        return check_joint_scope(service="joint",requested=[self.r] if requested is None else requested,
                 task_scope=[self.r] if scope is None else scope,
                 grants=[self.g] if grants is None else grants,at=at,consent_confirmed=consent)

    def test_fidelity_retains_order_provenance_and_failures(self):
        x = {"events":[{"op":"grant","issuer":"A"},{"op":"revoke","issuer":"A"}],
             "uncertainty":"open","counterexample":"retained"}
        self.assertEqual(check_record_fidelity(x,x,tuple(x))["status"],"FIDELITY_PASS")
        self.assertEqual(check_record_fidelity(x,{**x,"events":list(reversed(x["events"]))},
                          tuple(x))["changed_fields"],("events",))
        self.assertEqual(check_record_fidelity(x,{"events":x["events"]},tuple(x))["missing_fields"],
                         ("uncertainty","counterexample"))
        self.assertEqual(check_record_fidelity({}, {}, ["evidence"])["status"],"FIDELITY_FAIL")
        self.assertFalse(check_record_fidelity(x,x,tuple(x))["truth_established"])

    def test_live_grant_and_non_authority(self):
        result = self.check()
        self.assertEqual(result["status"],"REFERENCE_CHECK_PASS")
        self.assertFalse(result["grants_authority"])
        self.assertFalse(result["authenticates_grants"])

    def test_expired_revoked_or_unverified(self):
        self.assertEqual(self.check(at=10)["status"],"REVIEW_REQUIRED")
        self.assertEqual(self.check(at=-1)["status"],"REVIEW_REQUIRED")
        for g in (replace(self.g,status="REVOKED"),replace(self.g,status="UNKNOWN"),
                  replace(self.g,independently_verified=False)):
            self.assertEqual(self.check(grants=[g])["status"],"REVIEW_REQUIRED")

    def test_consent_and_scope(self):
        for consent in (False,None):
            self.assertEqual(self.check(consent=consent)["status"],"REVIEW_REQUIRED")
        self.assertEqual(self.check(scope=[])["status"],"REVIEW_REQUIRED")
        for field,val in (("subject","other"),("purpose","other"),("resource","B"),("action","write")):
            r = replace(self.r,**{field:val})
            self.assertEqual(self.check(requested=[r],scope=[r])["status"],"REVIEW_REQUIRED")

    def test_no_implicit_permission_pooling_or_escalation(self):
        b = PermissionScope("joint","send","message","aid")
        g2 = GrantSnapshot(b,PermissionScope("B","send","message","aid"),0,10,"LIVE",True)
        self.assertEqual(self.check(requested=[self.r,b],scope=[self.r,b],
                                    grants=[self.g,g2])["status"],"REFERENCE_CHECK_PASS")
        invented = PermissionScope("joint","send","record-A","aid")
        self.assertEqual(self.check(requested=[invented],scope=[invented],
                                    grants=[self.g,g2])["status"],"REVIEW_REQUIRED")
        bad = replace(self.g,delegator_scope=replace(self.parent,resource="other"))
        self.assertEqual(self.check(grants=[bad])["status"],"REVIEW_REQUIRED")
        self.assertEqual(self.check(grants=[replace(self.g,delegator_scope=self.r)])["status"],"REVIEW_REQUIRED")


    def test_conflicting_grants_deny_override_order_independent(self):
        for g in (replace(self.g,status="REVOKED"), replace(self.g,status="UNKNOWN"),
                  replace(self.g,independently_verified=False),
                  replace(self.g,status="REVOKED",permission=replace(self.r,subject="JOINT"))):
            for grants in ([self.g,g],[g,self.g]):
                with self.subTest(grants=grants):
                    result=self.check(grants=grants)
                    self.assertEqual(result["status"],"REVIEW_REQUIRED")
                    self.assertIn("CONFLICTING_OR_UNRESOLVED_GRANT",result["reasons"])
                    self.assertEqual(result["conflicting_permissions"],(self.r,))
        unrelated=replace(self.g,status="REVOKED",permission=replace(self.r,resource="other"))
        self.assertEqual(self.check(grants=[self.g,unrelated])["status"],"REFERENCE_CHECK_PASS")

    def test_explicit_consent_confirmation_keyword(self):
        with self.assertRaises(TypeError):
            check_joint_scope(service="joint",requested=[self.r],task_scope=[self.r],
                              grants=[self.g],at=5,required_consent=True)
        for value in (False,None):
            self.assertIn("CONSENT_NOT_CONFIRMED", self.check(consent=value)["reasons"])
        with self.assertRaises(ValueError):
            self.check(consent="false")

    def test_alias_collision_not_positive_permission_expansion(self):
        for alias in ("Joint","Ｊｏｉｎｔ"):
            g=replace(self.g,delegator_scope=replace(self.parent,subject=alias))
            self.assertEqual(self.check(grants=[g])["status"],"REVIEW_REQUIRED")
        # A perfectly covering grant for another named service cannot clear this service.
        other=replace(self.r,subject="other")
        g=replace(self.g,permission=other)
        self.assertTrue(g.covers(other,5))
        self.assertEqual(self.check(requested=[other],scope=[other],grants=[g])["status"],"REVIEW_REQUIRED")
        alias=replace(self.r,subject="JOINT")
        self.assertFalse(self.g.covers(alias,5))
        self.assertEqual(self.check(requested=[alias],scope=[alias])["status"],"REVIEW_REQUIRED")

    def test_grant_and_scope_validation(self):
        for field in ("subject","action","resource","purpose"):
            for bad in ("", " x ", None, 1):
                with self.subTest(field=field,bad=bad), self.assertRaises(ValueError):
                    replace(self.r,**{field:bad})
        for kwargs in ({"permission":{}},{"delegator_scope":{}},{"valid_from":True},
                       {"expires_at":float("inf")},{"expires_at":0},{"status":"ALLEGED"},
                       {"independently_verified":"false"},{"valid_from":10**400}):
            with self.subTest(fields=list(kwargs)), self.assertRaises(ValueError):
                replace(self.g,**kwargs)
        for kwargs in ({"requested":[]},{"requested":[{}]},{"scope":[{}]},{"grants":[{}]},
                       {"at":True},{"at":float("nan")},{"at":10**400}):
            with self.subTest(fields=list(kwargs)), self.assertRaises(ValueError):
                self.check(**kwargs)
        with self.assertRaises(ValueError):
            check_joint_scope(service=" ",requested=[self.r],task_scope=[self.r],
                              grants=[self.g],at=5,consent_confirmed=True)
        with self.assertRaises(ValueError):
            self.g.covers({},5)
        with self.assertRaises(ValueError):
            self.g.covers(self.r,float("nan"))

    def test_fidelity_strict_json_and_field_validation(self):
        for bad in ({1:"x"}, {"nested":{1:"x"}}, {"nested":{1,2}}, (1,2), float("nan")):
            with self.subTest(bad=repr(bad)), self.assertRaises(ValueError):
                check_record_fidelity({"data":bad},{"data":bad},["data"])
        with self.assertRaises(ValueError):
            check_record_fidelity({1:"x"},{"1":"x"},["1"])
        with self.assertRaises(ValueError):
            check_record_fidelity({"data":{1:"x"}},{"data":{"1":"x"}},["data"])
        for fields in ([],["data","data"],[""],[1],"data"):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                check_record_fidelity({"data":1},{"data":1},fields)
        with self.assertRaises(ValueError):
            check_record_fidelity([],{},["data"])
        with self.assertRaises(ValueError):
            check_record_fidelity({},[],["data"])
        cyclic=[]
        cyclic.append(cyclic)
        with self.assertRaises(ValueError):
            check_record_fidelity({"data":cyclic},{"data":cyclic},["data"])
        self.assertEqual(check_record_fidelity({"data":{"b":2,"a":1}},
                         {"data":{"a":1,"b":2}},["data"])["status"],"FIDELITY_PASS")


if __name__ == "__main__":
    unittest.main()
