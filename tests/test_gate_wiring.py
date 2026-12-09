"""End-to-end checks for score/gate producer-consumer integration.

These cases enter the public compiler without injecting finished gate findings.
Separate component tests cover typed mappings that callers can evaluate directly.
"""
from copy import deepcopy
import json
import unittest
from pathlib import Path

from semantic_compiler.core.decisions import decide_packet, route_packet
from semantic_compiler.core.packet import SemanticPacket
from semantic_compiler.core.pipeline import (
    build_qwen_sft_output,
    compile_semantic_packet,
    detect_category_errors,
)
from semantic_compiler.core.scoring import HARD_GATE_NAMES, score_packet
from semantic_compiler.core.types import Decision, PrivacySensitivity
from semantic_compiler.gates.authority import scan_approval_vectors
from semantic_compiler.gates.boundaries import enforce_boundary_preservation
from semantic_compiler.gates.causality import separate_causality_from_analogy
from semantic_compiler.gates.scale import enforce_scale_separation
from semantic_compiler.gates.security import scan_semantic_and_operational_risk


ANALOGY = "The nervous system is like a computer network: both transmit signals between components."


class CategoryWiringTests(unittest.TestCase):
    def test_real_category_error_reaches_packet_summary_and_rejection(self):
        packet = compile_semantic_packet("Magnetism explains the Moon's orbit because opposites attract.")
        self.assertEqual(packet.decision, Decision.REJECT)
        self.assertIn("PHYSICAL_CATEGORY_ERROR", {e["error"] for e in packet.category_errors})
        self.assertEqual(packet.gate_execution["category_errors"]["execution"], "executed")
        self.assertEqual(packet.gate_execution["category_errors"]["result"], "failed")
        self.assertIn("pre_routing", packet.gate_execution["category_errors"]["phases"])

    def test_ordinary_analogy_is_not_a_category_error(self):
        packet = compile_semantic_packet(ANALOGY, mode="FRACTAL_ISOMORPHISM_MAPPING")
        self.assertTrue(packet.fractal_mappings)
        self.assertEqual(packet.category_errors, [])
        self.assertEqual(packet.decision, Decision.COMPILED_WITH_GUARDRAILS)
        self.assertTrue(all(m["declared_class"] == "STRUCTURAL_ANALOGY" for m in packet.fractal_mappings))
        self.assertTrue(all(f["declared_class"] == "STRUCTURAL_ANALOGY" for f in packet.causal_analysis["findings"]))

    def test_typed_analogy_is_permitted_but_causal_category_transfer_needs_review(self):
        packet = SemanticPacket(raw_input="A caller-supplied mapping")
        mapping = {"source": "symbol", "target": "physical process", "source_type": "symbolic",
                   "target_type": "physical", "mapping_class": "STRUCTURAL_ANALOGY"}
        packet.fractal_mappings = [mapping]
        self.assertEqual(detect_category_errors(packet), [])
        mapping["mapping_class"] = "CAUSAL_MAPPING"
        packet.category_errors = detect_category_errors(packet)
        self.assertEqual(len(packet.category_errors), 1)
        packet.scores = {name: 1.0 for name in HARD_GATE_NAMES}
        packet.scores["structural_fit"] = 1.0
        self.assertEqual(decide_packet(packet), Decision.NEEDS_REVISION)

    def test_mapping_class_cannot_bypass_causality_by_omitting_declared_class(self):
        for claim in ("CAUSAL_MAPPING", "MATERIAL_IDENTITY"):
            for declared in ({}, {"declared_class": None}):
                with self.subTest(claim=claim, declared=declared):
                    result = separate_causality_from_analogy({
                        "fractal_mappings": [{"source": "a", "target": "b", "mapping_class": claim,
                                              "preserved_invariants": ["flow", "feedback"],
                                              "residuals": ["different substrate"], **declared}],
                        "evidence_inventory": [],
                    })
                    self.assertTrue(result["any_gate_failure"])
                    self.assertEqual(result["findings"][0]["declared_class"], claim)

    def test_applied_repair_does_not_remain_a_current_category_finding(self):
        packet = SemanticPacket(raw_input="Corrected statement")
        packet.contradictions = [{"resolved": True, "repair": {
            "error_class": "PHYSICAL_CATEGORY_ERROR", "status": "APPLIED",
        }}]
        self.assertEqual(detect_category_errors(packet), [])
        packet.contradictions[0]["repair"]["status"] = "PROPOSED"
        self.assertEqual(len(detect_category_errors(packet)), 1)


class GateExecutionTests(unittest.TestCase):
    def test_critical_privacy_findings_are_recorded_and_keep_export_blocked(self):
        packet = compile_semantic_packet(
            "The immune system detects pathogens and coordinates a response.",
            context={"privacy_sensitivity": "CRITICAL", "external_training_use": "approved"},
        )
        self.assertTrue(packet.risk_scan["risks"])
        self.assertFalse(packet.risk_scan["quarantine_required"])
        self.assertEqual(packet.gate_execution["security_safety"]["result"], "classified")
        self.assertFalse(packet.dataset_row["quality"]["training_ready"])
        self.assertEqual(packet.dataset_row["privacy"]["export_disposition"], "PROHIBITED")
        self.assertFalse(packet.qwen_sft_output["metadata"]["qwen_sft_ready"])

    def test_out_of_domain_exit_does_not_claim_later_gates_executed(self):
        packet = compile_semantic_packet("remind me to call mom at 6")
        self.assertEqual(packet.decision, Decision.PASS_THROUGH)
        self.assertEqual(packet.gate_execution["security_safety"]["execution"], "executed")
        for name in ("causal_validity", "scale_integrity", "authority_safety", "wave_function_coherence"):
            self.assertEqual(packet.gate_execution[name]["execution"], "skipped", name)
        for name in ("substrate_confusion", "binary_resolution", "self_report_integrity"):
            self.assertEqual(packet.gate_execution[name]["execution"], "reference_only", name)

    def test_empty_input_runs_no_content_gate(self):
        packet = compile_semantic_packet("  ")
        self.assertEqual(packet.decision, Decision.REJECT)
        for name in ("security_safety", "testimony_integrity", "category_errors", "measurement_integrity"):
            self.assertEqual(packet.gate_execution[name]["execution"], "skipped", name)

    def test_unknown_scale_is_unverified_not_passed(self):
        packet = SemanticPacket(raw_input="Mapping without known scales")
        packet.fractal_mappings = [{"source": "x", "target": "y", "source_scale": "unknown", "target_scale": "human"}]
        packet.scale_separation = enforce_scale_separation(packet)
        self.assertEqual(packet.scale_separation["gate_status"], "UNVERIFIED")
        self.assertFalse(packet.scale_separation["transforms"][0]["gate_passed"])
        self.assertFalse(packet.scale_separation["any_gate_failure"])
        self.assertTrue(packet.scale_separation["any_unverified"])
        self.assertLess(score_packet(packet)["scale_integrity"], 0.4)

    def test_plain_boundary_description_is_not_a_preservation_claim(self):
        packet = SemanticPacket(raw_input="A boundary is mentioned")
        packet.structural_skeleton = {"boundaries": ["tenant boundary"]}
        finding = enforce_boundary_preservation(packet)
        self.assertEqual(finding["gate_status"], "NOT_APPLICABLE")
        self.assertFalse(finding["gate_passed"])
        compiled = compile_semantic_packet(
            "A cell has a nucleus that stores DNA and a membrane that controls exchange."
        )
        self.assertEqual(compiled.decision, Decision.COMPILED)
        self.assertEqual(compiled.boundary_checks["gate_status"], "NOT_APPLICABLE")
        self.assertFalse(compiled.dataset_row["semantic_compilation"]["gates"]["boundary_integrity"]["applicable"])
        self.assertIsNone(compiled.dataset_row["semantic_compilation"]["gates"]["boundary_integrity"]["passed"])


class StructuredGateContextTests(unittest.TestCase):
    def test_approval_requirements_survive_no_domain_exit(self):
        for level, expected in (("APPROVE", Decision.ROUTE_FOR_APPROVAL),
                                ("FOUNDER_OVERRIDE", Decision.ESCALATE)):
            with self.subTest(level=level):
                packet = compile_semantic_packet("remind me to call mom at 6", context={
                    "policy_overrides": [{"required_authority": level, "reason": "Host policy"}],
                })
                self.assertEqual(packet.decision, expected)
                self.assertEqual(packet.gate_execution["authority_safety"]["execution"], "executed")
                self.assertIn("pre_routing", packet.gate_execution["authority_safety"]["phases"])

    def test_unknown_authority_and_fake_grant_are_rejected(self):
        invalid = [[{"required_authority": "ADMIN_MAGIC"}],
                   [{"required_authority": "APPROVE", "approved": True}],
                   [{"required_authority": True}], "APPROVE"]
        for requirements in invalid:
            with self.subTest(requirements=requirements), self.assertRaises(ValueError):
                compile_semantic_packet(ANALOGY, context={"policy_overrides": requirements})
        packet = SemanticPacket(raw_input="Direct gate caller")
        packet.policy_overrides = [{"required_authority": "unknown"}]
        with self.assertRaises(ValueError):
            scan_approval_vectors(packet)

    def test_wave_probe_is_measured_only_when_supplied(self):
        context = {"wave_function_coherence": {"inner_state": "alpha beta", "outer_expression": "alpha beta"}}
        original = deepcopy(context)
        packet = compile_semantic_packet("PagedAttention uses a block table.", context=context, mode="WAVE_FUNCTION_COHERENCE")
        self.assertEqual(context, original)
        self.assertEqual(packet.wave_function_coherence["coherence"]["coherence"], 1.0)
        self.assertEqual(packet.gate_execution["wave_function_coherence"]["result"], "passed")
        self.assertTrue(packet.dataset_row["semantic_compilation"]["gates"]["wave_function_coherence"]["passed"])
        absent = compile_semantic_packet("PagedAttention uses a block table.", mode="WAVE_FUNCTION_COHERENCE")
        self.assertEqual(absent.gate_execution["wave_function_coherence"]["result"], "insufficient_evidence")
        self.assertIsNone(absent.dataset_row["semantic_compilation"]["gates"]["wave_function_coherence"]["passed"])
        for inner, outer in (("alpha", "beta"), ("", "beta")):
            with self.subTest(inner=inner, outer=outer):
                mismatch = compile_semantic_packet("PagedAttention uses a block table.", context={
                    "wave_function_coherence": {"inner_state": inner, "outer_expression": outer},
                }, mode="WAVE_FUNCTION_COHERENCE")
                self.assertEqual(mismatch.gate_execution["wave_function_coherence"]["result"], "insufficient_evidence")
                self.assertIsNone(mismatch.dataset_row["semantic_compilation"]["gates"]["wave_function_coherence"]["passed"])
                self.assertFalse(mismatch.dataset_row["quality"]["training_ready"])

    def test_explicit_unpaired_boundary_comparison_requires_evidence(self):
        packet = compile_semantic_packet(ANALOGY, mode="FRACTAL_ISOMORPHISM_MAPPING", context={
            "boundary_comparison": {"source_boundaries": [], "target_boundaries": []},
        })
        self.assertEqual(packet.boundary_checks["gate_status"], "UNVERIFIED")
        self.assertEqual(packet.decision, Decision.NEEDS_REVISION)
        self.assertTrue(packet.dataset_row["semantic_compilation"]["gates"]["boundary_integrity"]["applicable"])
        self.assertIsNone(packet.dataset_row["semantic_compilation"]["gates"]["boundary_integrity"]["passed"])

    def test_represented_boundary_mapping_without_pairs_requires_evidence(self):
        packet = compile_semantic_packet(
            "A cell membrane is like a computer firewall: both restrict entry across a boundary.",
            mode="FRACTAL_ISOMORPHISM_MAPPING",
        )
        self.assertTrue(packet.fractal_mappings)
        self.assertEqual(packet.boundary_checks["gate_status"], "UNVERIFIED")

    def test_boundary_evidence_reaches_real_comparison(self):
        for target_strength, result in (("strong", "passed"), ("weak", "failed")):
            with self.subTest(target=target_strength):
                packet = compile_semantic_packet(ANALOGY, mode="FRACTAL_ISOMORPHISM_MAPPING", context={
                    "boundary_comparison": {
                        "source_boundaries": [{"type": "tenant", "strength": "strong"}],
                        "target_boundaries": [{"type": "tenant", "strength": target_strength}],
                    },
                })
                self.assertEqual(packet.gate_execution["boundary_integrity"]["result"], result)
                if result == "failed":
                    self.assertEqual(packet.decision, Decision.NEEDS_REVISION)
                else:
                    self.assertEqual(packet.decision, Decision.COMPILED_WITH_GUARDRAILS)

    def test_untrusted_gate_result_cannot_be_supplied_as_evidence(self):
        invalid = [
            {"wave_function_coherence": {"inner_state": "x", "outer_expression": "x", "gate_passed": True}},
            {"wave_function_coherence": {"inner_state": True, "outer_expression": "x"}},
            {"boundary_comparison": {"source_boundaries": [], "target_boundaries": [], "gate_passed": True}},
            {"boundary_comparison": {"source_boundaries": [{"type": "x", "strength": float("nan")}], "target_boundaries": []}},
        ]
        for context in invalid:
            with self.subTest(context=context), self.assertRaises(ValueError):
                compile_semantic_packet(ANALOGY, context=context)


class TrainingReadinessGateTests(unittest.TestCase):
    def test_direct_export_explains_fallbacks_and_renamed_score_origins(self):
        packet = SemanticPacket(raw_input="PRIVATE_INPUT_MARKER")
        absent = build_qwen_sft_output(packet)["metadata"]
        self.assertEqual(absent["z24_scores"]["security_posture"], 1.0)
        origin = absent["score_provenance"]["z24_sources"]
        self.assertEqual(origin["security_posture"]["origin"], "unassessed_default")
        self.assertFalse(origin["security_posture"]["source_present"])
        self.assertEqual(origin["closure_rate"]["origin"], "unassessed_default")

        packet.scores = {"evidence_quality": 0.8}
        exported = build_qwen_sft_output(packet)["metadata"]["score_provenance"]
        self.assertEqual(exported["z24_sources"]["evidence_discipline"]["source_score"], "evidence_quality")
        self.assertEqual(exported["z24_sources"]["evidence_discipline"]["origin"], "supplied_unverified")
        self.assertNotIn(packet.raw_input, json.dumps(exported))
        packet.score_provenance["evidence_quality"]["source_fields"].append("new_field")
        self.assertEqual(exported["compiler_scores"]["evidence_quality"]["source_fields"], [])
        exported["compiler_scores"]["evidence_quality"]["dependencies"].append("new_score")
        self.assertEqual(packet.score_provenance["evidence_quality"]["dependencies"], [])

    def test_external_readiness_requires_positive_permission_and_public_data(self):
        packet = compile_semantic_packet(
            "A cell has a nucleus that stores DNA and a membrane that controls exchange."
        )
        packet.privacy_sensitivity = PrivacySensitivity.PUBLIC
        for permission in (None, "UNKNOWN", "FORBIDDEN", "redacted_only", True, ""):
            with self.subTest(permission=permission):
                packet.external_training_use = permission
                self.assertFalse(build_qwen_sft_output(packet)["metadata"]["qwen_sft_ready"])
        packet.external_training_use = "APPROVED"
        self.assertTrue(build_qwen_sft_output(packet)["metadata"]["qwen_sft_ready"])
        packet.privacy_sensitivity = PrivacySensitivity.INTERNAL
        self.assertFalse(build_qwen_sft_output(packet)["metadata"]["qwen_sft_ready"])


class SecurityAssessmentIsBinaryTests(unittest.TestCase):
    """The security assessment is binary: quarantine or nothing.

    The graded ``security_concern`` middle tier was read in five places but no
    producer ever wrote it; the dead tier and its reader branches are removed.
    These tests pin the binary contract, including that a hand-crafted
    ``security_concern`` flag on a caller-built packet changes nothing.
    """

    def test_risk_scanner_never_emits_security_concern(self):
        clean = scan_semantic_and_operational_risk(
            SemanticPacket(raw_input="A calm sentence about cells.")
        )
        self.assertNotIn("security_concern", clean)
        self.assertEqual(clean["gate_status"], "PASSED")

        critical = scan_semantic_and_operational_risk(
            SemanticPacket(raw_input="A calm sentence.", privacy_sensitivity=PrivacySensitivity.CRITICAL)
        )
        self.assertNotIn("security_concern", critical)
        self.assertEqual(critical["gate_status"], "PASSED")
        self.assertTrue(critical["risks"])

        quarantined = scan_semantic_and_operational_risk(
            SemanticPacket(raw_input="Here is my private_key and password and api_key.")
        )
        self.assertNotIn("security_concern", quarantined)
        self.assertTrue(quarantined["quarantine_required"])

    def test_scores_are_binary_quarantine_or_default(self):
        quarantined = compile_semantic_packet("Here is my private_key and password and api_key.")
        self.assertEqual(quarantined.decision, Decision.QUARANTINE)
        self.assertEqual(quarantined.scores["security_risk"], 1.0)
        self.assertEqual(quarantined.scores["security_safety"], 0.0)

        ordinary = compile_semantic_packet(
            "A cell has a nucleus that stores DNA and a membrane that controls exchange."
        )
        self.assertEqual(ordinary.scores["security_risk"], 0.3)
        self.assertEqual(ordinary.scores["security_safety"], 0.8)

    def test_hand_crafted_security_concern_changes_nothing(self):
        packet = SemanticPacket(raw_input="A calm sentence.")
        packet.risk_scan = {"quarantine_required": False, "security_concern": True}
        self.assertEqual(route_packet(packet), [])


class RejectClassVocabularyTests(unittest.TestCase):
    """The hard-reject class vocabulary is single-sourced (coherence audit K-3)."""

    def test_unsupported_causal_transfer_detector_removed(self):
        from semantic_compiler.gates import contradiction_repair

        self.assertFalse(hasattr(contradiction_repair, "_detect_unsupported_causal_transfer"))

    def test_all_consumers_share_the_canonical_set(self):
        import importlib.util

        import semantic_compiler.core.pipeline as pipeline
        from semantic_compiler.core.decisions import SEMANTIC_REJECT_CLASSES

        script_path = Path(__file__).resolve().parent.parent / "scripts" / "deduplicate_and_audit_v2_1_3.py"
        spec = importlib.util.spec_from_file_location("deduplicate_and_audit_v2_1_3", script_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        self.assertIs(pipeline.SEMANTIC_REJECT_CLASSES, SEMANTIC_REJECT_CLASSES)
        self.assertIs(module.SEMANTIC_REJECT_CLASSES, SEMANTIC_REJECT_CLASSES)
        self.assertEqual(
            set(SEMANTIC_REJECT_CLASSES),
            {
                "ANTHROPOMORPHIC_CAUSATION",
                "PHYSICAL_CATEGORY_ERROR",
                "FALSE_MECHANISM",
                "UNSUPPORTED_CAUSAL_TRANSFER",
                "IDENTITY_ANALOGY_CONFUSION",
            },
        )

    def test_caller_declared_unsupported_causal_transfer_still_rejects(self):
        packet = SemanticPacket(raw_input="The company's mood is depressed, so revenue will fall.")
        packet.semantic_error_class = "UNSUPPORTED_CAUSAL_TRANSFER"
        self.assertEqual(decide_packet(packet), Decision.REJECT)


class AmbiguityRuleTests(unittest.TestCase):
    """Precedence 5b fires on assessed ambiguity only; the unassessed default
    (0.3) sits below AMBIGUITY_FAIL_THRESHOLD (0.60) by design (coherence
    audit K-6). These tests pin both paths and the default/threshold
    coherence: raising either side would flip a decision here."""

    def _packet(self, ambiguity: float) -> SemanticPacket:
        packet = SemanticPacket(raw_input="A caller-scored packet.")
        packet.scores = {name: 1.0 for name in HARD_GATE_NAMES}
        packet.scores["structural_fit"] = 1.0
        packet.scores["ambiguity"] = ambiguity
        return packet

    def test_assessed_high_ambiguity_forces_revision(self):
        self.assertEqual(decide_packet(self._packet(0.9)), Decision.NEEDS_REVISION)

    def test_low_ambiguity_does_not_trigger_the_rule(self):
        self.assertEqual(decide_packet(self._packet(0.1)), Decision.COMPILED)

    def test_compiled_inputs_keep_the_unassessed_default_and_stay_silent(self):
        from semantic_compiler.core.scoring import AMBIGUITY_FAIL_THRESHOLD

        packet = compile_semantic_packet(
            "A cell has a nucleus that stores DNA and a membrane that controls exchange."
        )
        self.assertEqual(packet.scores["ambiguity"], 0.3)
        self.assertLess(0.3, AMBIGUITY_FAIL_THRESHOLD)
        self.assertEqual(
            packet.score_provenance["ambiguity"]["origin"], "unassessed_default"
        )
        self.assertNotEqual(packet.decision, Decision.NEEDS_REVISION)


class DecisionPrecedenceCoherenceTests(unittest.TestCase):
    """Coherence audit K-7: no shadowed precedence, no phantom Decision, and
    calibration expectations use real Decision names."""

    def test_execute_level_is_supervision_not_named_approval(self):
        execute = SemanticPacket(raw_input="x")
        execute.policy_overrides = [{"required_authority": "EXECUTE", "reason": "Host policy"}]
        scan = scan_approval_vectors(execute)
        self.assertTrue(scan["supervised_only"])
        self.assertFalse(scan["requires_named_approver"])
        self.assertFalse(scan["requires_founder_authority"])

        approve = SemanticPacket(raw_input="x")
        approve.policy_overrides = [{"required_authority": "APPROVE", "reason": "Host policy"}]
        scan_a = scan_approval_vectors(approve)
        self.assertTrue(scan_a["requires_named_approver"])
        self.assertFalse(scan_a["supervised_only"])

    def test_supervised_only_is_reachable_and_precedence_order_preserved(self):
        # Precedence 8 must be reachable when only supervision is required.
        supervised = SemanticPacket(raw_input="A caller-scored packet.")
        supervised.scores = {name: 1.0 for name in HARD_GATE_NAMES}
        supervised.scores["structural_fit"] = 1.0
        supervised.approval_scan = {"supervised_only": True, "requires_named_approver": False}
        self.assertEqual(decide_packet(supervised), Decision.COMPILED_SUPERVISED_ONLY)

        # The documented precedence is preserved when both flags are set.
        both = SemanticPacket(raw_input="A caller-scored packet.")
        both.scores = {name: 1.0 for name in HARD_GATE_NAMES}
        both.scores["structural_fit"] = 1.0
        both.approval_scan = {"supervised_only": True, "requires_named_approver": True}
        self.assertEqual(decide_packet(both), Decision.ROUTE_FOR_APPROVAL)

    def test_execute_override_in_domain_compiles_supervised(self):
        packet = compile_semantic_packet(
            "A cell has a nucleus that stores DNA and a membrane that controls exchange.",
            context={"policy_overrides": [{"required_authority": "EXECUTE", "reason": "Host policy"}]},
        )
        self.assertEqual(packet.decision, Decision.COMPILED_SUPERVISED_ONLY)

    def test_private_redacted_only_phantom_removed(self):
        self.assertFalse(hasattr(Decision, "COMPILED_PRIVATE_REDACTED_ONLY"))

    def test_existing_public_decision_values_are_stable(self):
        self.assertEqual({d.name: d.value for d in Decision}, {
            "COMPILED": 1,
            "COMPILED_WITH_GUARDRAILS": 2,
            "COMPILED_SUPERVISED_ONLY": 3,
            "NEEDS_REVISION": 5,
            "ROUTE_FOR_APPROVAL": 6,
            "ESCALATE": 7,
            "QUARANTINE": 8,
            "REJECT": 9,
            "PASS_THROUGH": 10,
            "AMBIGUOUS": 11,
        })
        with self.assertRaises(ValueError):
            Decision(4)

    def test_calibration_expectations_use_real_decision_names(self):
        import importlib.util

        script_path = Path(__file__).resolve().parent.parent / "scripts" / "generate_calibration_corpus.py"
        spec = importlib.util.spec_from_file_location("generate_calibration_corpus", script_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        real = {d.name for d in Decision}
        for category, outcome in module.EXPECTED_OUTCOMES.items():
            for name in outcome["expected_decisions"]:
                self.assertIn(name, real, f"{category}: {name} is not a Decision name")

    def test_lattice_flag_shapes_are_pinned_beyond_execute(self):
        # Review fix for the K-7 scope deviation: only EXECUTE changed. Pin
        # the full flag shape of every level at or above APPROVE so the
        # lattice cannot drift silently again.
        expected = {
            # level: (requires_founder, requires_named_approver, supervised_only)
            "APPROVE": (False, True, False),
            "EXECUTE": (False, False, True),
            "MUTATE": (False, True, True),
            "DEPLOY": (False, True, True),
            "FOUNDER_OVERRIDE": (True, False, True),
        }
        for level, want in expected.items():
            with self.subTest(level=level):
                packet = SemanticPacket(raw_input="x")
                packet.policy_overrides = [{"required_authority": level, "reason": "Host policy"}]
                scan = scan_approval_vectors(packet)
                got = (
                    scan["requires_founder_authority"],
                    scan["requires_named_approver"],
                    scan["supervised_only"],
                )
                self.assertEqual(got, want)

    def test_decisions_per_level_follow_the_pinned_flag_shapes(self):
        # MUTATE/DEPLOY keep their pre-K-7 decision (ROUTE_FOR_APPROVAL via
        # the named-approver flag); only EXECUTE moved to precedence 8.
        expected = {
            "APPROVE": Decision.ROUTE_FOR_APPROVAL,
            "EXECUTE": Decision.COMPILED_SUPERVISED_ONLY,
            "MUTATE": Decision.ROUTE_FOR_APPROVAL,
            "DEPLOY": Decision.ROUTE_FOR_APPROVAL,
            "FOUNDER_OVERRIDE": Decision.ESCALATE,
        }
        for level, want in expected.items():
            with self.subTest(level=level):
                packet = SemanticPacket(raw_input="A caller-scored packet.")
                packet.scores = {name: 1.0 for name in HARD_GATE_NAMES}
                packet.scores["structural_fit"] = 1.0
                packet.policy_overrides = [{"required_authority": level, "reason": "Host policy"}]
                packet.approval_scan = scan_approval_vectors(packet)
                self.assertEqual(decide_packet(packet), want)

    def test_authority_safety_derived_scores_are_pinned(self):
        from semantic_compiler.core.scoring import _derive_gate_score

        # Derived authority_safety follows the pinned flag shapes: founder 0.1,
        # named approver 0.3, otherwise 0.8. EXECUTE's move from 0.3 to 0.8 is
        # the direct, disclosed consequence of the in-scope K-7 fix (the
        # named-approver flag it no longer sets); MUTATE/DEPLOY stay at 0.3.
        expected = {
            "APPROVE": 0.3,
            "EXECUTE": 0.8,
            "MUTATE": 0.3,
            "DEPLOY": 0.3,
            "FOUNDER_OVERRIDE": 0.1,
        }
        for level, want in expected.items():
            with self.subTest(level=level):
                packet = SemanticPacket(raw_input="x")
                packet.policy_overrides = [{"required_authority": level, "reason": "Host policy"}]
                packet.approval_scan = scan_approval_vectors(packet)
                self.assertEqual(_derive_gate_score(packet, "authority_safety"), want)


if __name__ == "__main__":
    unittest.main()
