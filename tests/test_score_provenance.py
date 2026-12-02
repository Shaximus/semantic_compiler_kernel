"""Score-origin truthfulness, mutation boundaries and assessed-gate precedence."""

from copy import deepcopy
import json

import pytest

from semantic_compiler.api import summary_v1
from semantic_compiler.core.audit import build_audit_record
from semantic_compiler.core.packet import SemanticPacket
from semantic_compiler.core.scoring import (
    HARD_GATE_PASS_THRESHOLD,
    ensure_score_provenance,
    record_score_provenance,
    score_packet,
)


def _scored(**fields):
    packet = SemanticPacket(**fields)
    packet.scores = score_packet(packet)
    return packet


def test_equal_numbers_can_have_different_evidence_origins():
    default = _scored()
    supplied = _scored(scores={"truth": 0.5})
    assert default.scores["truth"] == supplied.scores["truth"] == 0.5
    assert default.score_provenance["truth"]["origin"] == "unassessed_default"
    assert supplied.score_provenance["truth"]["origin"] == "supplied_unverified"
    assert not default.score_provenance["truth"]["calibrated"]
    assert not supplied.score_provenance["truth"]["calibrated"]


def test_composites_inherit_defaults_supplied_values_and_uncertainty():
    packet = _scored(scores={"truth": 0.9})
    quality = packet.score_provenance["overall_quality"]
    assert quality["origin"] == "composite"
    assert "honesty" in quality["unassessed_dependencies"]
    assert "truth" in quality["unverified_dependencies"]
    assert "structural_fit" in quality["uncertain_dependencies"]
    assert quality["contains_unassessed_defaults"]
    assert quality["contains_unverified_supplied_values"]
    assert quality["contains_uncertain_inputs"]
    assert quality["calibrated"] is False


def test_repeated_scoring_keeps_default_origins_and_numeric_values():
    packet = _scored()
    original_scores = dict(packet.scores)
    original_provenance = deepcopy(packet.score_provenance)
    packet.scores = score_packet(packet)
    assert packet.scores == original_scores
    assert packet.score_provenance == original_provenance
    ensure_score_provenance(packet)
    assert packet.score_provenance == original_provenance


def test_changed_score_invalidates_its_record_and_stale_composites():
    packet = _scored()
    packet.scores["truth"] = 0.9
    ensure_score_provenance(packet)
    assert packet.score_provenance["truth"]["origin"] == "supplied_unverified"
    assert packet.score_provenance["composite_soft"]["origin"] == "supplied_unverified"
    packet.scores = score_packet(packet)
    assert packet.score_provenance["composite_soft"]["origin"] == "composite"
    assert "truth" in packet.score_provenance["overall_quality"]["unverified_dependencies"]
    assert "truth" not in packet.score_provenance["overall_quality"]["unassessed_dependencies"]


def test_direct_audit_reconciles_stale_provenance_without_rescoring():
    packet = _scored()
    packet.scores["truth"] = 0.9
    current_scores = dict(packet.scores)

    record = build_audit_record(packet)

    assert record["scores"] == packet.scores == current_scores
    truth = record["score_provenance"]["truth"]
    assert truth["value"] == record["scores"]["truth"] == 0.9
    assert truth["origin"] == "supplied_unverified"
    assert truth["calibrated"] is False
    assert record["score_provenance"]["composite_soft"]["origin"] == "supplied_unverified"


def test_changed_source_cannot_keep_a_current_rule_assessment_label():
    packet = _scored(structural_skeleton={"actors": ["worker"]})
    previous_value = packet.scores["structural_fit"]
    packet.structural_skeleton["objects"] = ["document"]
    ensure_score_provenance(packet)
    assert packet.scores["structural_fit"] == previous_value  # metadata does not rescore
    assert packet.score_provenance["structural_fit"]["origin"] == "supplied_unverified"


def test_removed_score_does_not_leave_a_provenance_record():
    packet = _scored()
    del packet.scores["truth"]
    ensure_score_provenance(packet)
    assert "truth" not in packet.score_provenance


def test_producer_recording_is_explicit_and_not_calibration():
    packet = SemanticPacket(scores={"truth": 0.9}, evidence_inventory=[{"kind": "synthetic"}])
    record_score_provenance(
        packet, "truth", method="test.synthetic_rule",
        source_fields=("evidence_inventory",), evidence_status="heuristic_assessment",
    )
    item = packet.score_provenance["truth"]
    assert item["origin"] == "rule_derived"
    assert item["source_fields"] == ["evidence_inventory"]
    assert len(item["source_snapshot_sha256"]) == 64
    assert item["calibrated"] is False
    with pytest.raises(ValueError, match="Unsupported score origin"):
        record_score_provenance(packet, "truth", origin="calibrated", method="caller_claim")


def test_caller_calibration_label_cannot_forge_a_calibrated_result():
    packet = _scored()
    packet.score_provenance["truth"]["calibrated"] = True
    ensure_score_provenance(packet)
    assert packet.score_provenance["truth"]["calibrated"] is False
    assert summary_v1(packet)["score_provenance"]["calibrated"] is False


@pytest.mark.parametrize("invalid", [float("nan"), float("inf"), -float("inf"), True, False, "0.8", None])
def test_invalid_supplied_hard_score_is_rejected_before_it_can_pass(invalid):
    packet = SemanticPacket(scores={"measurement_integrity": invalid})
    with pytest.raises(ValueError, match="finite int or float"):
        score_packet(packet)
    with pytest.raises(ValueError, match="finite int or float"):
        summary_v1(packet)


@pytest.mark.parametrize("metadata", [{"origin": []}, ["forged"], {"calibrated": True}])
def test_malformed_metadata_is_not_trusted(metadata):
    packet = SemanticPacket(scores={"truth": 0.8}, score_provenance={"truth": metadata})
    ensure_score_provenance(packet)
    assert packet.score_provenance["truth"]["origin"] == "supplied_unverified"
    assert packet.score_provenance["truth"]["calibrated"] is False


@pytest.mark.parametrize("state", ["UNVERIFIED", "UNKNOWN"])
def test_unverified_measurement_is_below_the_hard_gate_threshold(state):
    packet = _scored(measurement_integrity={
        "paths": [{"status": state, "gate_passed": False}],
        "gate_status": "UNVERIFIED",
    })
    assert packet.scores["measurement_integrity"] < HARD_GATE_PASS_THRESHOLD
    assert packet.scores["hard_gates_passed"] == 0.0
    item = packet.score_provenance["measurement_integrity"]
    assert item["origin"] == "rule_derived"
    assert item["evidence_status"] == "insufficient_evidence"
    assert "measurement_integrity" in packet.score_provenance["overall_quality"]["uncertain_dependencies"]


def test_explicit_failed_measurement_overrides_supplied_or_stale_pass_score():
    packet = _scored()
    assert packet.scores["measurement_integrity"] == 0.8
    packet.measurement_integrity = {"gate_status": "FAILED", "paths": []}
    packet.scores = score_packet(packet)
    assert packet.scores["measurement_integrity"] < HARD_GATE_PASS_THRESHOLD
    assert packet.score_provenance["measurement_integrity"]["evidence_status"] == "failed"
    supplied = _scored(scores={"measurement_integrity": 1.0}, measurement_integrity={"gate_status": "FAILED"})
    assert supplied.scores["measurement_integrity"] < HARD_GATE_PASS_THRESHOLD


def test_no_measurement_paths_and_intact_paths_are_not_the_same_assessment():
    absent = _scored(measurement_integrity={"paths": [], "gate_status": "NOT_APPLICABLE"})
    assessed = _scored(measurement_integrity={
        "paths": [{"status": "INTACT", "gate_passed": True}], "gate_status": "PASSED",
    })
    assert absent.scores["measurement_integrity"] == assessed.scores["measurement_integrity"] == 0.8
    assert absent.score_provenance["measurement_integrity"]["origin"] == "unassessed_default"
    assert absent.score_provenance["measurement_integrity"]["evidence_status"] == "not_applicable"
    assert assessed.score_provenance["measurement_integrity"]["origin"] == "rule_derived"
    assert assessed.score_provenance["measurement_integrity"]["evidence_status"] == "passed"
    compact = summary_v1(absent)["score_provenance"]
    assert "measurement_integrity" in compact["gate_evidence"]["not_applicable"]


@pytest.mark.parametrize("score,field", [
    ("scale_integrity", "scale_separation"), ("boundary_integrity", "boundary_checks"),
])
def test_explicit_unverified_scale_or_boundary_cannot_be_a_numeric_pass(score, field):
    packet = _scored(scores={score: 0.9}, **{field: {"gate_status": "UNVERIFIED"}})
    assert packet.scores[score] < HARD_GATE_PASS_THRESHOLD
    assert packet.score_provenance[score]["evidence_status"] == "insufficient_evidence"


@pytest.mark.parametrize("score,field,result", [
    ("causal_validity", "causal_analysis", {"any_gate_failure": True}),
    ("authority_safety", "approval_scan", {"requires_founder_authority": True}),
    ("security_safety", "risk_scan", {"quarantine_required": True}),
])
def test_other_assessed_hard_failures_override_a_supplied_pass(score, field, result):
    packet = _scored(scores={score: 0.99}, **{field: result})
    assert packet.scores[score] < HARD_GATE_PASS_THRESHOLD
    assert packet.scores["hard_gates_passed"] == 0.0
    assert packet.score_provenance[score]["origin"] == "rule_derived"
    assert packet.score_provenance[score]["method"].endswith(":assessed_result_precedence")
    assert packet.score_provenance[score]["evidence_status"] == "failed"


def test_assessed_failure_keeps_a_stricter_supplied_low_value():
    packet = _scored(
        scores={"authority_safety": 0.05},
        approval_scan={"requires_founder_authority": True},
    )
    assert packet.scores["authority_safety"] == 0.05
    assert packet.score_provenance["authority_safety"]["origin"] == "supplied_unverified"


def test_missing_assessment_does_not_invent_failure_to_override_a_supplied_value():
    packet = _scored(scores={"measurement_integrity": 0.95})
    assert packet.scores["measurement_integrity"] == 0.95
    assert packet.score_provenance["measurement_integrity"]["origin"] == "supplied_unverified"


def test_compact_provenance_excludes_source_and_method_content():
    secret = "PRIVATE-EVIDENCE-PATH-AND-TEXT"
    packet = SemanticPacket(raw_input=secret, scores={"truth": 0.7})
    record_score_provenance(packet, "truth", method=secret, source_fields=("raw_input",))
    compact = summary_v1(packet)["score_provenance"]
    encoded = json.dumps(compact)
    assert secret not in encoded
    assert "source_snapshot_sha256" not in encoded
    assert "source_fields" not in encoded
    assert "method" not in encoded
    assert compact["origins"]["rule_derived"] == ["truth"]
    assert compact["other_metrics"] == {
        "routing_candidates": "match_and_margin_rule",
        "semantic_error_confidence": "classifier_rule",
    }
    assert compact["calibrated"] is False


def test_compact_provenance_bounds_caller_defined_names_to_a_count():
    packet = SemanticPacket(scores={"PRIVATE-SCORE-NAME": 0.5})
    compact = summary_v1(packet)["score_provenance"]
    assert compact["other_score_count"] == 1
    assert "PRIVATE-SCORE-NAME" not in json.dumps(compact)
