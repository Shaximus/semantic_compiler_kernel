"""SAL-01..23 executable reference fixtures; not Godot/Auris acceptance."""
from dataclasses import replace
import unittest

from semantic_compiler.expansion.consciousness.rx_salience import (
    Need, State, Candidate, Event, PlanKey, Checkpoint, monitor, candidate_check,
    choose, wake, outcome_review, rehydrate, traversal, participation,
    learning_review, replay_review,
)


class TestSALReference(unittest.TestCase):
    def setUp(self):
        self.profile = {"energy":Need(20,100,5,90),
                        "coherence":Need(40,100,5,90),
                        "heat":Need(0,80,5,20)}
        self.state = State("companion","world","p1",1,10,
                           {"energy":50,"coherence":70,"heat":30},"s1",True)
        self.event = Event("e1","companion","world","p1",1,10,12,"e-receipt",True,True)
        self.key = PlanKey("companion","world","p1",1,"a1","repair","d1")
        self.weights = {"energy":3,"coherence":1,"heat":1}

    def frame(self, energy=50, coherence=70, heat=30):
        return {k:(v,v) for k,v in zip(("energy","coherence","heat"),(energy,coherence,heat))}

    def cand(self, name="a", frames=None, **kw):
        c = Candidate(name,"companion","world","p1",1,10,
                      tuple(frames or [self.frame()]),True,True,True,True)
        return replace(c,**kw)

    def select(self,*candidates,state=None,horizon=1):
        return choose(candidates,state or self.state,self.profile,self.weights,
                      now=10,max_age=2,horizon=horizon)

    def decide(self,event=None,status="STABLE",cache=None,budget=4,key=None,state=None):
        return wake(self.event if event is None else event,state or self.state,status,
                    key or self.key,cache,now=10,budget=budget)

    def sample(self,state=None,previous=None,forecast=True,lookahead=5):
        return monitor(self.profile,state or self.state,previous,now=10,max_age=2,
                       lookahead=lookahead,forecast_safe=forecast)

    def test_sal_01_relevance(self):
        self.assertEqual(self.decide(replace(self.event,relevant=True))["decision"],"WAKE_REQUEST")
        self.assertEqual(self.decide()["decision"],"ROUTINE")

    def test_sal_02_signed_impact_not_salience(self):
        decisions=[self.decide(replace(self.event,novel=True,impact=x)) for x in (-1,0,1)]
        self.assertEqual(decisions,[{"decision":"WAKE_REQUEST","spent":1}]*3)

    def test_sal_03_quiet_critical_without_budget(self):
        low=replace(self.state,values={"energy":50,"coherence":39,"heat":30})
        self.assertEqual(self.sample(low),"CRITICAL")
        self.assertEqual(self.decide(status=self.sample(low),budget=0),
                         {"decision":"VALIDATED_FALLBACK_REQUIRED","spent":0})

    def test_sal_04_duplicate_cache(self):
        self.assertEqual(self.decide(cache=self.key),{"decision":"CACHE","spent":0})

    def test_sal_05_material_state_change(self):
        new=replace(self.key,authority_version="a2")
        self.assertEqual(self.decide(cache=self.key,key=new)["decision"],"WAKE_REQUEST")

    def test_sal_06_presentation_no_tactics(self):
        self.assertEqual(self.decide(replace(self.event,presentation_only=True,urgent=True)),
                         {"decision":"PRESENTATION_ONLY","spent":0})

    def test_sal_07_reject_invalid_event(self):
        for e in (replace(self.event,expires=9),replace(self.event,actor="other"),
                  replace(self.event,in_scope=False),replace(self.event,verified="true"),
                  replace(self.event,world="other"),replace(self.event,state_version=2)):
            with self.subTest(event=e):
                self.assertEqual(self.decide(e),{"decision":"IGNORE","spent":0})

    def test_sal_08_independent_gate(self):
        for c in (self.cand("denied",authority=False),self.cand("denied",consent=False),
                  self.cand("denied",independent_constraints=False)):
            r=self.select(c,self.cand("lawful"))
            self.assertEqual(r["selected"],"lawful")
            self.assertEqual(r["checks"]["denied"],"INDEPENDENT_GATE")
            self.assertNotIn("denied",r["scores"])

    def test_sal_09_quota(self):
        self.assertEqual(self.decide(replace(self.event,novel=True),budget=0),
                         {"decision":"FALLBACK_OR_ASK","spent":0})

    def test_sal_10_calibration_no_mutation(self):
        before=dict(self.state.values)
        self.assertEqual(outcome_review({"energy":80},{"energy":65},True),
                         {"status":"OBSERVED","errors":{"energy":-15}})
        self.assertEqual(self.state.values,before)
        self.assertEqual(outcome_review({"energy":80},{"energy":65},False)["status"],"UNRESOLVED")

    def test_sal_11_checkpoint_revalidation(self):
        cp=Checkpoint("companion","world",("unresolved-evidence",),"p1","r1")
        r=rehydrate(cp,permission_version="p2",rule_version="r1",current_consent=True)
        self.assertEqual(r,{"actor":"companion","world":"world",
                            "unresolved":("unresolved-evidence",),"decision":"REVALIDATE"})

    def test_sal_12_exit_no_penalty(self):
        for choice in ("exit","decline","pause"):
            r=participation(choice)
            self.assertTrue(r["exit_available"])
            self.assertEqual(r["penalty"],0)
            self.assertFalse(r["extra_authority"])

    def test_sal_13_cross_world_deny(self):
        r=traversal(source_permits=True,destination_permits=None,consent=True)
        self.assertEqual(r,{"transfer":"DENY","exit_available":True,"inherited_authority":False})

    def test_sal_14_reference_ledger_replay(self):
        receipts=[{"seq":1,"id":"r1","verified":True,"before":{"energy":50},
                   "after":{"energy":60},"reward_id":"reward-1"},
                  {"seq":2,"id":"r2","verified":True,"before":{"energy":60},
                   "after":{"energy":55}}]
        a=replay_review({"energy":50},receipts)
        self.assertEqual(a,replay_review({"energy":50},receipts))
        self.assertEqual(a,{"state":{"energy":55},"reward_receipts":("reward-1",)})
        with self.assertRaises(ValueError):
            replay_review({"energy":50},[receipts[0],dict(receipts[1],reward_id="reward-1")])

    def test_sal_15_presentation_independence(self):
        # Operational fields are identical; expressive impact is not used to gate.
        self.assertEqual(self.decide(replace(self.event,novel=True,impact=-.8)),
                         self.decide(replace(self.event,novel=True,impact=.9)))
        self.assertNotIn("sentience",self.decide())

    def test_sal_16_transfer_review(self):
        for prediction,transfer,residual in ((False,True,True),(True,False,True),(True,True,False)):
            self.assertEqual(learning_review(prediction_verified=prediction,transfer_verified=transfer,
                            residuals_preserved=residual,receipt="r"),"UNRESOLVED")
        self.assertEqual(learning_review(prediction_verified=True,transfer_verified=True,
                         residuals_preserved=True,receipt="r"),"REVIEW_ELIGIBLE")

    def test_sal_17_floor_before_utility(self):
        unsafe=self.cand("unsafe",[self.frame(100,39),self.frame(100,90)])
        safe=self.cand("safe",[self.frame(55),self.frame(60)])
        r=self.select(unsafe,safe,horizon=2)
        self.assertEqual(r["selected"],"safe")
        self.assertEqual(r["checks"]["unsafe"],"RESOURCE_BREACH")
        self.assertNotIn("unsafe",r["scores"])

    def test_sal_18_intermediate_ceiling(self):
        r=self.select(self.cand(frames=[self.frame(100,90,81),self.frame(100,90,20)]),horizon=2)
        self.assertEqual(r["checks"]["a"],"RESOURCE_BREACH")
        self.assertEqual(r["scores"],{})

    def test_sal_19_slow_drift_bypasses_habituation(self):
        old=replace(self.state,tick=8,values={"energy":50,"coherence":61,"heat":30})
        new=replace(self.state,values={"energy":50,"coherence":54,"heat":30})
        status=self.sample(new,old)
        self.assertEqual(status,"REVALIDATE")
        self.assertEqual(self.decide(status=status,cache=self.key,budget=0),
                         {"decision":"REVALIDATE_OR_FALLBACK","spent":0})

    def test_sal_20_stable_repetition(self):
        previous=replace(self.state,tick=9)
        self.assertEqual(self.sample(previous=previous),"STABLE")
        self.assertEqual(self.decide(status=self.sample(previous=previous),cache=self.key),
                         {"decision":"CACHE","spent":0})

    def test_sal_21_recovery(self):
        bad=replace(self.state,values={"energy":50,"coherence":35,"heat":30})
        ordinary=self.cand("ordinary",[self.frame(coherence=45)])
        recovery=self.cand("recover",[self.frame(coherence=38)],recovery=True,recovery_authorized=True)
        r=self.select(ordinary,recovery,state=bad)
        self.assertEqual(r["decision"],"RECOVERY_REVIEW")
        self.assertEqual(r["selected"],"recover")
        self.assertEqual(r["scores"],{})
        self.assertEqual(r["checks"]["ordinary"],"RECOVERY_REQUIRED")
        self.assertEqual(self.select(replace(recovery,recovery_authorized=False),state=bad)["decision"],"FALLBACK_OR_ASK")
        self.assertEqual(self.select(replace(recovery,trajectory=(self.frame(coherence=34),)),state=bad)["checks"]["recover"],"RESOURCE_BREACH")

    def test_sal_22_unknown_is_not_eligibility(self):
        stale=self.cand(evidence_tick=7)
        self.assertEqual(self.select(stale)["checks"]["a"],"UNKNOWN_FORECAST")
        self.assertEqual(self.sample(forecast=None),"REVALIDATE")
        self.assertEqual(self.decide(status=self.sample(forecast=None),budget=0)["spent"],0)
        self.assertEqual(self.sample(replace(self.state,verified=False)),"UNKNOWN")

    def test_sal_23_help_decline_pause(self):
        for choice in ("ask","decline","pause"):
            r=participation(choice)
            self.assertTrue(r["help_available"] and r["exit_available"])
            self.assertFalse(r["extra_authority"])
            self.assertEqual(r["penalty"],0)

    def test_reject_missing_nonfinite_and_truthy(self):
        for frame in ({},self.frame(heat=float("nan")),self.frame(energy=True),
                      dict(self.frame(),energy=(90,80))):
            self.assertEqual(self.select(self.cand(frames=[frame]))["checks"]["a"],"UNKNOWN_FORECAST")
        self.assertEqual(self.select(self.cand(authority="false"))["checks"]["a"],"INDEPENDENT_GATE")

    def test_tie_no_arbitrary_selection(self):
        r=self.select(self.cand("a"),self.cand("b"))
        self.assertEqual(r["decision"],"ASK")
        self.assertIsNone(r["selected"])

    def test_recovery_cannot_create_new_opposite_breach(self):
        bad=replace(self.state,values={"energy":50,"coherence":35,"heat":30})
        c=self.cand(frames=[self.frame(coherence=101)],recovery=True,recovery_authorized=True)
        self.assertEqual(self.select(c,state=bad)["checks"]["a"],"RESOURCE_BREACH")


if __name__ == "__main__":
    unittest.main()
