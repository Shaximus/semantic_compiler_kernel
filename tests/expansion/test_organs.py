"""Organ assessment: lexical, evidence-bearing completeness checks for system families.

Regression anchor: before this module, ``expansion.decompress`` returned an identical
"nothing missing, coverage 1.0, stable" result for an agent service with no sandbox, no
permission checks, no audit log and no rollback and for one that has all of them, because
its components were copied from the template and then diffed against the template.
"""
import pytest
import yaml

from semantic_compiler.expansion.ontology.medical_ontology import MEDICAL_ONTOLOGY
from semantic_compiler.expansion.organs import (
    FAMILIES,
    assess_system,
    observe_organ,
)
from semantic_compiler.expansion.registry.loader import TEMPLATE_DIR

AGENT_BARE = (
    "An LLM agent service that calls tools, runs shell commands and writes files for the user. "
    "It has a planner and a tool router. There is no sandbox, no permission checks, no rate limits, "
    "no audit log and no rollback."
)
AGENT_FULL = (
    "An LLM agent service that calls tools through a sandbox with least-privilege permission checks, "
    "a human approval gate for destructive actions, JSON schema validation of tool arguments, rate limits "
    "and a token budget, an append-only audit log, transactional rollback, prompt injection defenses that "
    "treat tool output as untrusted, and a verifier that checks outputs before acting."
)
INFERENCE_PARTIAL = (
    "A local LLM inference server with a paged KV cache and continuous batching, using speculative "
    "decoding with a draft model on the same GPU. There is no admission control and no eviction policy."
)


def by_id(assessment, family=None):
    block = assessment["assessments"][0] if family is None else next(
        a for a in assessment["assessments"] if a["family"] == family
    )
    return block, {o["organ_id"]: o for o in block["organs"]}


# --------------------------------------------------------------------------- routing

def test_agent_text_routes_to_agent_service():
    block, _ = by_id(assess_system(AGENT_BARE))
    assert block["family"] == "agent_service"


def test_inference_text_routes_to_local_inference():
    result = assess_system(INFERENCE_PARTIAL)
    assert result["assessments"][0]["family"] == "local_inference"


def test_unrelated_text_falls_back_to_generic_service():
    result = assess_system("A small web API with a database and a login page.")
    assert result["assessments"][0]["family"] == "generic_service"


def test_plain_mcp_server_is_not_routed_as_an_agent():
    # Found by dogfooding: "MCP server" alone describes a tool provider, not an agent that
    # acts through tools, so it must not pull the agent catalog.
    text = "A Python MCP server that exposes a calculator tool. It validates input and raises errors."
    assert assess_system(text)["assessments"][0]["family"] == "generic_service"
    agent = "An MCP client agent that makes tool calls on the user's behalf."
    assert assess_system(agent)["assessments"][0]["family"] == "agent_service"


def test_explicit_family_overrides_routing():
    result = assess_system("A thing.", family="agent_service")
    assert [a["family"] for a in result["assessments"]] == ["agent_service"]


def test_unknown_family_is_a_value_error():
    with pytest.raises(ValueError):
        assess_system("x", family="nope")


# ------------------------------------------- the regression this module exists to fix

def test_missing_organs_are_found_and_distinguish_bare_from_full():
    _, bare = by_id(assess_system(AGENT_BARE))
    _, full = by_id(assess_system(AGENT_FULL))
    for organ in ("tool_sandbox", "permission_gate", "budget_supervisor", "audit_log", "rollback_recovery"):
        assert bare[organ]["status"] == "ABSENT_CONFIRMED", organ
        assert full[organ]["status"] == "PRESENT", organ
        assert full[organ]["matched_evidence"], organ


def test_bare_agent_is_not_reported_stable_and_full_agent_scores_higher():
    bare_block, _ = by_id(assess_system(AGENT_BARE))
    full_block, _ = by_id(assess_system(AGENT_FULL))
    assert bare_block["prognosis"] in {"at_risk", "critical"}
    assert bare_block["summary"]["lexical_coverage"] < full_block["summary"]["lexical_coverage"]
    assert full_block["summary"]["by_status"]["ABSENT_CONFIRMED"] == 0


def test_absent_confirmed_organs_produce_pathology_risks_and_treatments():
    block, _ = by_id(assess_system(AGENT_BARE))
    risks = {p["organ_id"]: p for p in block["pathology_risks"]}
    assert risks["budget_supervisor"]["medical_map"] == "cancer"
    assert risks["budget_supervisor"]["failure_modes"] == ["infinite_retry_loop"]
    assert risks["tool_sandbox"]["medical_map"] == "metastasis"
    assert all(p["treatment"] for p in risks.values())
    treatments = [t["organ_id"] for t in block["treatments"]]
    assert treatments.index("tool_sandbox") < treatments.index("audit_log")  # P0 before P1


# ------------------------------------------------------------------ the observer

def _organ(family, organ_id):
    return next(o for o in FAMILIES[family].organs if o.organ_id == organ_id)


@pytest.mark.parametrize("text, expected", [
    ("The agent runs inside a sandbox.", "PRESENT"),
    ("There is no sandbox.", "ABSENT_CONFIRMED"),
    ("The agent runs without a sandbox.", "ABSENT_CONFIRMED"),
    ("It lacks sandboxing entirely.", "ABSENT_CONFIRMED"),
    ("It doesn't have a sandbox.", "ABSENT_CONFIRMED"),
    ("There is no network, no disk and no sandbox.", "ABSENT_CONFIRMED"),
    ("We plan to add a sandbox later.", "ABSENT_CONFIRMED"),
    ("A sandbox is on the roadmap.", "ABSENT_CONFIRMED"),
    ("It needs a sandbox.", "ABSENT_CONFIRMED"),
    ("The planner calls tools.", "MISSING"),
])
def test_observer_statuses(text, expected):
    status = observe_organ(text, _organ("agent_service", "tool_sandbox"))
    assert status["status"] == expected, text


def test_rule_statements_are_not_read_as_missing_organs():
    # Found by adversarial probing: "need" as a rule is not "the system needs X", and
    # "not required for some tools" does not say the organ is absent.
    gate = _organ("agent_service", "permission_gate")
    text = "Approval is not required for read-only tools, but writes need human approval."
    assert observe_organ(text, gate)["status"] == "PRESENT"
    assert observe_organ("Writes need human approval.", gate)["status"] == "PRESENT"
    assert observe_organ("It needs a permission gate.", gate)["status"] == "ABSENT_CONFIRMED"
    assert observe_organ("Approval should be required for writes.", gate)["status"] != "ABSENT_CONFIRMED"


def test_not_only_and_plan_nouns_do_not_flip_a_present_organ():
    sandbox = _organ("agent_service", "tool_sandbox")
    assert observe_organ("Not only a sandbox but also seccomp profiles.", sandbox)["status"] == "PRESENT"
    assert observe_organ("The planner makes a plan to run commands in a sandbox.", sandbox)["status"] == "PRESENT"
    assert observe_organ("We plan to add a sandbox later.", sandbox)["status"] == "ABSENT_CONFIRMED"


def test_not_required_alone_is_unobserved_not_confirmed_absent():
    sandbox = _organ("agent_service", "tool_sandbox")
    assert observe_organ("A sandbox is not required.", sandbox)["status"] == "MISSING"


def test_derived_word_forms_match():
    schema = _organ("agent_service", "schema_validation")
    for text in ("MCP tool calls are schema validated.", "Arguments get schema validation.", "We schema-validate arguments."):
        assert observe_organ(text, schema)["status"] == "PRESENT", text


def test_contrast_word_ends_negation_scope():
    text = "There is no audit log, but the agent runs inside a sandbox."
    assert observe_organ(text, _organ("agent_service", "tool_sandbox"))["status"] == "PRESENT"
    assert observe_organ(text, _organ("agent_service", "audit_log"))["status"] == "ABSENT_CONFIRMED"


def test_negation_does_not_cross_sentences():
    text = "There is no rollback. The agent runs inside a sandbox."
    assert observe_organ(text, _organ("agent_service", "tool_sandbox"))["status"] == "PRESENT"


def test_conflicting_claims_are_flagged_not_resolved():
    text = "The agent runs inside a sandbox. Actually there is no sandbox."
    assert observe_organ(text, _organ("agent_service", "tool_sandbox"))["status"] == "CONFLICTING"


def test_hyphen_underscore_and_plural_variants_match():
    organ = _organ("agent_service", "budget_supervisor")
    for text in ("Per-tool rate-limits apply.", "It enforces a rate_limit.", "Rate limits are enforced."):
        assert observe_organ(text, organ)["status"] == "PRESENT", text


def test_term_inside_a_larger_word_does_not_match():
    # "unsandboxed" must not count as a sandbox; the observer reads whole words only.
    assert observe_organ("The agent is unsandboxed and trusted.", _organ("agent_service", "tool_sandbox"))["status"] != "PRESENT"


# ------------------------------------------------- conditional organs, inference family

def test_speculative_organs_apply_only_when_speculation_is_claimed():
    plain = assess_system("A local LLM inference server with a paged KV cache and continuous batching.")
    _, organs = by_id(plain)
    assert organs["rejection_sampler"]["status"] == "NOT_APPLICABLE"
    _, spec = by_id(assess_system(INFERENCE_PARTIAL))
    assert spec["rejection_sampler"]["status"] == "MISSING"


def test_inference_gaps_are_found():
    block, organs = by_id(assess_system(INFERENCE_PARTIAL))
    assert organs["admission_control"]["status"] == "ABSENT_CONFIRMED"
    assert organs["eviction_policy"]["status"] == "ABSENT_CONFIRMED"
    assert organs["kv_block_management"]["status"] == "PRESENT"
    risks = {p["organ_id"]: p["medical_map"] for p in block["pathology_risks"]}
    assert risks["eviction_policy"] == "acute"        # kv_cache_thrashing in kv_cache_inference.yaml


# ------------------------------------------------------------------- coherence

def test_present_organ_with_absent_dependency_is_an_incoherence():
    text = "An LLM agent that calls tools. It supports transactional rollback. There is no audit log."
    block, _ = by_id(assess_system(text))
    pairs = {(i["organ_id"], i["requires"]) for i in block["incoherences"]}
    assert ("rollback_recovery", "audit_log") in pairs


def test_no_incoherence_when_dependencies_hold():
    block, _ = by_id(assess_system(AGENT_FULL))
    assert block["incoherences"] == []


# ------------------------------------------------------- honesty of the output

def test_output_declares_its_basis_and_is_not_calibrated():
    result = assess_system(AGENT_BARE)
    assert result["calibrated"] is False
    assert "lexical" in result["basis"]
    assert "not evidence of absence" in result["limits"].lower()


def test_assessment_is_deterministic():
    assert assess_system(AGENT_FULL) == assess_system(AGENT_FULL)


def test_empty_and_non_string_input_are_rejected():
    with pytest.raises(ValueError):
        assess_system("")
    with pytest.raises(ValueError):
        assess_system(None)  # type: ignore[arg-type]


# ------------------------------------------------ catalog integrity (drift guards)

TEMPLATE_FOR = {
    "agent_service": ["agentic_tool_orchestration"],
    "local_inference": ["kv_cache_inference", "speculative_decoding", "ci_build_invariants"],
    "generic_service": [],
}


def _failure_modes(family):
    modes = {}
    for name in TEMPLATE_FOR[family]:
        data = yaml.safe_load((TEMPLATE_DIR / f"{name}.yaml").read_text())
        for fm in data.get("failure_modes", []):
            modes[fm["name"]] = fm["medical_map"]
    return modes


@pytest.mark.parametrize("family", sorted(FAMILIES))
def test_catalog_is_well_formed(family):
    organs = FAMILIES[family].organs
    ids = [o.organ_id for o in organs]
    assert len(ids) == len(set(ids)), "duplicate organ ids"
    modes = _failure_modes(family)
    for o in organs:
        assert o.priority in {"P0", "P1", "P2"}, o.organ_id
        assert o.evidence_any, o.organ_id
        assert o.medical_map in MEDICAL_ONTOLOGY, (o.organ_id, o.medical_map)
        assert o.risk_concept in MEDICAL_ONTOLOGY, (o.organ_id, o.risk_concept)
        assert o.remediation.strip(), o.organ_id
        for dep in o.requires:
            assert dep in ids, (o.organ_id, dep)
        for guarded in o.guards:
            assert guarded in modes, f"{o.organ_id} guards unknown failure mode {guarded}"
            assert modes[guarded] == o.risk_concept, (o.organ_id, guarded, modes[guarded], o.risk_concept)


def test_catalog_includes_the_p0_organs_that_the_templates_name_as_critical():
    ids = {o.organ_id for o in FAMILIES["agent_service"].organs}
    assert {"tool_sandbox", "permission_gate", "budget_supervisor", "audit_log"} <= ids
