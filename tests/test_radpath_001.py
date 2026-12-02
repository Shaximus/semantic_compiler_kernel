"""Source, scope and non-scoring boundaries for the RADPATH replacement drop.

These tests do not execute a violence-risk model. They prevent the illustrative
research record from becoming an empirical or individual scoring claim.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
COMPILED = ROOT / "calibration_output/compiled_entries"
SOURCE_PATH = ROOT / "patches/incoming-20261201/entries/INVARIANT_ENTRY_SC-IT-RADPATH-001.jsonl"
ENTRY_PATH = COMPILED / "SC-IT-RADPATH-001.jsonl"
SOURCE = json.loads(SOURCE_PATH.read_text(encoding="utf-8"))
ENTRY = json.loads(ENTRY_PATH.read_text(encoding="utf-8"))
TEMPLATE = json.loads((COMPILED / "DOMAIN_EXPANSION_COMPILER_ENTRY_SC-DE-001.jsonl").read_text(encoding="utf-8"))
MODEL = ENTRY["v2_extensions"]["mathematical_model"]


class RadpathSourceAndShapeTests(unittest.TestCase):
    def test_source_preserved_short_input_and_canonical_shape(self):
        self.assertEqual(list(ENTRY), list(TEMPLATE))
        self.assertEqual(len(ENTRY_PATH.read_text(encoding="utf-8").splitlines()), 1)
        self.assertTrue(ENTRY["input"].startswith("SC-IT-RADPATH-001"))
        self.assertLess(len(ENTRY["input"]), 400)
        self.assertEqual(ENTRY["v2_extensions"]["source_text"], SOURCE["input"])
        self.assertIn(hashlib.sha256(SOURCE_PATH.read_bytes()).hexdigest(), ENTRY["metadata"]["source_draft"])
        expected = {item["department"] for item in TEMPLATE["functional_departments"]}
        departments = ENTRY["functional_departments"]
        self.assertEqual(len(departments), 15)
        self.assertEqual({item["department"] for item in departments}, expected)
        for department in departments:
            self.assertEqual(set(department), {"department", "expected_at_scale", "state", "status", "implication"})

    def test_supplied_assessments_preserved_without_invented_dataset_values(self):
        self.assertEqual(ENTRY["dataset_tier"], SOURCE["dataset_tier"])
        self.assertEqual(ENTRY["isomorphism_quality"]["score"], SOURCE["isomorphism_quality"]["score"])
        self.assertEqual(ENTRY["isomorphism_quality"]["confidence"], SOURCE["isomorphism_quality"]["confidence"])
        self.assertEqual(ENTRY["tier_reasons"], SOURCE["tier_reasons"])
        self.assertEqual(set(ENTRY["gates"]), set(SOURCE["gates"]))
        for name, supplied in SOURCE["gates"].items():
            with self.subTest(gate=name):
                self.assertEqual(ENTRY["gates"][name]["score"], supplied["score"])
                self.assertEqual(ENTRY["gates"][name]["passed"], supplied["passed"])
                self.assertEqual(set(ENTRY["gates"][name]), {"applicable", "passed", "score", "reason", "evidence_ids"})
        self.assertEqual(
            {c["claim_id"]: c["confidence"] for c in ENTRY["analysis"]["claims"]},
            {c["claim_id"]: c["confidence"] for c in SOURCE["analysis"]["claims"]},
        )
        self.assertTrue(all(value is None for value in ENTRY["dataset_value"].values()))
        self.assertIsNone(ENTRY["structural_skeleton"]["metrics"]["richness_score"])
        self.assertEqual(ENTRY["isomorphism_quality"]["method"], "author_supplied_preserved_not_recomputed")
        defaults = ENTRY["metadata"]["normalization_defaults"]
        self.assertIn("gates.applicable", defaults)
        self.assertIn("isomorphism_quality.hard_gate_passed", defaults)
        self.assertIn("UNASSESSED", defaults["dataset_value"])

    def test_evidence_and_reviewed_reference_resolution(self):
        claim_ids = {c["claim_id"] for c in ENTRY["analysis"]["claims"]}
        source_ids = {s["source_id"] for s in ENTRY["v2_extensions"]["research_sources"]}
        for gate in ENTRY["gates"].values():
            self.assertTrue(set(gate["evidence_ids"]) <= claim_ids)
        for claim in ENTRY["analysis"]["claims"]:
            self.assertTrue(set(claim["source_ids"]) <= source_ids)
        self.assertEqual(ENTRY["metadata"]["source_aliases"]["SC-DR-001"], "SC-DIVINE-RLHF-001")
        self.assertIn("not a global rewrite", ENTRY["metadata"]["source_alias_scope"])
        divine = json.loads((COMPILED / "divine_rlhf_compiler_entry.jsonl").read_text(encoding="utf-8"))
        self.assertEqual(divine["metadata"]["entry_id"], "SC-DIVINE-RLHF-001")
        self.assertNotIn("SC-DR-001", ENTRY["metadata"]["cross_references"])
        self.assertNotIn("SC-IT-POE-SOUL-EATER-001", ENTRY["metadata"]["cross_references"])
        self.assertEqual(ENTRY["metadata"]["cross_reference_resolution"]["SC-IT-POE-SOUL-EATER-001"]["status"], "SOURCE_REQUIRED")
        self.assertTrue((ROOT / "docs/RADPATH_PREVENTION_REVIEW.md").is_file())


class RadpathModelBoundaryTests(unittest.TestCase):
    def test_model_is_not_a_scorer_or_training_export(self):
        self.assertIs(MODEL["score_contribution"], False)
        self.assertIs(MODEL["use_for_individuals"], False)
        self.assertEqual(MODEL["implementation_status"], "NOT_IMPLEMENTED")
        self.assertIn("v2_extensions.mathematical_model", ENTRY["metadata"]["non_scoring_paths"])
        self.assertIs(ENTRY["training_ready"], False)
        self.assertEqual(ENTRY["training_payloads"]["sft"]["messages"], [])
        self.assertNotIn("mathematical_model", ENTRY)

    def test_equilibrium_records_positive_relief_and_zero_relief_cases(self):
        equilibrium = MODEL["equilibrium"]
        self.assertIs(equilibrium["requires_constant_load_and_coefficients"], True)
        cases = {case["condition"]: case for case in equilibrium["cases"]}
        self.assertIs(cases["a > 0"]["finite_equilibrium"], True)
        self.assertIs(cases["a = 0 and L > 0"]["finite_equilibrium"], False)
        self.assertIn("P0 + L t", cases["a = 0 and L > 0"]["trajectory"])
        self.assertIn("no unique", cases["a = 0 and L = 0"]["expression"])
        self.assertIn("not a history-independent", equilibrium["limitation"])

    def test_factorization_cannot_claim_sequential_necessity_or_zero_risk(self):
        factorization = MODEL["factorization"]
        self.assertEqual(factorization["status"], "ILLUSTRATIVE_ASSUMPTION_ONLY")
        self.assertEqual(factorization["three_n_constructs"], ["need", "narrative", "network"])
        for key in ("is_calibrated_probability", "necessary_factors_established",
                    "zero_factor_establishes_zero_real_world_risk", "three_n_mandatory_order"):
            self.assertIs(factorization[key], False)
        self.assertIn("not retained as a valid bounded mapping", factorization["network_mapping"])
        self.assertIn("cannot be mapped to theta alone", MODEL["intervention_limits"])

    def test_research_scope_and_substrate_boundaries_remain_explicit(self):
        sources = {s["source_id"]: s for s in ENTRY["v2_extensions"]["research_sources"]}
        jasko = sources["SRC-RP-JASKO-2017"]
        self.assertEqual(jasko["publication_year"], 2017)
        self.assertEqual(jasko["first_online"], "2016-11-28")
        self.assertIn("not a representative general-population", jasko["evidence_scope"])
        leakage = sources["SRC-RP-LEAKAGE-2021"]
        self.assertIn("79 of 170", leakage["evidence_scope"])
        self.assertIn("not proof of safety", leakage["evidence_scope"])
        for mapping in ENTRY["isomorphism_analysis"]["mappings"]:
            self.assertIs(mapping["substrate_confusion_check"], True)
            self.assertIs(mapping["positional_claims_permitted"], True)
            self.assertTrue(mapping["residual_mismatches"])
            self.assertNotIn("identity_claim_allowed", mapping)
        self.assertIn("deployed software can harm people", MODEL["AI_analogy"])


if __name__ == "__main__":
    unittest.main()
