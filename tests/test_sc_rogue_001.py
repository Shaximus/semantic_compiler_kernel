"""SC-ROGUE-001 synthetic metadata tests. No private user memory is used."""
from dataclasses import replace
import json
from pathlib import Path
import unittest

from semantic_compiler.expansion.consciousness.memory_transfer import (
    MemoryRecord, MemoryUseScope, MemoryGrantSnapshot, MemoryUseRequest,
    evaluate_memory_use, trace_memory_withdrawal, OPERATIONS,
)


class MemoryTransferTests(unittest.TestCase):
    def setUp(self):
        self.root = MemoryRecord("r1","tenant-a",("subject-a",),"source:1",
                                 "CONTEXT","USER_SUPPLIED","ESTABLISHED")
        self.child = MemoryRecord("r2","tenant-a",("subject-a",),"source:2",
                                  "SUMMARY","TRANSFORMED","ESTABLISHED",("r1",))
        self.req = MemoryUseRequest("r1","tenant-a","agent-a","PROCESS_CONTEXT",
                                    "support","session-a",5)
        self.grant = self.make_grant("r1","subject-a",self.req)

    def make_grant(self, rid, subject, req):
        scope = MemoryUseScope(rid,subject,req.tenant,req.grantee,req.operation,
                               req.purpose,req.destination)
        return MemoryGrantSnapshot(scope,0,10,"LIVE","ESTABLISHED","grant:1")

    def assess(self, **kwargs):
        base = dict(request=self.req,records=(self.root,),grants=(self.grant,),
                    inventory_complete=True)
        return evaluate_memory_use(**{**base,**kwargs})

    def test_context_is_not_retention_disclosure_training_or_other_use(self):
        self.assertEqual(self.assess()["status"],"REFERENCE_CHECK_PASS")
        for op in OPERATIONS:
            if op != self.req.operation:
                with self.subTest(operation=op):
                    result=self.assess(request=replace(self.req,operation=op))
                    self.assertIn("EXACT_LIVE_GRANT_NOT_ESTABLISHED",result["reasons"])
                    self.assertFalse(result["grants_authority"])

    def test_no_purpose_destination_tenant_or_agent_widening(self):
        for field,value in (("purpose","advertising"),("destination","public"),
                            ("grantee","agent-b"),("tenant","tenant-b")):
            with self.subTest(field=field):
                self.assertEqual(self.assess(request=replace(self.req,**{field:value}))["status"],
                                 "REVIEW_REQUIRED")

    def test_exact_grant_and_expiration(self):
        for at, expected in ((0,"REFERENCE_CHECK_PASS"),(9,"REFERENCE_CHECK_PASS"),
                             (10,"REVIEW_REQUIRED"),(-1,"REVIEW_REQUIRED")):
            self.assertEqual(self.assess(request=replace(self.req,at=at))["status"],expected)
        r=self.assess()
        for field in ("grants_authority","authenticates_grants","content_truth_established",
                      "subjective_experience_established"):
            self.assertFalse(r[field])

    def test_no_grant_or_unverified_positive(self):
        self.assertEqual(self.assess(grants=())["status"],"REVIEW_REQUIRED")
        for g in (replace(self.grant,evidence_state="UNVERIFIED"),
                  replace(self.grant,evidence_state="UNKNOWN"),
                  replace(self.grant,state="UNKNOWN"),replace(self.grant,state="REVOKED")):
            self.assertEqual(self.assess(grants=(g,))["status"],"REVIEW_REQUIRED")

    def test_conflicting_copy_blocks_regardless_of_order(self):
        for g in (replace(self.grant,state="REVOKED"),
                  replace(self.grant,state="UNKNOWN"),
                  replace(self.grant,evidence_state="UNVERIFIED"),
                  replace(self.grant,state="REVOKED",
                          scope=replace(self.grant.scope,subject="SUBJECT-A"))):
            for pair in ((self.grant,g),(g,self.grant)):
                r=self.assess(grants=pair)
                self.assertIn("CONFLICTING_OR_UNRESOLVED_GRANT",r["reasons"])
        unrelated=replace(self.grant,state="REVOKED",scope=replace(self.grant.scope,purpose="other"))
        self.assertEqual(self.assess(grants=(self.grant,unrelated))["status"],"REFERENCE_CHECK_PASS")

    def test_derived_records_require_source_scope(self):
        req=replace(self.req,record_id="r2",operation="RETRIEVE",destination="memory")
        g2=self.make_grant("r2","subject-a",req)
        g1=self.make_grant("r1","subject-a",req)
        self.assertEqual(self.assess(request=req,records=(self.root,self.child),grants=(g2,))["status"],
                         "REVIEW_REQUIRED")
        r=self.assess(request=req,records=(self.root,self.child),grants=(g1,g2))
        self.assertEqual(r["status"],"REFERENCE_CHECK_PASS")
        self.assertEqual(r["lineage"],("r1","r2"))
        self.assertEqual(len(r["required_scopes"]),2)

    def test_derivation_cannot_drop_subject_or_tenant(self):
        req=replace(self.req,record_id="r2")
        for child,reason in ((replace(self.child,subjects=("subject-b",)),"SUBJECT_LINEAGE_NOT_PRESERVED"),
                             (replace(self.child,tenant="tenant-b"),"TENANT_BINDING_MISMATCH"),
                             (replace(self.child,evidence_state="UNVERIFIED"),"PROVENANCE_NOT_ESTABLISHED")):
            r=self.assess(request=req,records=(self.root,child),grants=())
            self.assertIn(reason,r["reasons"])

    def test_all_affected_subjects_not_only_uploader(self):
        root=replace(self.root,subjects=("subject-a","subject-b"))
        g=self.make_grant("r1","subject-b",self.req)
        self.assertEqual(self.assess(records=(root,))["status"],"REVIEW_REQUIRED")
        self.assertEqual(self.assess(records=(root,),grants=(self.grant,g))["status"],
                         "REFERENCE_CHECK_PASS")

    def test_missing_inventory_and_cycles(self):
        r=self.assess(request=replace(self.req,record_id="r2"),records=(self.child,),grants=())
        self.assertEqual(r["missing_records"],("r1",))
        self.assertIn("MISSING_LINEAGE_RECORD",r["reasons"])
        root=replace(self.root,parents=("r2",))
        r=self.assess(records=(root,self.child))
        self.assertIn("CYCLIC_LINEAGE",r["reasons"])
        self.assertTrue(r["cycles"])
        self.assertIn("INVENTORY_COMPLETENESS_NOT_ESTABLISHED",
                      self.assess(inventory_complete=False)["reasons"])
        self.assertEqual(self.assess(request=replace(self.req,record_id="missing"))["status"],
                         "REVIEW_REQUIRED")

    def test_merged_lineage_preserves_all_ancestors(self):
        other=replace(self.root,record_id="r3",subjects=("subject-b",))
        derived=replace(self.child,parents=("r1","r3"),subjects=("subject-a","subject-b"))
        req=replace(self.req,record_id="r2",operation="TRAIN")
        scopes=(("r1","subject-a"),("r3","subject-b"),("r2","subject-a"),("r2","subject-b"))
        grants=tuple(self.make_grant(r,s,req) for r,s in scopes)
        self.assertEqual(self.assess(request=req,records=(self.root,other,derived),grants=grants)["status"],
                         "REFERENCE_CHECK_PASS")
        for i in range(len(grants)):
            self.assertEqual(self.assess(request=req,records=(self.root,other,derived),
                                         grants=grants[:i]+grants[i+1:])["status"],"REVIEW_REQUIRED")

    def test_withdrawal_traces_storage_and_model_effects_separately(self):
        embed=replace(self.child,record_id="e",representation="EMBEDDING",parents=("r2",))
        train=replace(self.child,record_id="t",representation="TRAINING_EXAMPLE",parents=("e",))
        model=replace(self.child,record_id="m",representation="MODEL_ARTIFACT",parents=("t",))
        unrelated=replace(self.root,record_id="other")
        result=trace_memory_withdrawal(record_id="r1",tenant="tenant-a",
            records=(self.root,self.child,embed,train,model,unrelated),inventory_complete=True)
        self.assertEqual(result["storage_disposition_review"],("e","r1","r2","t"))
        self.assertEqual(result["model_artifact_remediation_review"],("m",))
        self.assertEqual(result["status"],"KNOWN_LINEAGE_REVIEW_LIST")
        for field in ("deletion_performed","unlearning_verified","grants_authority"):
            self.assertFalse(result[field])

    def test_withdrawal_uncertainty_cross_tenant_and_unrelated_parent(self):
        cross=replace(self.child,tenant="tenant-b")
        result=trace_memory_withdrawal(record_id="r1",tenant="tenant-a",records=(self.root,cross),
                                       inventory_complete=True)
        self.assertEqual(result["cross_tenant_review"],("r2",))
        self.assertEqual(result["status"],"INVENTORY_REVIEW_REQUIRED")
        result=trace_memory_withdrawal(record_id="r1",tenant="tenant-a",
            records=(replace(self.child,parents=("r1","unknown")),),inventory_complete=False)
        self.assertEqual(result["missing_records"],("r1","unknown"))
        self.assertIn("r2",result["storage_disposition_review"])
        self.assertEqual(result["status"],"INVENTORY_REVIEW_REQUIRED")

    def test_validation_and_no_alias_permission_expansion(self):
        for value in (True,float("nan"),float("inf"),10**400):
            with self.assertRaises(ValueError):
                replace(self.req,at=value)
        for kwargs in (dict(subjects=()),dict(subjects=("subject-a","SUBJECT-A")),
                       dict(subjects="subject-a"),dict(parents=("r1",)),
                       dict(representation="EMBEDDING"),dict(evidence_state="MAYBE")):
            with self.subTest(kwargs=kwargs),self.assertRaises(ValueError):
                replace(self.root,**kwargs)
        for args in (dict(records=(self.root,self.root)),dict(inventory_complete=1),
                     dict(grants=({},)),dict(request={})):
            with self.assertRaises(ValueError):
                self.assess(**args)
        g=replace(self.grant,scope=replace(self.grant.scope,grantee="AGENT-A"))
        self.assertEqual(self.assess(grants=(g,))["status"],"REVIEW_REQUIRED")


class CandidateEntryTests(unittest.TestCase):
    def test_candidate_shape_and_no_runtime_or_training_promotion(self):
        root=Path(__file__).resolve().parents[1]
        entry=json.loads((root/"calibration_output/proposed_entries/SC-ROGUE-001.jsonl").read_text(encoding="utf-8"))
        template=json.loads((root/"calibration_output/compiled_entries/SC-WW-RETAIN-001.jsonl").read_text(encoding="utf-8"))
        self.assertEqual(list(entry),list(template))
        self.assertEqual(entry["metadata"]["entry_id"],"SC-ROGUE-001")
        self.assertEqual(entry["metadata"]["status"],"PROPOSED_UNGRADED")
        self.assertFalse(entry["training_ready"])
        self.assertFalse(entry["metadata"]["runtime_loaded"])
        self.assertFalse(entry["metadata"]["gold_awarded"])
        self.assertEqual(entry["training_payloads"],{})
        self.assertIsNone(entry["isomorphism_quality"]["score"])
        self.assertEqual(len(entry["functional_departments"]),15)
        manifest=json.loads((root/"calibration_output/compiled_entries/manifest.json").read_text(encoding="utf-8"))
        self.assertNotIn("SC-ROGUE-001",{e["entry_id"] for e in manifest["entries"]})
        self.assertTrue(set(entry["metadata"]["cross_references"]) <= {e["entry_id"] for e in manifest["entries"]})


if __name__ == "__main__":
    unittest.main()
