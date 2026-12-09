"""Textual measurement applicability must not turn terminology into an event."""

import pytest

from semantic_compiler import compile_semantic_packet
from semantic_compiler.extraction.evidence import extract_evidence_inventory
from semantic_compiler.gates.measurement import evaluate_measurement_paths


def _measurement_items(text, context=None):
    return [item for item in extract_evidence_inventory(text, context) if item["source_type"] == "measurement"]


@pytest.mark.parametrize("text", [
    "The computer CPU processes instructions and memory stores data.",
    "Telemetry is data about a system's behavior.",
    "A sensor measures temperature.",
    "A monitor shows the dashboard and a sensor measures pressure.",
    "The CPU reads 64 bytes from memory.",
    "A sensor can measure pressure up to 10 bar.",
    "If the monitor reports 5 percent utilization, run another test.",
    "The sensor did not report 5 volts.",
    "The meter never reads 5 volts.",
    "Mathematics shows that 2 plus 2 equals 4.",
    "The sensor measures temperature. There are 3 CPUs in the model.",
    "I recorded a song.",
    "We observed a fictional scene.",
])
def test_general_descriptions_do_not_invent_measurement_paths(text):
    assert _measurement_items(text) == []


@pytest.mark.parametrize("text", [
    "The GPU reports 5 percent utilization.",
    "The telemetry showed CPU utilization at 12.5 percent.",
    "The benchmark reported latency of 17 milliseconds.",
    "The log shows 120 requests per second.",
    "The sensor reads 5 volts.",
    "The thermometer reads -3.5 degrees Celsius.",
    "The sensor reads .5 volts.",
    "The test measured 5 volts.",
    "We measured latency during the test.",
    "We measured its length.",
    "I observed an unexpected increase in temperature.",
])
def test_actual_report_cues_require_verification_without_inventing_integrity(text):
    evidence = _measurement_items(text)
    assert len(evidence) == 1
    assert evidence[0]["directness"] == "reported"
    assert evidence[0]["measurement_path_integrity"] == "unknown"
    assert evidence[0]["confidence_provenance"]["calibrated"] is False
    assert evidence[0]["confidence_provenance"]["independently_verified"] is False
    assert evidence[0]["source_hash_scope"] == "evidence_record_content_sha256_prefix_16"
    result = evaluate_measurement_paths({"evidence_inventory": evidence})
    assert result["gate_status"] == "UNVERIFIED"
    assert result["paths"][0]["gate_passed"] is False


def test_explicit_modified_path_context_does_not_need_a_textual_measurement():
    text = "The computer CPU processes instructions and memory stores data."
    evidence = _measurement_items(text, {"measurement_path_modified": True})
    assert len(evidence) == 1
    assert evidence[0]["measurement_path_integrity"] == "modified"
    assert _measurement_items(text, {"measurement_path_modified": False}) == []
    packet = compile_semantic_packet(text, context={"measurement_path_modified": True})
    assert packet.measurement_integrity["gate_status"] == "FAILED"
    assert packet.scores["measurement_integrity"] < 0.4


def test_general_cpu_description_has_no_applicable_measurement_gate():
    packet = compile_semantic_packet("The computer CPU processes instructions and memory stores data.")
    assert packet.measurement_integrity["paths"] == []
    assert packet.measurement_integrity["gate_status"] == "NOT_APPLICABLE"
    assert packet.score_provenance["measurement_integrity"]["origin"] == "unassessed_default"
    assert packet.score_provenance["measurement_integrity"]["evidence_status"] == "not_applicable"


def test_reported_observation_on_a_routed_packet_still_requires_path_evidence():
    packet = compile_semantic_packet(
        "The computer CPU processes instructions and memory stores data. "
        "Telemetry reports CPU utilization at 12.5 percent."
    )
    assert packet.measurement_integrity["gate_status"] == "UNVERIFIED"
    assert packet.scores["measurement_integrity"] < 0.4
    assert packet.scores["hard_gates_passed"] == 0.0
    assert packet.dataset_row["quality"]["training_ready"] is False


def test_self_report_contradiction_checker_is_public_and_reference_only():
    # Coherence audit K-9: the output_over_self_report law's checker was an
    # orphan (zero references, no export, no trace entry). It is now exported
    # from the gates package and cataloged reference_only in every trace;
    # ordinary compilation still never invokes it (packets carry no
    # self-report/observation pair).
    from semantic_compiler.gates import check_self_report_contradiction

    contradicted = check_self_report_contradiction(
        {"gpu_utilization_percent": 5, "service": "healthy"},
        [{"contradicts_claim": "gpu_utilization_percent", "observed_value": 60, "source": "fan_telemetry"}],
    )
    assert contradicted["gate_passed"] is False
    assert contradicted["self_report_reliable"] is False
    assert contradicted["contradictions"][0]["ruling"] == "EXTERNAL_OBSERVATION_PREVAILS"
    assert contradicted["contradictions"][0]["law"] == "output_over_self_report"

    consistent = check_self_report_contradiction(
        {"gpu_utilization_percent": 5},
        [{"contradicts_claim": "gpu_utilization_percent", "observed_value": 5, "source": "fan_telemetry"}],
    )
    assert consistent["gate_passed"] is True
    assert consistent["contradictions"] == []

    packet = compile_semantic_packet("The GPU reports 5 percent utilization.")
    entry = packet.gate_execution["self_report_integrity"]
    assert entry["execution"] == "reference_only"
    assert entry["method"] == "gates.measurement.check_self_report_contradiction"
