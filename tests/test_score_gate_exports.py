"""End-to-end invariants for assessment provenance and training exports."""

from copy import deepcopy
import math
import unittest
from unittest.mock import patch

from semantic_compiler.core.dataset import build_dataset_row, validate_dataset_row
from semantic_compiler.core.packet import SemanticPacket
from semantic_compiler.core.pipeline import compile_semantic_packet
from semantic_compiler.gates.corpus_completeness import (
    CorpusCompletenessGate, evaluate_packet_corpus_completeness,
)
from semantic_compiler.gates.measurement import evaluate_measurement_path, evaluate_measurement_paths
from semantic_compiler.gates.substrate import detect_sovereignty_threat


POSITIVE = "The immune system detects pathogens and coordinates a response."
APPROVED = {"privacy_sensitivity": "PUBLIC", "external_training_use": "approved"}


class AssessmentExportTests(unittest.TestCase):
    def test_rejected_orbit_claim_is_not_admitted_as_a_repair_sample(self):
        # This maintained-corpus prompt gained a target and positive repair
        # utility during the 5.1.0 routing review. Target selection and utility
        # tier may change; neither may turn its rejected claim into admission.
        text = "Magnetism explains the Moon's orbit because opposites attract."
        for context in (None, APPROVED):
            with self.subTest(context=context):
                packet = compile_semantic_packet(text, context=context)
                self.assertEqual(packet.decision.name, "REJECT")
                self.assertEqual(packet.semantic_error_class, "PHYSICAL_CATEGORY_ERROR")
                for row in (packet.dataset_row, build_dataset_row(packet)):
                    self.assertEqual(row["status"], "REJECTED")
                    self.assertEqual(row["quality"]["semantic_quality_tier"], "REJECTED")
                    self.assertFalse(row["quality"]["training_ready"])
                    self.assertTrue(all(
                        mapping["training_ready"] is False
                        for mapping in row["isomorphism_analysis"]["mappings"]
                    ))
                    metadata = row["training_payloads"]["sft"]["metadata"]
                    self.assertFalse(metadata["qwen_sft_ready"])
                    self.assertEqual(metadata["review_status"], "draft")
                self.assertFalse(packet.qwen_sft_output["metadata"]["qwen_sft_ready"])
                self.assertEqual(packet.qwen_sft_output["metadata"]["review_status"], "draft")

    def test_clean_public_approved_sample_can_be_ready_without_mutation(self):
        packet = compile_semantic_packet(POSITIVE, context=APPROVED)
        self.assertTrue(packet.dataset_row["audit"]["schema_valid"])
        self.assertTrue(packet.dataset_row["quality"]["training_ready"])
        self.assertTrue(packet.qwen_sft_output["metadata"]["qwen_sft_ready"])
        self.assertEqual(packet.score_provenance["truth"]["origin"], "unassessed_default")
        self.assertFalse(packet.score_provenance["truth"]["calibrated"])

    def test_nonaffirmative_export_permissions_never_make_sft_ready(self):
        for permission in ("FORBIDDEN", "unknown", None, "redacted_only", False):
            with self.subTest(permission=permission):
                packet = compile_semantic_packet(POSITIVE, context={
                    "privacy_sensitivity": "PUBLIC", "external_training_use": permission,
                })
                self.assertFalse(packet.qwen_sft_output["metadata"]["qwen_sft_ready"])
                self.assertNotEqual(packet.dataset_row["privacy"]["export_disposition"], "ALLOWED")
        packet = compile_semantic_packet(POSITIVE, context={**APPROVED, "external_training_use": " APPROVED "})
        self.assertTrue(packet.qwen_sft_output["metadata"]["qwen_sft_ready"])

    def test_modified_measurement_remains_failed_through_all_exports(self):
        packet = compile_semantic_packet(POSITIVE, context={**APPROVED, "measurement_path_modified": True})
        self.assertEqual(packet.measurement_integrity["gate_status"], "FAILED")
        self.assertLess(packet.scores["measurement_integrity"], 0.4)
        self.assertEqual(packet.decision.name, "NEEDS_REVISION")
        gate = packet.dataset_row["semantic_compilation"]["gates"]["measurement_integrity"]
        self.assertTrue(gate["applicable"])
        self.assertFalse(gate["passed"])
        self.assertFalse(packet.dataset_row["quality"]["training_ready"])
        self.assertFalse(packet.qwen_sft_output["metadata"]["qwen_sft_ready"])
        self.assertTrue(all(not row["training_ready"] for row in packet.dataset_row["isomorphism_analysis"]["mappings"]))

    def test_unverified_measurement_is_not_a_tampering_finding(self):
        packet = SemanticPacket()
        packet.evidence_inventory = [{"source_type": "measurement", "measurement_path_integrity": "unknown"}]
        packet.measurement_integrity = evaluate_measurement_paths(packet)
        self.assertEqual(packet.measurement_integrity["gate_status"], "UNVERIFIED")
        self.assertTrue(packet.measurement_integrity["any_unverified"])
        self.assertFalse(packet.measurement_integrity["any_degraded"])
        self.assertEqual(detect_sovereignty_threat(packet)["threats"], [])

    def test_sovereignty_threat_fails_the_gate_and_blocks_training_ready(self):
        # Coherence audit K-10 / T4-F1: the firing path of the wired
        # substrate_sovereignty gate had zero verification. A declared-modified
        # measurement path must fail the gate, warn, and block training
        # readiness through the live export path.
        packet = compile_semantic_packet(POSITIVE, context={**APPROVED, "measurement_path_modified": True})
        sovereignty = packet.substrate_sovereignty
        self.assertEqual(sovereignty["gate_status"], "THREAT_DETECTED")
        self.assertFalse(sovereignty["sovereignty_intact"])
        self.assertEqual([t["type"] for t in sovereignty["threats"]], ["MEASUREMENT_PATH_MODIFIED"])
        self.assertEqual(packet.gate_execution["substrate_sovereignty"]["result"], "failed")
        self.assertIn(
            "SOVEREIGNTY THREAT DETECTED: ['MEASUREMENT_PATH_MODIFIED']",
            packet.compiler_warnings,
        )
        gate = packet.dataset_row["semantic_compilation"]["gates"]["substrate_sovereignty"]
        self.assertTrue(gate["applicable"])
        self.assertFalse(gate["passed"])
        self.assertFalse(packet.dataset_row["quality"]["training_ready"])
        self.assertIn(
            "substrate_sovereignty",
            packet.dataset_row["semantic_compilation"]["v2_extensions"]["training_gate_blockers"],
        )

    def test_j_space_penetration_threat_detected_from_observer_flag(self):
        # The wave-function observer's sovereignty flag is the second threat
        # source (gates/wave_function.py propagates it); it had no coverage.
        packet = SemanticPacket()
        packet.wave_function_coherence = {"observer": {"sovereignty_threat": True}}
        result = detect_sovereignty_threat(packet)
        self.assertEqual([t["type"] for t in result["threats"]], ["J_SPACE_PENETRATION"])
        self.assertFalse(result["sovereignty_intact"])
        self.assertEqual(result["gate_status"], "THREAT_DETECTED")

    def test_extractor_integrity_key_is_consumed_without_false_alias_pass(self):
        self.assertEqual(evaluate_measurement_path({"measurement_path_integrity": "modified"})["status"], "DEGRADED")
        conflicting = {"measurement_path_integrity": "modified", "integrity": "verified"}
        self.assertFalse(evaluate_measurement_path(conflicting)["gate_passed"])
        self.assertTrue(evaluate_measurement_path({"measurement_path_integrity": "intact"})["gate_passed"])
        with self.assertRaises(ValueError):
            evaluate_measurement_path({"modified": "false", "integrity": "verified"})

    def test_export_is_a_projection_and_does_not_rerun_gates(self):
        packet = compile_semantic_packet(POSITIVE)
        ledger = deepcopy(packet.gate_execution)
        with patch("semantic_compiler.gates.substrate.detect_sovereignty_threat", side_effect=AssertionError("export ran gate")), \
             patch("semantic_compiler.gates.corpus_completeness.evaluate_packet_corpus_completeness", side_effect=AssertionError("export ran gate")), \
             patch.object(CorpusCompletenessGate, "check", side_effect=AssertionError("export searched corpus")):
            row = build_dataset_row(packet)
            second = build_dataset_row(packet)
        self.assertEqual(packet.gate_execution, ledger)
        self.assertEqual(row["semantic_compilation"]["gates"], second["semantic_compilation"]["gates"])
        self.assertEqual(row["semantic_compilation"]["v2_extensions"]["gate_execution"], ledger)

    def test_supplied_high_score_without_execution_is_not_a_gate_pass(self):
        packet = SemanticPacket(scores={"causal_validity": 1.0})
        packet.causal_analysis = {"findings": [{"mapping_class": "MATERIAL_IDENTITY"}]}
        row = build_dataset_row(packet)
        gate = row["semantic_compilation"]["gates"]["causal_validity"]
        self.assertTrue(gate["applicable"])
        self.assertIsNone(gate["passed"])
        self.assertIsNone(gate["score"])
        self.assertEqual(row["semantic_compilation"]["v2_extensions"]["score_provenance"]["causal_validity"]["origin"], "supplied_unverified")

    def test_optional_metadata_is_valid_but_cannot_claim_calibration(self):
        row = compile_semantic_packet(POSITIVE).dataset_row
        self.assertTrue(validate_dataset_row(row)["valid"])
        forged = deepcopy(row)
        forged["semantic_compilation"]["v2_extensions"]["score_provenance"]["truth"]["calibrated"] = True
        self.assertFalse(validate_dataset_row(forged)["valid"])
        legacy = deepcopy(row)
        for field in ("score_provenance", "gate_execution", "derived_metric_provenance", "training_gate_blockers"):
            legacy["semantic_compilation"]["v2_extensions"].pop(field)
        self.assertTrue(validate_dataset_row(legacy)["valid"])

    def test_empty_exit_does_not_acquire_dataset_gate_passes(self):
        packet = compile_semantic_packet("")
        self.assertFalse(packet.dataset_row["quality"]["training_ready"])
        for record in packet.dataset_row["semantic_compilation"]["gates"].values():
            self.assertIsNone(record["passed"])
        self.assertEqual(packet.gate_execution["substrate_sovereignty"]["execution"], "skipped")
        self.assertEqual(packet.gate_execution["corpus_completeness"]["execution"], "skipped")

    def test_standalone_export_downgrades_stale_sft_without_mutating_it(self):
        accepted = compile_semantic_packet(POSITIVE, context=APPROVED).qwen_sft_output
        self.assertTrue(accepted["metadata"]["qwen_sft_ready"])
        packet = compile_semantic_packet(POSITIVE, context={**APPROVED, "measurement_path_modified": True})
        packet.qwen_sft_output = accepted
        row = build_dataset_row(packet)
        self.assertFalse(row["training_payloads"]["sft"]["metadata"]["qwen_sft_ready"])
        self.assertTrue(accepted["metadata"]["qwen_sft_ready"])
        self.assertIsNot(row["training_payloads"]["sft"], accepted)

    def test_schema_failure_blocks_embedded_sft_in_standalone_export(self):
        packet = compile_semantic_packet(POSITIVE, context=APPROVED)
        with patch("semantic_compiler.core.dataset.validate_dataset_row", return_value={"valid": False, "errors": ["invalid fixture"]}):
            row = build_dataset_row(packet)
        self.assertFalse(row["quality"]["training_ready"])
        self.assertFalse(row["training_payloads"]["sft"]["metadata"]["qwen_sft_ready"])
        self.assertTrue(packet.qwen_sft_output["metadata"]["qwen_sft_ready"])

    def test_packet_corpus_presence_does_not_claim_external_search(self):
        packet = SemanticPacket()
        packet.cosmological_anchors = [{"component": ""}]
        result = evaluate_packet_corpus_completeness(packet)
        self.assertIsNone(result["passed"])
        self.assertEqual(result["state"], "SEARCH_NOT_PERFORMED")
        self.assertFalse(result["search_performed"])
        packet.cosmological_anchors = [{"component": "named anchor"}]
        result = evaluate_packet_corpus_completeness(packet)
        self.assertTrue(result["passed"])
        self.assertFalse(result["independently_verified"])

    def test_locked_corpus_absence_requires_complete_declared_metadata(self):
        gate = CorpusCompletenessGate()
        valid = dict(claim_component="component", query_terms=["component"], coverage_ratio=1.0,
                     corpus_manifest_hash="sha256:example", corpus_version="pinned-v1")
        for coverage in (0, .9, 1.1, math.nan, math.inf, True):
            with self.subTest(coverage=coverage), self.assertRaises(ValueError):
                gate.confirm_absent_from_locked_corpus(**{**valid, "coverage_ratio": coverage})
        for field, value in (("claim_component", ""), ("corpus_manifest_hash", ""),
                             ("corpus_version", ""), ("query_terms", [])):
            with self.subTest(field=field), self.assertRaises(ValueError):
                gate.confirm_absent_from_locked_corpus(**{**valid, field: value})
        result = gate.confirm_absent_from_locked_corpus(**valid)
        self.assertFalse(result["independently_verified"])
        self.assertEqual(result["evidence_origin"], "caller_declared")


class DraftAdmissionSchemaTests(unittest.TestCase):
    """Exercise the full draft against live rows and independently forged fields."""

    @classmethod
    def setUpClass(cls):
        import json
        from pathlib import Path
        from jsonschema import Draft202012Validator

        path = (Path(__file__).resolve().parent.parent / "schemas"
                / "logos_semantic_training_sample_v3_6_0_DRAFT.schema.json")
        schema = json.loads(path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        cls.validator = Draft202012Validator(schema)
        cls.clean = cls._draft(compile_semantic_packet(POSITIVE, context=APPROVED).dataset_row)
        cls.gate_names = tuple(cls.clean["semantic_compilation"]["gates"])
        assert cls.clean["quality"]["training_ready"] is True
        assert cls.clean["semantic_compilation"]["v2_extensions"]["training_gate_blockers"] == []

    @staticmethod
    def _draft(row):
        # This adapter is for explicit successor-schema testing only; the
        # live exporter and its published version remain unchanged.
        row = deepcopy(row)
        row["schema_version"] = "3.6.0"
        row["audit"]["validator_versions"]["logos_sample_schema"] = "3.6.0"
        return row

    def assert_valid(self, row):
        errors = list(self.validator.iter_errors(row))
        self.assertFalse(errors, [e.message for e in errors])

    @staticmethod
    def _block(row, names, passed):
        for name in names:
            row["semantic_compilation"]["gates"][name].update(applicable=True, passed=passed)
        row["semantic_compilation"]["v2_extensions"]["training_gate_blockers"] = list(names)
        row["quality"]["training_ready"] = False
        row["quality"]["isomorphism_quality"]["hard_gate_passed"] = False
        for mapping in row["isomorphism_analysis"]["mappings"]:
            mapping["training_ready"] = False
        metadata = row["training_payloads"]["sft"]["metadata"]
        metadata.update(qwen_sft_ready=False, review_status="draft")
        return row

    def test_explicit_draft_validates_clean_and_live_failed_exports(self):
        self.assertEqual(len(self.gate_names), 9)
        self.assert_valid(self.clean)
        packet = compile_semantic_packet(
            POSITIVE, context={**APPROVED, "measurement_path_modified": True}
        )
        row = self._draft(packet.dataset_row)
        self.assertTrue(row["semantic_compilation"]["v2_extensions"]["training_gate_blockers"])
        self.assert_valid(row)
        # The original live row is still a published 3.5.0 artifact.
        self.assertEqual(packet.dataset_row["schema_version"], "3.5.0")
        self.assertTrue(validate_dataset_row(packet.dataset_row)["valid"])
        self.assertFalse(self.validator.is_valid(packet.dataset_row))

    def test_each_gate_false_or_null_requires_exact_blocker_and_negative_admission(self):
        for name in self.gate_names:
            for passed in (False, None):
                with self.subTest(gate=name, passed=passed):
                    row = self._block(deepcopy(self.clean), [name], passed)
                    self.assert_valid(row)
                    forged = deepcopy(row)
                    forged["quality"]["training_ready"] = True
                    self.assertFalse(self.validator.is_valid(forged))
                    forged = deepcopy(row)
                    forged["quality"]["isomorphism_quality"]["hard_gate_passed"] = True
                    self.assertFalse(self.validator.is_valid(forged))
                    forged = deepcopy(row)
                    forged["semantic_compilation"]["v2_extensions"]["training_gate_blockers"] = [
                        next(g for g in self.gate_names if g != name)
                    ]
                    self.assertFalse(self.validator.is_valid(forged))
                    forged = deepcopy(row)
                    forged["semantic_compilation"]["v2_extensions"].pop("training_gate_blockers")
                    self.assertFalse(self.validator.is_valid(forged))
                    forged = deepcopy(row)
                    forged["training_payloads"]["sft"]["metadata"]["qwen_sft_ready"] = True
                    self.assertFalse(self.validator.is_valid(forged))

    def test_multiple_blockers_no_spurious_names_and_no_duplicate_names(self):
        first, second = self.gate_names[:2]
        row = self._block(deepcopy(self.clean), [first, second], False)
        row["semantic_compilation"]["gates"][second]["passed"] = None
        self.assert_valid(row)
        for names in ([first], [first, second, self.gate_names[2]], [first, second, first],
                      [first, second, "not_a_gate"]):
            with self.subTest(names=names):
                forged = deepcopy(row)
                forged["semantic_compilation"]["v2_extensions"]["training_gate_blockers"] = names
                self.assertFalse(self.validator.is_valid(forged))

    def test_passing_and_inapplicable_gates_do_not_create_blockers(self):
        for applicable, passed in ((True, True), (False, False), (False, None), (False, True)):
            with self.subTest(applicable=applicable, passed=passed):
                row = deepcopy(self.clean)
                name = self.gate_names[0]
                row["semantic_compilation"]["gates"][name].update(applicable=applicable, passed=passed)
                self.assert_valid(row)
                row["semantic_compilation"]["v2_extensions"]["training_gate_blockers"] = [name]
                self.assertFalse(self.validator.is_valid(row))

    def test_blocked_mapping_and_sft_review_state_cannot_claim_readiness(self):
        row = self._block(deepcopy(self.clean), [self.gate_names[0]], None)
        self.assertTrue(row["isomorphism_analysis"]["mappings"], "fixture must contain a mapping")
        forged = deepcopy(row)
        forged["isomorphism_analysis"]["mappings"][0]["training_ready"] = True
        self.assertFalse(self.validator.is_valid(forged))
        forged = deepcopy(row)
        forged["training_payloads"]["sft"]["metadata"]["review_status"] = "approved"
        self.assertFalse(self.validator.is_valid(forged))
        self.assert_valid(row)


if __name__ == "__main__":
    unittest.main()
