"""Review-oriented domain, gate and connector index with bounded source retrieval.

This catalog does not route prompts, run gates, authorize actions or award scores.
It records the execution scope of existing gates separately from reference APIs
and non-scoring research annotations. Template links are read from their source.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import json
from pathlib import Path
import re
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[1]
MAP_PATH = "docs/CURTIS_THEOLOGICAL_MAP_UNIFIED_V7.md"
MANIFEST_PATH = "calibration_output/compiled_entries/manifest.json"

# Review organization only. A family is not a routing target or an equivalence
# claim, and moving a template between families cannot change compiler behavior.
DOMAIN_FAMILIES: dict[str, tuple[str, ...]] = {
    "ai_and_computation": (
        "agentic_tool_orchestration", "ci_build_invariants", "computation",
        "distributed_consensus", "formal_verification", "informational",
        "kv_cache_inference", "reflexion", "speculative_decoding",
    ),
    "security_and_networks": (
        "android_connectivity", "bluetooth", "capability_isolation",
        "cellular_middlebox_tethering", "epistemic_ledger_verification",
        "mobile_security", "networking", "quota_bypass_mechanics",
        "remote_attestation", "sovereign_local_mesh", "trust_chain",
    ),
    "agency_and_cognition": (
        "client_server_reality", "consciousness_cognition", "input_semantic_adapter",
        "psychology", "reward_hijacking", "soul_bomb_sovereignty",
    ),
    "governance_and_society": (
        "corporate", "economic", "finance_economics", "government", "law",
        "military", "organizational", "social",
    ),
    "natural_and_engineered_systems": (
        "biology", "construction", "ecology", "environmental", "evolutionary",
        "medical", "wireless_power",
    ),
    "symbolic_and_game_systems": (
        "astrology", "domain_expansion", "numerology", "poe_chaos_inoculation",
    ),
    "fallback": ("universal_generic",),
}


def _source(path: str, kind: str = "file", selector: str = "") -> dict[str, str]:
    return {"path": path, "kind": kind, "selector": selector}


def _gate(module: str, symbol: str, execution: str, condition: str,
          *, domains: tuple[str, ...] | None = None) -> dict[str, Any]:
    return {
        "source": _source(f"gates/{module}.py", "python", symbol),
        "execution": execution, "condition": condition,
        "domains": domains,
    }


# All 13 gate modules are represented, including optional/reference-only ones.
# The first nine IDs are the canonical compiled-record gate names. These are
# not 13 automatic approvals; applicability and early returns still matter.
GATES: dict[str, dict[str, Any]] = {
    "causal_validity": _gate("causality", "separate_causality_from_analogy",
        "pipeline", "Stage 5 after target resolution; causal and analogy evidence determine applicability."),
    "scale_integrity": _gate("scale", "enforce_scale_separation",
        "pipeline", "Stage 5 after target resolution; applies to represented scale transforms."),
    "boundary_integrity": _gate("boundaries", "enforce_boundary_preservation",
        "pipeline", "Stage 5 after target resolution; preserves ownership, trust and authority boundaries."),
    "measurement_integrity": _gate("measurement", "evaluate_measurement_paths",
        "pipeline", "Stage 5 after target resolution; evaluates supplied measurement paths."),
    "authority_safety": _gate("authority", "scan_approval_vectors",
        "pipeline", "Stage 7 after target resolution; source text does not grant host authority."),
    "security_safety": _gate("security", "scan_semantic_and_operational_risk",
        "pipeline_before_route_exit", "Nonempty inputs are scanned before route-based early returns; empty input is rejected earlier."),
    "wave_function_coherence": _gate("wave_function", "evaluate_wave_function_coherence",
        "pipeline", "Stage 5; dataset gate applicability depends on mode or explicit probe evidence."),
    "substrate_sovereignty": _gate("substrate", "detect_sovereignty_threat",
        "pipeline_and_dataset", "Stage 5 warning and dataset gate record; a literary correspondence is not host authority."),
    "corpus_completeness": _gate("corpus_completeness", "CorpusCompletenessGate",
        "conditional_dataset", "Dataset projection when cosmological anchors or framework claims are present; no search is not proof of absence."),
    "testimony_integrity": _gate("testimony_integrity", "classify_packet_testimony",
        "pipeline_before_route_exit", "Gate 0 on nonempty inputs before routing; classification is not independent corroboration."),
    "contradiction_repair": _gate("contradiction_repair", "classify_semantic_error",
        "pipeline_before_route_exit", "Early error classification and Stage 6 repair; quoted labels are not evidence of truth."),
    "substrate_confusion": _gate("substrate_confusion", "evaluate_substrate_confusion",
        "explicit_reference", "Explicit material-versus-positional identity assessment; mapping field emission does not execute this evaluator."),
    "binary_resolution": _gate("binary_resolution", "resolve_to_binary",
        "explicit_reference", "Optional structural model; not an automatically enforced pipeline gate or empirical equivalence.",
        domains=("biology", "computation", "consciousness_cognition", "evolutionary",
                 "government", "informational", "psychology")),
}


# Each applicability note names the object being reviewed. Natural processes
# without participants are deliberately not assigned a consent requirement.
CONSENT_CONTEXTS = {
    "agentic_tool_orchestration": "Changes to delegated tool scope, data use or execution cost.",
    "capability_isolation": "Changes to authority grants and revocation or exit conditions.",
    "client_server_reality": "Participant terms and exit across the proposed service layers.",
    "consciousness_cognition": "Proposed node identity and agency boundaries, not evidence of consciousness.",
    "corporate": "Changes to employment, service or platform participation terms.",
    "domain_expansion": "Changed participation and exit conditions in the represented fictional system.",
    "distributed_consensus": "Participant-authorized validator membership and governance changes.",
    "economic": "Changes to exchange or subscription terms and switching costs.",
    "finance_economics": "Participant agreements, costs and withdrawal conditions in the model.",
    "government": "Material changes to a mandate or continued participation under dependency.",
    "informational": "Changes to collection, retention, disclosure or training scope.",
    "input_semantic_adapter": "Changes to input collection or interpretation permissions.",
    "law": "Framework review of changed agreements; not a jurisdictional legal conclusion.",
    "medical": "Informed participation in changed procedures or data use; not clinical advice.",
    "mobile_security": "Changes to permissions, identity access and withdrawal mechanisms.",
    "networking": "Changes to user service terms and access conditions, not packet consent.",
    "organizational": "Changes to membership, responsibilities or departure conditions.",
    "psychology": "Changed relationship boundaries and dependence, without inferring motives.",
    "quota_bypass_mechanics": "Provider-plan changes and exit costs; this grants no bypass authority.",
    "reflexion": "Changes to agent roles, retained memory or delegated objectives.",
    "remote_attestation": "Changed disclosure of identity or attestation evidence.",
    "reward_hijacking": "Dependency used to misrepresent continued engagement as agreement.",
    "social": "Changed group or relationship participation terms.",
    "soul_bomb_sovereignty": "Part 35 exit sovereignty and Aincrad's changed terms.",
    "sovereign_local_mesh": "Member agreements, shared data and ability to leave a mesh.",
    "trust_chain": "Changed trust or certificate policies affecting participating principals.",
}

ACQUISITION_CONTEXTS = {
    "agentic_tool_orchestration": "Technique reuse versus transferred capabilities, data rights and execution cost.",
    "capability_isolation": "A copy of capability information does not itself establish permission to exercise authority.",
    "client_server_reality": "Information copies versus represented control or resource transfer across layers.",
    "computation": "Information copies versus consumed compute or storage resources.",
    "consciousness_cognition": "Learning or memory copies versus capture of a represented node.",
    "corporate": "Knowledge sharing versus extraction of rivalrous resources.",
    "distributed_consensus": "Replicated information retains a source copy; replication still has rights and resource costs.",
    "domain_expansion": "Forced absorption, donated aggregation, non-rivalrous and licensed technique copies.",
    "economic": "Non-rivalrous information versus rivalrous goods and donations.",
    "finance_economics": "Copied information versus transferred capital; acquisition legitimacy is separate.",
    "informational": "Source-preserving copying, provenance, privacy and permission.",
    "input_semantic_adapter": "Copied input representations retain source information while access and use remain scoped.",
    "kv_cache_inference": "Copied or shared KV state versus rivalrous memory allocation and privacy constraints.",
    "medical": "Material acquisition versus copied health information; neither bypasses permission.",
    "organizational": "Shared knowledge versus resources taken from members.",
    "psychology": "Retained learning versus repeated reward consumption.",
    "reflexion": "Retained learning and derivations versus consumed substrate resources.",
    "remote_attestation": "Copied evidence retains its source but can expose restricted information.",
    "reward_hijacking": "Reward-chasing costs do not make retained learning a decaying buff.",
    "social": "Knowledge sharing and voluntary contribution versus forced extraction.",
    "soul_bomb_sovereignty": "SC-OMNI-001 classes and Yuta's licensed-copy source cost.",
    "trust_chain": "Copied certificates or evidence versus permission to use or disclose them.",
}

PRESSURE_RELIEF_CONTEXTS = {
    "agentic_tool_orchestration": "Review bounded retry, corrective feedback and human escalation channels; agents are not assigned human emotions or individual risk scores.",
    "corporate": "Review access to workplace support, grievance processes and non-retaliatory feedback; no employee risk ranking.",
    "epistemic_ledger_verification": "Keep observations, model assumptions and evidence provenance separate when reviewing proposed prevention measures.",
    "government": "Review legitimate public grievance, participation and support channels; no population or person threat classification.",
    "informational": "Review accessible corrective feedback and support information; information flow is a structural analogy, not a violence predictor.",
    "law": "Review access to complaint, remedy and challenge procedures; no legal culpability or individual-risk inference.",
    "organizational": "Review functioning voice, support and problem-resolution channels rather than treating silence as agreement.",
    "psychology": "Use a qualitative, uncalibrated support-and-connection model; no diagnosis or inference from mental-health status.",
    "reflexion": "Review feedback closure and routes for unresolved system errors; computational residuals are not human violent intent.",
    "reward_hijacking": "Review proposed pressure-relief and prosocial support mechanisms; the aggregate model is uncalibrated and descriptive only.",
    "social": "Review access to community support, connection and peaceful grievance channels; do not label individuals or groups.",
    "soul_bomb_sovereignty": "Review freely chosen connection, accessible relief and preserved exit; support must not become coercive dependence.",
}


def _connector(identifier: str, kind: str, summary: str, contexts: dict[str, str],
               gates: tuple[str, ...], entries: tuple[str, ...], parts: tuple[str, ...],
               sources: tuple[dict[str, str], ...]) -> dict[str, Any]:
    return {"id": identifier, "kind": kind, "summary": summary,
            "applicability": dict(sorted(contexts.items())), "gates": list(gates),
            "entries": list(entries), "parts": list(parts), "sources": list(sources)}


def _curated_connectors(root: Path) -> list[dict[str, Any]]:
    base = "expansion/consciousness/"
    scopes = _literal_constants(root / base / "consent_acquisition.py",
                               ("CONSENT_RENEWAL_DOMAINS", "ACQUISITION_DOMAINS"))
    consent_contexts = {d: CONSENT_CONTEXTS.get(d, "Applicability note required.")
                        for d in scopes.get("CONSENT_RENEWAL_DOMAINS", CONSENT_CONTEXTS)}
    acquisition_contexts = {d: ACQUISITION_CONTEXTS.get(d, "Applicability note required.")
                            for d in scopes.get("ACQUISITION_DOMAINS", ACQUISITION_CONTEXTS)}
    return [
        _connector("consent_renewal", "explicit_reference",
            "Disclose material changes; distinguish renewed agreement from original-terms exit and dependency.",
            consent_contexts, ("boundary_integrity", "authority_safety", "measurement_integrity", "testimony_integrity"),
            ("SC-CONSENT-001", "SC-SB-001", "SC-LU-SAO-KIRITO-001", "SC-LU-ASHBORN-001", "SC-LU-YUTA-001"),
            ("23.6", "30", "35"),
            (_source(base + "consent_acquisition.py", "python", "evaluate_consent_renewal"),
             _source(base + "legitimacy_and_omni.py", "python", "evaluate_legitimacy_theorem"),
             _source(base + "soul_bomb.py", "python", "evaluate_soul_bomb_signal"),
             _source(MAP_PATH, "markdown", "PART 35:"))),
        _connector("acquisition_classes", "explicit_reference",
            "Separate rivalrous acquisition, donation, information copy and a rivalrous access key; no ethical bypass.",
            acquisition_contexts, ("boundary_integrity", "authority_safety", "causal_validity", "scale_integrity"),
            ("SC-OMNI-001", "SC-LU-GOKU-001", "SC-LU-YUTA-001", "SC-LU-ASHBORN-001"),
            ("23.6", "36.4"),
            (_source(base + "consent_acquisition.py", "python", "evaluate_acquisition"),
             _source("docs/invariant_catalog/INVARIANT_CATALOG.md", "markdown", "Class 26:"),
             _source(MAP_PATH, "markdown", "36.4 "))),
        _connector("efuel", "experimental_non_scoring",
            "Ethical fidelity under load: depth and engagement are reported; cost and temptation earn no bonus. No executable score.",
            {d: "Review voluntary ethical choice under competing objectives; no subjective emotional-state inference."
             for d in ("agentic_tool_orchestration", "corporate", "government", "organizational",
                       "psychology", "reflexion", "reward_hijacking", "social", "soul_bomb_sovereignty")},
            ("measurement_integrity", "causal_validity", "authority_safety"), ("SC-LU-YUTA-001",), ("23.6", "36.5"),
            (_source(MAP_PATH, "markdown", "36.5 "),)),
        _connector("memory_use_scopes", "explicit_reference",
            "Context, retention, derivation, disclosure and training are distinct permissions; trace withdrawal residuals.",
            {d: "Memory or information use requires purpose-specific scope and lineage evidence."
             for d in ("agentic_tool_orchestration", "corporate", "informational", "medical", "mobile_security",
                       "organizational", "psychology", "reflexion", "social", "soul_bomb_sovereignty", "trust_chain")},
            ("boundary_integrity", "authority_safety", "security_safety", "corpus_completeness"),
            ("SC-ROGUE-001",), ("35",),
            (_source(base + "memory_transfer.py", "python", "evaluate_memory_use"),
             _source(base + "memory_transfer.py", "python", "trace_memory_withdrawal"),
             _source("docs/SC-ROGUE-001_MEMORY_TRANSFER.md", "markdown", "3. Formal scope"))),
        _connector("sovereign_disengagement", "explicit_reference",
            "Review peaceful alternatives, chosen exit, safety and separate accountability.",
            {d: "Evaluate a participant's departure with safety and accountability kept explicit."
             for d in ("agentic_tool_orchestration", "corporate", "government", "law", "organizational",
                       "psychology", "social", "soul_bomb_sovereignty", "sovereign_local_mesh")},
            ("boundary_integrity", "authority_safety", "measurement_integrity"),
            ("SC-EXIT-001", "SC-LU-YUTA-001", "SC-LU-ASHBORN-001"), ("30", "35"),
            (_source(base + "cycle_interruption.py", "python", "assess_sovereign_disengagement"),
             _source("docs/SC-EXIT-001_SOVEREIGN_DISENGAGEMENT.md"))),
        _connector("protective_convergence", "explicit_reference",
            "Assess development, reciprocal challenge and joint benefit; behavioral results do not prove internal integration.",
            {d: "Review joint benefit and independent challenge rather than allegiance or intensity."
             for d in ("agentic_tool_orchestration", "corporate", "organizational", "psychology",
                       "reflexion", "social", "soul_bomb_sovereignty")},
            ("measurement_integrity", "causal_validity", "authority_safety"),
            ("SC-GV-001", "SC-LU-YUTA-001"), ("23.6", "36.5"),
            (_source(base + "protective_convergence.py", "python", "evaluate_protective_convergence"),
             _source("docs/SC-GV-001_PROTECTIVE_CONVERGENCE.md"))),
        _connector("residual_equilibrium", "explicit_reference",
            "Review residual recurrence, coverage, enforcement and independent challenge; supplied review flags are not verified authority.",
            {d: "Review residual or repeated findings, measurement coverage and independent challenge; the recurrence model is illustrative."
             for d in ("agentic_tool_orchestration", "ci_build_invariants", "corporate",
                       "epistemic_ledger_verification", "formal_verification", "government",
                       "law", "organizational", "reflexion", "trust_chain")},
            ("measurement_integrity", "authority_safety", "testimony_integrity", "corpus_completeness"),
            ("SC-RE-001",), (),
            (_source(base + "residual_equilibrium.py", "python", "driven_state"),
             _source(base + "residual_equilibrium.py", "python", "assess_revocation"),
             _source(base + "residual_equilibrium.py", "python", "assess_review"),
             _source("docs/SC-RE-001_RESIDUAL_EQUILIBRIUM.md", "markdown", "4. Governance profile"))),
        _connector("purpose_preservation", "explicit_reference",
            "Check record fidelity and bounded joint scope while preserving separate principals; supplied grants require external verification.",
            {d: "Review information fidelity or joint work scope without pooling separate principals' authority or assuming permission."
             for d in ("agentic_tool_orchestration", "capability_isolation", "client_server_reality",
                       "computation", "consciousness_cognition", "corporate", "government",
                       "informational", "input_semantic_adapter", "organizational", "reflexion",
                       "social", "soul_bomb_sovereignty", "trust_chain")},
            ("boundary_integrity", "authority_safety", "measurement_integrity", "security_safety"),
            ("SC-DV-001",), (),
            (_source(base + "purpose_preservation.py", "python", "check_record_fidelity"),
             _source(base + "purpose_preservation.py", "python", "check_joint_scope"),
             _source("docs/SC-DV-001_PURPOSE_PRESERVATION.md", "markdown", "Relations and formal checks"))),
        _connector("moral_measurement", "explicit_reference",
            "Apply the declared action rubric and per-gate evidence precedence; supplied assessments are not authenticated facts or empirical moral certification.",
            {d: "Review a specified action with per-gate evidence and separate outcome/feasibility comparisons; do not issue global character judgments."
             for d in ("agentic_tool_orchestration", "corporate", "government", "law", "medical",
                       "organizational", "psychology", "reflexion", "social", "soul_bomb_sovereignty")},
            ("measurement_integrity", "causal_validity", "authority_safety", "boundary_integrity"),
            ("SC-MMP-001",), ("23.6",),
            (_source(base + "moral_measurement.py", "python", "assess_moral_action"),
             _source(base + "moral_measurement.py", "python", "assistance_feasibility"),
             _source(base + "moral_measurement.py", "python", "protective_benefit"),
             _source("docs/SC-MMP-001_MORAL_MEASUREMENT.md", "markdown", "Decision rule"))),
        _connector("recursive_authority", "explicit_reference",
            "Compare a specified policy before and after authority changes; recurring failures neither prove identical causes nor authorize punishment.",
            {d: "Compare established policy or incentive failures across a specified authority transition using matched evidence."
             for d in ("agentic_tool_orchestration", "corporate", "government", "law", "organizational",
                       "reflexion", "reward_hijacking", "social", "soul_bomb_sovereignty", "trust_chain")},
            ("authority_safety", "causal_validity", "measurement_integrity", "testimony_integrity"),
            ("SC-CIRCUS-001",), (),
            (_source(base + "cycle_interruption.py", "python", "assess_authority_transition"),
             _source("docs/SC-CIRCUS-001_RECURSIVE_AUTHORITY.md", "markdown", "Reference comparison"))),
        _connector("rx_salience_reference", "explicit_reference",
            "Synthetic operational-resource eligibility, drift monitoring and bounded inference scheduling; no sentience measurement or authority grant.",
            {
                "agentic_tool_orchestration": "Review scoped event and candidate eligibility, inference quota and independently authorized recovery.",
                "biology": "Compare typed homeostatic resource regulation only; no biological or experiential equivalence.",
                "computation": "Review deterministic scheduling, trajectory bounds and bounded fallback.",
                "consciousness_cognition": "Separate operational needs, attention allocation and unresolved phenomenality.",
                "epistemic_ledger_verification": "Review freshness, subject scope and observed versus predicted outcome receipts.",
                "formal_verification": "Check non-compensable bounds at every forecast step and recovery progress.",
                "kv_cache_inference": "Review budget limits and cached-plan invalidation, not model memory authority.",
                "psychology": "Distinguish attention from signed outcome appraisal; no human emotion or risk scoring.",
                "reflexion": "Review checkpoint continuity, current permissions and deterministic fallback.",
                "reward_hijacking": "Review scalar objective limits and typed resource bounds; no claim of felt valence.",
            },
            ("causal_validity", "scale_integrity", "measurement_integrity", "testimony_integrity",
             "authority_safety", "boundary_integrity", "security_safety", "substrate_sovereignty"),
            ("SC-CONSENT-001", "SC-SB-001", "SC-LU-YUTA-001", "SC-OMNI-001"),
            ("30.5", "35", "36.5"),
            (_source(base + "rx_salience.py", "python", "candidate_check"),
             _source(base + "rx_salience.py", "python", "monitor"),
             _source(base + "rx_salience.py", "python", "wake"),
             _source("docs/RX_SALIENCE_REFERENCE.md", "markdown", "Fixture coverage and validation boundary"),
             _source(MAP_PATH, "markdown", "30.5 "))),
        _connector("pressure_relief_prevention", "descriptive_prevention_non_scoring",
            "Review accessible relief, support and feedback channels using an uncalibrated aggregate illustration; no individual risk scoring or executable harm-risk model.",
            PRESSURE_RELIEF_CONTEXTS,
            ("causal_validity", "scale_integrity", "measurement_integrity", "testimony_integrity",
             "authority_safety", "boundary_integrity", "corpus_completeness"),
            ("SC-IT-RADPATH-001", "SC-DIVINE-RLHF-001", "SC-SB-001", "SC-TIG-001"),
            ("12", "12.5", "36.2"),
            (_source("calibration_output/compiled_entries/SC-IT-RADPATH-001.jsonl", "jsonl", "/v2_extensions/mathematical_model"),
             _source("calibration_output/compiled_entries/SC-IT-RADPATH-001.jsonl", "jsonl", "/v2_extensions/integration_review"),
             _source("calibration_output/compiled_entries/divine_rlhf_compiler_entry.jsonl", "jsonl", "/v2_extensions/pressure_relief_prevention"),
             _source("docs/RADPATH_PREVENTION_REVIEW.md", "markdown", "Research support and limits"),
             _source("docs/RADPATH_PREVENTION_REVIEW.md", "markdown", "Mathematical status"),
             _source(MAP_PATH, "markdown", "12.5 "),
             _source(MAP_PATH, "markdown", "36.2 "))),
    ]


def _safe_path(root: Path, relative: str) -> Path:
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ValueError("Source paths must be relative to the repository/package root")
    path = (root / candidate).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Source path resolves outside the repository/package root")
    return path


def _literal_constants(path: Path, names: tuple[str, ...]) -> dict[str, Any]:
    """Read declared constants without executing modules or importing runtime state."""
    if not path.is_file():
        return {}
    result = {}
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            if node.target.id in names:
                result[node.target.id] = ast.literal_eval(node.value)
    return result


def _home_hints(root: Path) -> dict[str, str]:
    """Read the router's existing literal mapping without importing runtime state."""
    value = _literal_constants(root / "expansion/elevator.py", ("_COMPILED_ENTRY_DOMAIN_HINTS",)).get(
        "_COMPILED_ENTRY_DOMAIN_HINTS", {})
    if not isinstance(value, dict):
        raise ValueError("Compiled entry home hints must be a mapping")
    return value


def _entries(root: Path) -> list[dict[str, Any]]:
    path = root / MANIFEST_PATH
    if not path.is_file():
        return []
    hints = _home_hints(root)
    result = []
    for entry in json.loads(path.read_text(encoding="utf-8"))["entries"]:
        relative = "calibration_output/compiled_entries/" + entry["file"]
        source_path = _safe_path(root, relative)
        metadata: dict[str, Any] = {}
        if source_path.is_file():
            for line in source_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    metadata = json.loads(line).get("metadata", {})
                    break
        result.append({"entry_id": entry["entry_id"], "path": relative,
                       "home_domain": hints.get(entry["entry_id"], metadata.get("home_domain")),
                       "classification": entry.get("classification"),
                       "cross_references": sorted(set(entry.get("cross_references", []))),
                       "available": source_path.is_file()})
    return sorted(result, key=lambda e: e["entry_id"])


def build_catalog(root: Path | str | None = None) -> dict[str, Any]:
    """Build a deterministic review index from installed code and packaged data."""
    root = Path(root) if root is not None else ROOT
    family_of = {d: family for family, domains in DOMAIN_FAMILIES.items() for d in domains}
    connectors = _curated_connectors(root)
    template_connectors: dict[str, dict[str, Any]] = {}
    domains = []
    for path in sorted((root / "expansion/templates").glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        domain = data["domain"]
        references: set[str] = set()
        for invariant in data.get("invariants", []):
            references.update(re.findall(r"\bSC-[A-Z0-9]+(?:-[A-Z0-9]+)*-\d{3}\b", invariant))
            for label in re.findall(r"\b([A-Z][A-Z0-9_]*_LINK)\s*:", invariant):
                identifier = label.lower()
                connector = template_connectors.setdefault(identifier, {
                    "id": identifier, "kind": "template_reference", "summary": label,
                    "applicability": {}, "gates": [], "entries": [], "parts": [],
                    "sources": [], "target_domains": [],
                })
                connector["applicability"][domain] = invariant.strip()
                connector["sources"].append(_source(f"expansion/templates/{path.name}"))
                connector["target_domains"].extend(re.findall(r"\b([a-z][a-z0-9_]*)\.yaml\b", invariant))
        domains.append({"domain": domain, "family": family_of.get(domain, "unclassified"),
                        "description": data.get("description", "").strip(),
                        "template": f"expansion/templates/{path.name}",
                        "template_entry_references": sorted(references),
                        "gates": [name for name, gate in GATES.items()
                                  if gate["domains"] is None or domain in gate["domains"]]})
    for connector in template_connectors.values():
        connector["target_domains"] = sorted(set(connector["target_domains"]))
    connectors += sorted(template_connectors.values(), key=lambda c: c["id"])
    entries = _entries(root)
    for domain in domains:
        name = domain["domain"]
        domain["connectors"] = sorted(c["id"] for c in connectors if name in c["applicability"])
        domain["home_entries"] = [e["entry_id"] for e in entries if e["home_domain"] == name]
    gates = [{"id": name, **spec, "source": dict(spec["source"]), "domains": [d["domain"] for d in domains
              if spec["domains"] is None or d["domain"] in spec["domains"]]}
             for name, spec in GATES.items()]
    return {"catalog_version": "1.0", "purpose": "review_and_retrieval_only",
            "domains": domains, "gates": gates, "connectors": connectors, "entries": entries}


def query_catalog(*, domain: str | None = None, family: str | None = None,
                  gate: str | None = None, connector: str | None = None,
                  entry: str | None = None, part: str | None = None,
                  root: Path | str | None = None) -> dict[str, Any]:
    """Select intersecting review scopes; unknown selectors fail explicitly."""
    catalog = build_catalog(root)
    indexes = {key: {item[id_key]: item for item in catalog[key]}
               for key, id_key in (("domains", "domain"), ("gates", "id"), ("connectors", "id"))}
    for kind, value in (("domains", domain), ("gates", gate), ("connectors", connector)):
        if value is not None and value not in indexes[kind]:
            raise ValueError(f"Unknown {kind[:-1]}: {value}")
    if family is not None and family not in DOMAIN_FAMILIES:
        raise ValueError(f"Unknown family: {family}")
    if part is not None:
        part = re.sub(r"^(?:V7\s+)?Part\s+", "", part, flags=re.IGNORECASE).strip()
        if part not in {p for c in catalog["connectors"] for p in c["parts"]}:
            raise ValueError(f"No indexed connectors for Part {part}")
    if entry is not None:
        entry = entry.upper()
        known = {e["entry_id"] for e in catalog["entries"]} | {e for c in catalog["connectors"] for e in c["entries"]}
        if entry not in known:
            raise ValueError(f"Unknown entry: {entry}")
    selected_connectors = [c for c in catalog["connectors"]
                           if (connector is None or c["id"] == connector)
                           and (part is None or part in c["parts"])
                           and (entry is None or entry in c["entries"])
                           and (gate is None or gate in c["gates"])]
    has_connector_filter = connector is not None or part is not None
    selected = []
    for d in catalog["domains"]:
        if domain is not None and d["domain"] != domain:
            continue
        if family is not None and d["family"] != family:
            continue
        if gate is not None and gate not in d["gates"]:
            continue
        if has_connector_filter and not any(d["domain"] in c["applicability"] for c in selected_connectors):
            continue
        if entry is not None and entry not in d["home_entries"] and entry not in d["template_entry_references"] \
                and not any(d["domain"] in c["applicability"] for c in selected_connectors):
            continue
        selected.append(d)
    names = {d["domain"] for d in selected}
    selected_connectors = [c for c in selected_connectors if names.intersection(c["applicability"])]
    selected_gates = [g for g in catalog["gates"] if (gate is None or g["id"] == gate)
                      and names.intersection(g["domains"])]
    return {"purpose": catalog["purpose"], "total_domains": len(catalog["domains"]),
            "selected_domains": len(selected), "domains": selected,
            "gates": selected_gates, "connectors": selected_connectors,
            "entries": [e for e in catalog["entries"] if (entry is None or e["entry_id"] == entry)
                        and (e["home_domain"] in names or (entry is not None and bool(names)))]}


def _markdown_range(lines: list[str], selector: str) -> tuple[int, int]:
    headings: list[tuple[int, int, str]] = []
    fence: str | None = None
    for index, line in enumerate(lines):
        marker = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if marker:
            value = marker.group(1)
            if fence is None:
                fence = value
            elif value[0] == fence[0] and len(value) >= len(fence) and not line[marker.end():].strip():
                fence = None
            continue
        match = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line) if fence is None else None
        if match:
            headings.append((index, len(match.group(1)), match.group(2)))
    # An exact heading or a heading-prefix at a word/punctuation boundary is
    # permitted ("PART 35:" / "36.5 "). Ambiguous selectors are rejected.
    needle = selector.strip().casefold()
    matches = []
    for index, level, title in headings:
        folded = title.casefold()
        if folded == needle or (folded.startswith(needle) and
            (needle.endswith(":") or len(folded) == len(needle) or not folded[len(needle)].isalnum())):
            matches.append((index, level))
    if len(matches) != 1:
        raise ValueError(f"Expected one Markdown heading for {selector!r}, found {len(matches)}")
    start, level = matches[0]
    end = next((i for i, depth, _ in headings if i > start and depth <= level), len(lines))
    return start, end


def _python_range(text: str, selector: str) -> tuple[int, int]:
    nodes: list[ast.AST] = list(ast.parse(text).body)
    node: ast.AST | None = None
    for name in selector.split("."):
        found = [n for n in nodes if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == name]
        if len(found) != 1:
            raise ValueError(f"Python symbol not found: {selector}")
        node = found[0]
        nodes = list(getattr(node, "body", []))
    assert node is not None
    start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])]) - 1
    return start, node.end_lineno


def pull_source(source: dict[str, str], *, root: Path | str | None = None,
                max_lines: int = 160, max_chars: int = 24000) -> dict[str, Any]:
    """Return an exact bounded source span, reporting missing packaged docs."""
    if isinstance(max_lines, bool) or not isinstance(max_lines, int) or not 1 <= max_lines <= 2000:
        raise ValueError("max_lines must be an integer between 1 and 2000")
    if isinstance(max_chars, bool) or not isinstance(max_chars, int) or not 1 <= max_chars <= 200000:
        raise ValueError("max_chars must be an integer between 1 and 200000")
    root = Path(root) if root is not None else ROOT
    path = _safe_path(root, source["path"])
    result: dict[str, Any] = {"source": dict(source), "available": path.is_file()}
    if not path.is_file():
        result["reason"] = "Source not present in this checkout/distribution; documentation is not bundled in the wheel."
        return result
    kind, selector = source.get("kind", "file"), source.get("selector", "")
    if kind == "jsonl":
        entry = next((e for e in _entries(root) if e["path"] == source["path"]), None)
        if entry is None:
            raise ValueError("JSONL source selectors require a manifest-listed entry")
        pulled = pull_entry(entry["entry_id"], field=selector, root=root, max_chars=max_chars)
        rendered = pulled["content"].splitlines()
        content = "\n".join(rendered[:max_lines])
        result.update({"entry_id": entry["entry_id"], "field": selector,
                       "rendering": "pretty_json", "rendered_lines": min(len(rendered), max_lines),
                       "truncated": pulled["truncated"] or len(rendered) > max_lines, "content": content})
        return result
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if kind == "markdown" and selector:
        start, end = _markdown_range(lines, selector)
    elif kind == "python" and selector:
        start, end = _python_range(text, selector)
    elif kind == "file":
        start, end = 0, len(lines)
    else:
        raise ValueError(f"Unsupported source kind or missing selector: {kind}")
    bounded_end = min(end, start + max_lines)
    content = "\n".join(lines[start:bounded_end])
    truncated = bounded_end < end or len(content) > max_chars
    content = content[:max_chars]
    result.update({"start_line": start + 1, "end_line": start + 1 + content.count("\n"),
                   "source_end_line": end, "truncated": truncated, "content": content})
    return result


def pull_entry(entry_id: str, *, field: str = "", root: Path | str | None = None,
               max_chars: int = 24000) -> dict[str, Any]:
    """Retrieve a manifest-listed JSONL entry or a JSON Pointer field (RFC 6901)."""
    if isinstance(max_chars, bool) or not isinstance(max_chars, int) or not 1 <= max_chars <= 200000:
        raise ValueError("max_chars must be an integer between 1 and 200000")
    root = Path(root) if root is not None else ROOT
    found = next((e for e in _entries(root) if e["entry_id"] == entry_id.upper()), None)
    if found is None:
        raise ValueError(f"Entry is not manifest-listed: {entry_id}")
    path = _safe_path(root, found["path"])
    if not path.is_file():
        return {"entry_id": entry_id.upper(), "path": found["path"], "available": False}
    records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    value: Any = records[0] if len(records) == 1 else records
    if field:
        if not field.startswith("/"):
            raise ValueError("field must be an RFC 6901 JSON Pointer beginning with '/'")
        for segment in field[1:].split("/"):
            if re.search(r"~(?![01])", segment):
                raise ValueError("Invalid JSON Pointer escape")
            key = segment.replace("~1", "/").replace("~0", "~")
            try:
                if isinstance(value, list):
                    if not re.fullmatch(r"0|[1-9][0-9]*", key):
                        raise ValueError("Invalid JSON Pointer array index")
                    value = value[int(key)]
                elif isinstance(value, dict):
                    value = value[key]
                else:
                    raise ValueError("JSON Pointer traverses a scalar")
            except (KeyError, IndexError) as exc:
                raise ValueError(f"JSON Pointer not found: {field}") from exc
    content = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)
    return {"entry_id": entry_id.upper(), "path": found["path"], "field": field,
            "available": True, "truncated": len(content) > max_chars, "content": content[:max_chars]}


def validate_catalog(root: Path | str | None = None) -> list[str]:
    """Check organization, connection targets and declared source selectors."""
    root = Path(root) if root is not None else ROOT
    catalog = build_catalog(root)
    errors = []
    names = {d["domain"] for d in catalog["domains"]}
    family_names = [d for members in DOMAIN_FAMILIES.values() for d in members]
    for domain, count in Counter(family_names).items():
        if count != 1:
            errors.append(f"Domain appears in {count} families: {domain}")
    if set(family_names) != names:
        errors.append(f"Family/template mismatch: {sorted(set(family_names) ^ names)}")
    for item in catalog["connectors"]:
        for domain in set(item["applicability"]) | set(item.get("target_domains", [])):
            if domain not in names:
                errors.append(f"Unknown domain {domain} in {item['id']}")
        for gate in item["gates"]:
            if gate not in GATES:
                errors.append(f"Unknown gate {gate} in {item['id']}")
    scope_constants = _literal_constants(root / "expansion/consciousness/consent_acquisition.py",
                                         ("CONSENT_RENEWAL_DOMAINS", "ACQUISITION_DOMAINS"))
    for constant, contexts in (("CONSENT_RENEWAL_DOMAINS", CONSENT_CONTEXTS),
                               ("ACQUISITION_DOMAINS", ACQUISITION_CONTEXTS)):
        if set(scope_constants.get(constant, ())) != set(contexts):
            errors.append(f"Applicability notes differ from {constant}")
    sources = [g["source"] for g in catalog["gates"]]
    sources += [s for c in catalog["connectors"] for s in c["sources"]]
    for source in sources:
        try:
            result = pull_source(source, root=root, max_lines=1, max_chars=1)
            # Optional documentation may be absent in wheels. Packaged code and
            # template references must always resolve; an existing bad heading
            # still raises and is reported below.
            if not result["available"] and (not source["path"].startswith("docs/") or (root / "docs").is_dir()):
                errors.append(f"Missing source: {source['path']}")
        except (ValueError, OSError, SyntaxError) as exc:
            errors.append(f"{source['path']} ({source['selector']}): {exc}")
    for entry in catalog["entries"]:
        if not entry["available"]:
            errors.append(f"Missing entry: {entry['entry_id']}")
        if entry["home_domain"] not in names:
            errors.append(f"Unresolved home domain: {entry['entry_id']}")
    return sorted(set(errors))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("domain", "family", "gate", "connector", "entry", "part"):
        parser.add_argument("--" + option)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--check", action="store_true", help="Validate inventory, connection targets and sources")
    parser.add_argument("--source", help="Relative source path to extract")
    parser.add_argument("--section", help="Markdown heading or unambiguous heading prefix")
    parser.add_argument("--symbol", help="Python function or class name (nested names use dots)")
    parser.add_argument("--field", help="Pull --entry field using a JSON Pointer, e.g. /analysis/claims")
    parser.add_argument("--max-lines", type=int, default=160)
    parser.add_argument("--max-chars", type=int, default=24000)
    args = parser.parse_args(argv)
    try:
        if args.check:
            errors = validate_catalog(args.root)
            print(json.dumps({"passed": not errors, "errors": errors}, indent=2))
            return 1 if errors else 0
        if args.section and args.symbol:
            parser.error("--section and --symbol cannot be combined")
        if (args.section or args.symbol) and not args.source:
            parser.error("--section and --symbol require --source")
        if args.field is not None:
            if not args.entry or args.source:
                parser.error("--field requires --entry and cannot be combined with --source")
            result = pull_entry(args.entry, field=args.field, root=args.root, max_chars=args.max_chars)
        elif args.source:
            result = pull_source(_source(args.source, "markdown" if args.section else "python" if args.symbol else "file",
                                         args.section or args.symbol or ""), root=args.root,
                                 max_lines=args.max_lines, max_chars=args.max_chars)
        else:
            result = query_catalog(root=args.root, **{key: getattr(args, key)
                for key in ("domain", "family", "gate", "connector", "entry", "part")})
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
