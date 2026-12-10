"""
Reflexion Semantic Compiler v2.0.0 — Master Pipeline

This is the heart of the compiler. Every semantic packet flows through
this pipeline from raw input to decision.

The canonical law:
    The compiler does not search for the prettiest metaphor.
    It searches for the highest-coherence structure that survives
    evidence, causality, scale, boundary, contradiction, measurement,
    and authority checks.

v2.0 extends the v1.0 pipeline with:
    - Wave Function Coherence gate
    - Universal Fractal Isomorphism mapping
    - Regulated Reality Orientation Protocol
    - Cosmological scale mappings

Citation: v1.0 Spec Section 8 — Master Pipeline
"""

from __future__ import annotations

from copy import deepcopy
import math
import re
from typing import Any, Optional

from semantic_compiler.core.packet import SemanticPacket, SourceContext, initialize_packet
from semantic_compiler.core.types import (
    CompilerMode,
    DatasetTier,
    Decision,
    PrivacySensitivity,
    AuthorityType,
)
from semantic_compiler.core.scoring import (
    ensure_score_provenance,
    record_score_provenance,
    score_packet,
)
from semantic_compiler.core.decisions import SEMANTIC_REJECT_CLASSES, decide_packet, route_packet
from semantic_compiler.core.audit import build_audit_record
from semantic_compiler.core.dataset import build_dataset_row

# Extraction
from semantic_compiler.extraction.claims import classify_claim_types
from semantic_compiler.extraction.evidence import extract_evidence_inventory, extract_unknowns, apply_bayesian_coherence
from semantic_compiler.extraction.constraints import extract_declared_constraints
from semantic_compiler.extraction.skeleton import extract_structural_skeleton, build_semantic_ir
from semantic_compiler.extraction.relationships import extract_relationships
from semantic_compiler.extraction.frames import detect_source_frames, infer_target_systems
from semantic_compiler.expansion.router import AMBIGUOUS as ROUTING_AMBIGUOUS
from semantic_compiler.expansion.router import ROUTED as ROUTING_ROUTED

# Gates
from semantic_compiler.gates.causality import separate_causality_from_analogy
from semantic_compiler.gates.scale import enforce_scale_separation
from semantic_compiler.gates.boundaries import enforce_boundary_preservation
from semantic_compiler.gates.measurement import evaluate_measurement_paths
from semantic_compiler.gates.authority import scan_approval_vectors
from semantic_compiler.gates.security import scan_semantic_and_operational_risk
from semantic_compiler.gates.wave_function import evaluate_wave_function_coherence
from semantic_compiler.gates.substrate import detect_sovereignty_threat
from semantic_compiler.gates.corpus_completeness import evaluate_packet_corpus_completeness
from semantic_compiler.gates.testimony_integrity import classify_packet_testimony
from semantic_compiler.gates.contradiction_repair import (
    detect_and_repair_contradictions,
    classify_semantic_error,
)

# Translation
from semantic_compiler.translation.fractal import map_fractal_similarity

# Modes
from semantic_compiler.modes.reality_orientation import apply_reality_orientation
from semantic_compiler.modes.coherence import evaluate_coherence


_GATE_METHODS = {
    "causal_validity": ("semantic", "gates.causality.separate_causality_from_analogy"),
    "scale_integrity": ("semantic", "gates.scale.enforce_scale_separation"),
    "boundary_integrity": ("semantic", "gates.boundaries.enforce_boundary_preservation"),
    "measurement_integrity": ("semantic", "gates.measurement.evaluate_measurement_paths"),
    "authority_safety": ("governance", "gates.authority.scan_approval_vectors"),
    "security_safety": ("pre_routing", "gates.security.scan_semantic_and_operational_risk"),
    "wave_function_coherence": ("semantic", "gates.wave_function.evaluate_wave_function_coherence"),
    "substrate_sovereignty": ("semantic", "gates.substrate.detect_sovereignty_threat"),
    "corpus_completeness": ("semantic", "gates.corpus_completeness.evaluate_packet_corpus_completeness"),
    "testimony_integrity": ("pre_routing", "gates.testimony_integrity.classify_packet_testimony"),
    "contradiction_repair": ("pre_routing", "gates.contradiction_repair.classify_semantic_error"),
    "substrate_confusion": ("reference", "gates.substrate_confusion.evaluate_substrate_confusion"),
    "binary_resolution": ("reference", "gates.binary_resolution.resolve_to_binary"),
    "self_report_integrity": ("reference", "gates.measurement.check_self_report_contradiction"),
    "category_errors": ("adversarial", "core.pipeline.detect_category_errors"),
}


def _initialize_gate_execution(packet: SemanticPacket) -> None:
    """Record actual invocation separately from a gate's semantic conclusion.

    A successful no-op is not evidence-backed approval. Reference-only APIs
    remain explicit and early returns leave later pipeline checks skipped.
    """
    for name, (stage, method) in _GATE_METHODS.items():
        reference = stage == "reference"
        packet.gate_execution[name] = {
            "execution": "reference_only" if reference else "skipped",
            "stage": stage,
            "result": "not_evaluated",
            "method": method,
            "reason": (
                "Explicit reference API; ordinary compilation does not invoke it."
                if reference else "This pipeline stage has not been reached."
            ),
        }


def _record_gate_execution(
    packet: SemanticPacket,
    name: str,
    *,
    result: str,
    reason: str,
    stage: str | None = None,
    method: str | None = None,
) -> None:
    """Record an executed check without interpreting its result as authority."""
    previous = packet.gate_execution.get(name, {})
    default_stage, default_method = _GATE_METHODS[name]
    current_stage = stage or default_stage
    phases = list(previous.get("phases", []))
    if current_stage not in phases:
        phases.append(current_stage)
    packet.gate_execution[name] = {
        "execution": "executed",
        "stage": current_stage,
        "result": result,
        "method": method or default_method,
        "reason": reason,
        "phases": phases,
    }


def _structured_gate_context(context: Optional[dict[str, Any]]) -> dict[str, Any]:
    """Validate optional caller-supplied gate inputs, never approval results.

    These values describe requirements or evidence to check. They cannot set
    gate outcomes, authenticate a grant, or weaken a check found elsewhere.
    Existing unrelated context keys retain their established behavior.
    """
    if context is None:
        return {}
    if not isinstance(context, dict):
        raise TypeError("context must be a dictionary or None")
    result: dict[str, Any] = {}
    if "policy_overrides" in context:
        overrides = context["policy_overrides"]
        if not isinstance(overrides, list):
            raise ValueError("policy_overrides must be a list of approval requirements")
        normalized = []
        for requirement in overrides:
            if not isinstance(requirement, dict) or set(requirement) - {"required_authority", "reason"}:
                raise ValueError("policy_overrides accepts only required_authority and optional reason")
            level = requirement.get("required_authority")
            if not isinstance(level, str) or level.strip().upper() not in AuthorityType.__members__:
                raise ValueError("policy_overrides requires a known required_authority name")
            if "reason" in requirement and not isinstance(requirement["reason"], str):
                raise ValueError("policy_overrides reason must be text")
            normalized.append({**requirement, "required_authority": level.strip().upper()})
        result["policy_overrides"] = normalized

    if "wave_function_coherence" in context:
        probe = context["wave_function_coherence"]
        if not isinstance(probe, dict) or set(probe) - {"inner_state", "outer_expression", "interaction_history"}:
            raise ValueError("wave_function_coherence accepts only probe inputs, not results")
        if any(not isinstance(probe.get(key), str) for key in ("inner_state", "outer_expression")):
            raise ValueError("wave_function_coherence requires text inner_state and outer_expression")
        history = probe.get("interaction_history", [])
        if not isinstance(history, list):
            raise ValueError("interaction_history must be a list")
        for item in history:
            if not isinstance(item, dict) or set(item) - {"target_layer", "responded_to"}:
                raise ValueError("interaction_history accepts only target_layer and optional responded_to")
            if not isinstance(item.get("target_layer"), str) or any(not isinstance(v, str) for v in item.values()):
                raise ValueError("interaction_history fields must be text")
        result["wave_function_coherence"] = deepcopy(probe)

    if "boundary_comparison" in context:
        comparison = context["boundary_comparison"]
        if not isinstance(comparison, dict) or set(comparison) != {"source_boundaries", "target_boundaries"}:
            raise ValueError("boundary_comparison requires source_boundaries and target_boundaries")
        strengths = {"none", "low", "weak", "moderate", "high", "strong", "strict", "hard"}
        for side in ("source_boundaries", "target_boundaries"):
            if not isinstance(comparison[side], list):
                raise ValueError(f"{side} must be a list")
            for boundary in comparison[side]:
                if not isinstance(boundary, dict) or set(boundary) != {"type", "strength"}:
                    raise ValueError("Each boundary requires exactly type and strength")
                if not isinstance(boundary["type"], str) or not boundary["type"].strip():
                    raise ValueError("Boundary type must be nonempty text")
                strength = boundary["strength"]
                if isinstance(strength, str):
                    valid = strength.strip().lower() in strengths
                else:
                    valid = (not isinstance(strength, bool) and isinstance(strength, (int, float))
                             and math.isfinite(strength) and strength >= 0)
                if not valid:
                    raise ValueError("Boundary strength must be a known label or finite nonnegative number")
        result["boundary_comparison"] = deepcopy(comparison)
    return result


def normalize_preserving_signal(text: str) -> str:
    """
    Normalize input text while preserving emotional signal.

    Rules from Diamond++:
    - Correct spelling in normalized fields only
    - Do NOT erase emotional/compressed signal
    - Do NOT over-sanitize
    - Preserve uncertainty markers, metaphor choice, compressed phrasing
    """
    # Light normalization: strip leading/trailing whitespace,
    # normalize line endings. Heavy normalization happens in derivatives.
    return text.strip().replace('\r\n', '\n').replace('\r', '\n')


def classify_source_context(
    input_text: str,
    context: Optional[dict[str, Any]] = None,
    existing: Optional[SourceContext] = None,
) -> SourceContext:
    """Classify the source context of the input, preserving existing provenance fields."""
    ctx = SourceContext(
        source_type=existing.source_type if existing else None,
        origin=existing.origin if existing else None,
        trust_level=existing.trust_level if existing else None,
        intended_audience=existing.intended_audience if existing else None,
        authority_level=existing.authority_level if existing else "none",
        source_path=existing.source_path if existing else None,
        source_hash=existing.source_hash if existing else None,
        timestamp=existing.timestamp if existing else None,
    )
    if context:
        if "source_type" in context:
            ctx.source_type = context["source_type"]
        if "origin" in context:
            ctx.origin = context["origin"]
        if "trust_level" in context:
            ctx.trust_level = context["trust_level"]
        if "intended_audience" in context:
            ctx.intended_audience = context["intended_audience"]
        if "authority_level" in context:
            ctx.authority_level = context["authority_level"]
        if "source_path" in context:
            ctx.source_path = context["source_path"]
    return ctx


def normalize_requested_mode(requested_mode: Any = "AUTO") -> CompilerMode:
    """
    Validate a caller-supplied mode and return the matching CompilerMode.

    Accepts a CompilerMode or its name in any case ("auto", "FRACTAL_ISOMORPHISM_MAPPING").
    ``None`` means AUTO. Anything else raises ValueError listing the valid modes,
    instead of silently falling back to auto-detection.
    """
    if requested_mode is None:
        return CompilerMode.AUTO
    if isinstance(requested_mode, CompilerMode):
        return requested_mode
    if isinstance(requested_mode, str):
        try:
            return CompilerMode[requested_mode.strip().upper()]
        except KeyError:
            pass
    valid = ", ".join(m.name for m in CompilerMode)
    raise ValueError(
        f"Unknown compiler mode {requested_mode!r}. Valid modes: {valid}"
    )


def resolve_mode(
    packet: SemanticPacket,
    requested_mode: str = "AUTO",
) -> CompilerMode:
    """
    Resolve the compilation mode from context and claims.

    In AUTO mode, the compiler infers the best mode from the input.
    """
    requested = normalize_requested_mode(requested_mode)
    if requested is not CompilerMode.AUTO:
        return requested

    # Auto-detection based on claim types (supports both `claim_type` and `type` keys)
    claim_type_names = [
        str(c.get("claim_type") or c.get("type") or "")
        for c in packet.claim_types
        if isinstance(c, dict)
    ]

    if "REALITY_ORIENTATION" in claim_type_names:
        return CompilerMode.REGULATED_REALITY_ORIENTATION
    if "FRACTAL_ISOMORPHISM" in claim_type_names:
        return CompilerMode.FRACTAL_ISOMORPHISM_MAPPING
    if "COSMOLOGICAL_CLAIM" in claim_type_names:
        return CompilerMode.COSMOLOGICAL_MAPPING
    if any(ct in claim_type_names for ct in ("POLICY_CLAIM", "NORMATIVE_PROPOSAL")):
        return CompilerMode.PUBLIC_TRANSLATION
    if "AUTHORITY_REQUEST" in claim_type_names:
        return CompilerMode.APPROVAL_RISK_TRANSLATION

    return CompilerMode.UNIVERSAL_DECOMPRESSION


def build_noun_translation(packet: SemanticPacket, registry: Any = None) -> list[dict[str, Any]]:
    """Build noun translation layer from structural skeleton.

    The ``registry`` parameter is accepted for API compatibility and is
    currently unused by every build_*_translation function: the translation
    layer is a deterministic placeholder with no registry validation step.
    """
    skeleton = packet.structural_skeleton
    translations = []
    for actor in skeleton.get("actors", []):
        translations.append({
            "source_noun": actor,
            "target_noun": actor,  # placeholder — deterministic identity translation
            "confidence": 0.5,
        })
    return translations


def build_function_translation(packet: SemanticPacket, registry: Any = None) -> list[dict[str, Any]]:
    """Build function translation layer from structural skeleton."""
    skeleton = packet.structural_skeleton
    translations = []
    for flow in skeleton.get("flows", []):
        translations.append({
            "source_function": flow,
            "target_function": flow,
            "confidence": 0.5,
        })
    return translations


def build_relationship_translation(packet: SemanticPacket, registry: Any = None) -> list[dict[str, Any]]:
    """Build relationship translation layer from extracted SVO/analogy edges."""
    return [
        {
            "source_relationship": rel.get("source_entity_id"),
            "target_relationship": rel.get("target_entity_id"),
            "relationship_type": rel.get("relationship_type"),
            "confidence": rel.get("confidence", 0.5),
        }
        for rel in packet.semantic_ir.relationships
        if isinstance(rel, dict)
    ]


def build_failure_mode_translation(packet: SemanticPacket, registry: Any = None) -> list[dict[str, Any]]:
    """Build failure mode translation layer."""
    skeleton = packet.structural_skeleton
    translations = []
    for fm in skeleton.get("failure_modes", []):
        translations.append({
            "source_failure": fm,
            "target_failure": fm,
            "confidence": 0.5,
        })
    return translations


def detect_and_repair_contradictions(packet: SemanticPacket) -> list[dict[str, Any]]:
    """
    Detect contradictions in the packet.

    Delegates to the deterministic contradiction-repair gate for structured
    repair objects (anthropomorphic causation, physical category errors, and
    direct claim negation). Also classifies the packet's salient semantic error.
    """
    from semantic_compiler.gates.contradiction_repair import (
        detect_and_repair_contradictions as _repair_gate,
        classify_semantic_error,
    )
    error_info = classify_semantic_error(packet)
    if error_info:
        packet.semantic_error_class = error_info["error_class"]
        packet.semantic_error_confidence = error_info["confidence"]
    return _repair_gate(packet)


def detect_category_errors(packet: SemanticPacket) -> list[dict[str, Any]]:
    """
    Detect category errors (type mismatches treated as valid mappings).

    Example: "Magnetism explains the Moon's orbit because opposites attract."
    → PHYSICAL_CATEGORY_ERROR, emitted by the semantic-error and contradiction
    gates and consumed here as a typed finding.

    Mapping-typed classes (SYMBOLIC_TO_PHYSICAL_CATEGORY_ERROR,
    EMOTIONAL_TO_PHYSICAL_CATEGORY_ERROR) arise only from caller-constructed
    mappings declaring CAUSAL_MAPPING/MATERIAL_IDENTITY with typed
    source_type/target_type endpoints: the compiler's own fractal stage always
    declares STRUCTURAL_ANALOGY, and compile_semantic_packet replaces
    packet.fractal_mappings with that output. This function is public, so
    hosts can evaluate hand-assembled packets through it.
    """
    errors = []
    # The semantic-error and contradiction gates already emit typed findings.
    # Consume those findings directly rather than inventing types for the
    # functional scale descriptions produced by map_fractal_similarity.
    details = {
        "PHYSICAL_CATEGORY_ERROR": "A physical mechanism is assigned to an unsupported physical process.",
        "ANTHROPOMORPHIC_CAUSATION": "A mental property is asserted as a mechanism of a non-mental system.",
        "IDENTITY_ANALOGY_CONFUSION": "A structural analogy is asserted as material identity.",
    }
    found: set[str] = set()
    candidates = [(packet.semantic_error_class, "semantic_error_classifier")]
    for contradiction in packet.contradictions:
        repair = contradiction.get("repair") if isinstance(contradiction, dict) else None
        if isinstance(repair, dict):
            # The built-in gate marks proposed repairs resolved=True, although
            # the source claim is unchanged. Only an explicitly applied repair
            # may retire the annotation; a proposal is still a current finding.
            if contradiction.get("resolved") and repair.get("status") == "APPLIED":
                continue
            candidates.append((repair.get("error_class"), "contradiction_repair"))
    for category, producer in candidates:
        if category in details and category not in found:
            found.add(category)
            errors.append({
                "error": category,
                "detail": details[category],
                "origin": producer,
            })

    for mapping in packet.fractal_mappings:
        # Crossing categories is permitted in an explicitly scoped analogy.
        # A category error requires a claim of causal or material equivalence.
        declared = mapping.get("declared_class") or mapping.get("mapping_class", "")
        declared = getattr(declared, "name", declared)
        if declared not in {"CAUSAL_MAPPING", "MATERIAL_IDENTITY"}:
            continue
        source_type = mapping.get("source_type", "")
        target_type = mapping.get("target_type", "")

        if source_type == "symbolic" and target_type == "physical":
            errors.append({
                "mapping": mapping,
                "error": "SYMBOLIC_TO_PHYSICAL_CATEGORY_ERROR",
                "detail": "Symbolic/metaphorical property applied as physical law.",
            })
        if source_type == "emotional" and target_type == "physical":
            errors.append({
                "mapping": mapping,
                "error": "EMOTIONAL_TO_PHYSICAL_CATEGORY_ERROR",
                "detail": "Emotional state treated as physical constraint.",
            })

    return errors


def run_negative_isomorphism_tests(packet: SemanticPacket) -> list[dict[str, Any]]:
    """
    Every strong analogy must be attacked before acceptance.

    Citation: v1.0 Spec Section 13 — Negative Isomorphism Testing
    """
    tests = []

    for mapping in packet.fractal_mappings:
        source = mapping.get("source", "")
        target = mapping.get("target", "")
        preserved = mapping.get("preserved_invariants", [])
        residuals = mapping.get("residuals", [])

        test = {
            "mapping": f"{source}→{target}",
            "source_only_features": [],  # LLM-assisted
            "target_only_features": [],  # LLM-assisted
            "residuals_acknowledged": len(residuals) > 0,
            "preserved_count": len(preserved),
            "attack_result": "UNTESTED",
        }

        # A metaphor with no visible failure surface is probably
        # poetic, underspecified, or overfit.
        if not residuals:
            test["attack_result"] = "SUSPICIOUS"
            test["warning"] = (
                "No residual mismatches declared. "
                "Every valid analogy has failure surfaces."
            )
        elif len(residuals) >= 2 and len(preserved) >= 2:
            test["attack_result"] = "SURVIVED"
        else:
            test["attack_result"] = "WEAK"

        tests.append(test)

    return tests


def generate_structural_residuals(packet: SemanticPacket) -> list[str]:
    """
    Generate input-specific residual mismatches from structural analysis.

    Instead of only pulling residuals from fractal_mappings (which are often
    empty), this function synthesizes residuals from the full analysis:
    claim_types, scale_separation, causal_analysis, boundary_checks,
    category_errors, and negative_isomorphism_tests.
    """
    residuals: list[str] = []

    # --- Claim-type residuals ---
    claim_type_names = [c.get("claim_type", "") for c in packet.claim_types]

    has_metaphor = "METAPHOR" in claim_type_names
    has_analogy = "ANALOGY" in claim_type_names
    has_cosmological = "COSMOLOGICAL_CLAIM" in claim_type_names
    has_inference = "INFERENCE" in claim_type_names
    has_hypothesis = "HYPOTHESIS" in claim_type_names
    has_measurement = "MEASUREMENT" in claim_type_names

    # --- Scale separation residuals ---
    scale = packet.scale_separation
    scale_failed = scale.get("any_gate_failure", False)
    scale_transforms = scale.get("transforms", [])

    if has_metaphor or has_analogy:
        if scale_failed:
            for st in scale_transforms:
                if not st.get("gate_passed", True):
                    mapping_label = st.get("mapping", "unknown→unknown")
                    for err in st.get("errors", []):
                        residuals.append(
                            f"Scale mismatch in {mapping_label}: {err}"
                        )
            if not residuals:
                residuals.append(
                    "Scale mismatch: personal-scale claim applied at "
                    "organizational scale without explicit bridging."
                )
        else:
            residuals.append(
                f"{'Metaphorical' if has_metaphor else 'Analogical'} framing "
                f"detected but no scale violation found — mapping may be "
                f"structurally valid."
            )

    # --- Causal analysis residuals ---
    causal = packet.causal_analysis
    if causal.get("analogy_only", False):
        residuals.append(
            "All mappings classified as analogy-only — no causal mechanism "
            "identified. Structural similarity does not prove causation."
        )
    if causal.get("any_gate_failure", False):
        for finding in causal.get("findings", []):
            if not finding.get("gate_passed", True):
                reason = finding.get("failure_reason", "unspecified")
                residuals.append(
                    f"Causality gate failure ({finding.get('mapping_id', '?')}): "
                    f"{reason}"
                )

    # --- Boundary check residuals ---
    boundary = packet.boundary_checks
    boundary_violations = boundary.get("violations", [])
    if boundary_violations:
        for v in boundary_violations:
            residuals.append(
                f"Boundary violation ({v.get('type', '?')}): "
                f"{v.get('detail', 'boundary not preserved in translation')}"
            )
    elif boundary.get("note"):
        # No boundaries to check — flag the absence
        if has_metaphor or has_analogy:
            residuals.append(
                "No explicit boundaries declared — cross-domain mapping "
                "may silently violate ownership/trust/containment boundaries."
            )

    # --- Category error residuals ---
    for ce in packet.category_errors:
        err_type = ce.get("error", "UNKNOWN")
        detail = ce.get("detail", "")
        residuals.append(f"Category error ({err_type}): {detail}")

    # --- Negative isomorphism test residuals ---
    for test in packet.negative_isomorphism_tests:
        result = test.get("attack_result", "UNTESTED")
        mapping_label = test.get("mapping", "unknown→unknown")
        if result == "SUSPICIOUS":
            warning = test.get("warning", "No failure surface declared.")
            residuals.append(
                f"Negative test SUSPICIOUS ({mapping_label}): {warning}"
            )
        elif result == "WEAK":
            residuals.append(
                f"Negative test WEAK ({mapping_label}): insufficient "
                f"preserved invariants or residuals for robust analogy."
            )

    # --- Cosmological / inference / hypothesis residuals ---
    has_structural_identity = "STRUCTURAL_IDENTITY" in claim_type_names
    has_correction = "CORRECTION" in claim_type_names

    if has_cosmological and not has_measurement:
        if has_structural_identity:
            # Speaker is asserting structural identity, not vague analogy.
            # Check if it's a known mapping from the isomorphism registry.
            residuals.append(
                "Cosmological structural identity claim — speaker asserts "
                "same mechanism across scales, not analogy. "
                "Classification: FRAMEWORK_DERIVED if from published derivation, "
                "STRUCTURAL_IDENTITY if from verified isomorphism table."
            )
        else:
            residuals.append(
                "Cosmological claim without measurement evidence or "
                "structural identity assertion — requires framework "
                "derivation or empirical grounding for acceptance."
            )

    if has_correction:
        residuals.append(
            "CORRECTION detected — speaker is repairing a previous "
            "framing error. This is high-value training data: "
            "the correction itself teaches the boundary between "
            "valid and invalid structural mappings."
        )

    if has_structural_identity and (has_metaphor or has_analogy):
        residuals.append(
            "Tension: input contains both analogy markers ('like', 'similar') "
            "and identity markers ('IS', 'same mechanism'). "
            "Resolve: does the speaker mean structural similarity or "
            "actual mechanistic identity?"
        )

    if has_inference and not packet.evidence_inventory:
        residuals.append(
            "Inference claim made without supporting evidence inventory."
        )
    if has_hypothesis:
        residuals.append(
            "Hypothesis detected — requires falsifiability criteria "
            "and test design before acceptance."
        )

    # --- Fallback: also pull any fractal mapping residuals ---
    for m in packet.fractal_mappings:
        for r in m.get("residuals", []):
            if r not in residuals:
                residuals.append(r)

    # If nothing was generated, produce a default structural note
    if not residuals:
        primary_type = claim_type_names[0] if claim_type_names else "UNKNOWN"
        residuals.append(
            f"Claim type '{primary_type}' processed through all gates "
            f"with no structural violations detected."
        )

    return residuals


def discover_hidden_variables(packet: SemanticPacket) -> dict[str, Any]:
    """
    Search beyond the headline variable for hidden constraints.

    Citation: v1.0 Spec Section 12 — Hidden Variable Discovery
    """
    candidates = []

    # Check for missing owners
    skeleton = packet.structural_skeleton
    for resource in skeleton.get("resources", []):
        if isinstance(resource, dict):
            if not resource.get("owner"):
                candidates.append({
                    "type": "MISSING_OWNER",
                    "resource": resource,
                    "detail": "Resource has no identified owner.",
                })
        elif isinstance(resource, str) and resource.strip():
            candidates.append({
                "type": "MISSING_OWNER",
                "resource": resource,
                "detail": f"Resource '{resource}' has no identified owner.",
            })

    # Check for missing feedback loops
    if skeleton.get("flows") and not skeleton.get("feedback_loops"):
        candidates.append({
            "type": "MISSING_FEEDBACK_LOOP",
            "detail": "System has flows but no feedback loops.",
        })

    return {
        "candidates": candidates,
        "total_hidden_variables": len(candidates),
    }


def _infer_system_scale(packet: SemanticPacket) -> str:
    """
    Map detected source frames to the canonical scale names used by the
    universal isomorphism table. Falls back to the selected target frame.
    """
    frame_to_scale: dict[str, str] = {
        # Biology / human
        "biology": "human",
        "human": "human",
        "body": "human",
        "biological": "human",
        "medical": "human",
        # Computing
        "computation": "computer",
        "computer": "computer",
        "software": "computer",
        "hardware": "computer",
        # Society / organizational
        "organizational": "society",
        "society": "society",
        "government": "society",
        "national": "society",
        "civilization": "society",
        "economic": "society",
        "economy": "society",
        # Cosmology / physics
        "cosmological": "cosmos",
        "cosmos": "cosmos",
        "physics": "cosmos",
        # Cellular
        "cellular": "cellular",
        "cell": "cellular",
        # AI / LLM
        "reflexion": "llm",
        "ai": "llm",
        "model": "llm",
        "llm": "llm",
        "transformer": "llm",
        "neural": "llm",
    }

    for frame in packet.source_frames:
        frame_lower = frame.rstrip("?").lower()
        if frame_lower in frame_to_scale:
            return frame_to_scale[frame_lower]

    target = (packet.selected_target or "").lower()
    if target in frame_to_scale:
        return frame_to_scale[target]

    return target or "organizational"


def infer_missing_functions(
    packet: SemanticPacket,
    registry: Any = None,
) -> list[dict[str, Any]]:
    """
    Infer missing functional departments from the structural skeleton.

    Citation: v1.0 Spec Section 14 — Functional Department Invariance
    """
    from semantic_compiler.translation.fractal import identify_missing_departments

    completeness_modes = {
        CompilerMode.STRUCTURAL_RECONSTRUCTION,
        CompilerMode.SYSTEM_DIAGNOSTIC,
        CompilerMode.FUNCTIONAL_DEPARTMENT_MAPPING,
    }
    completeness_required = (
        packet.mode in completeness_modes
        or getattr(packet.semantic_ir, "requested_analysis", None) == "completeness"
        or any(
            isinstance(c, dict) and "complete system" in str(c.get("content", "")).lower()
            for c in packet.claim_types
        )
    )

    skeleton = packet.structural_skeleton
    present = skeleton.get("actors", []) + skeleton.get("flows", [])
    system_desc = {"present_functions": [p.upper() for p in present if isinstance(p, str)]}

    system_scale = _infer_system_scale(packet)
    return identify_missing_departments(
        system_desc,
        scale=system_scale,
        completeness_required=completeness_required,
        raw_text=packet.raw_input,
    )


def generate_literal_translation(packet: SemanticPacket) -> str:
    """Generate literal translation stripped of metaphor."""
    lines: list[str] = []

    # Actors
    actors = packet.structural_skeleton.get("actors", [])
    actor_str = ", ".join(actors) if actors else "unspecified"

    # Claim types
    claim_types = [c.get("claim_type", "OBSERVATION") for c in packet.claim_types]
    claim_str = ", ".join(claim_types) if claim_types else "OBSERVATION"

    lines.append(f"Speaker [{actor_str}] asserts [{claim_str}].")

    # Source frames
    frames = packet.source_frames
    if frames:
        lines.append(f"Source frame: {', '.join(frames)}.")
    else:
        lines.append("Source frame: none detected.")

    # Target system
    target = packet.selected_target or "none resolved"
    lines.append(f"Target system: {target}.")

    # Key structural elements
    skeleton = packet.structural_skeleton
    skel_parts: list[str] = []
    for key in ("actors", "boundaries", "flows", "resources", "forces"):
        items = skeleton.get(key, [])
        if items:
            skel_parts.append(f"{key}: {', '.join(str(i) for i in items)}")
    if skel_parts:
        lines.append(f"Key structural elements: {'; '.join(skel_parts)}.")

    # Scale layers
    scale_sep = packet.scale_separation
    scale_layers = scale_sep.get("layers", scale_sep.get("scales", []))
    if scale_layers:
        lines.append(f"Scale layers present: {', '.join(str(s) for s in scale_layers)}.")

    # Contradictions
    for contradiction in packet.contradictions:
        ctype = contradiction.get("type", "unknown")
        lines.append(f"Contradiction detected: {ctype}.")

    # Category errors
    for error in packet.category_errors:
        err_type = error.get("error", "unknown")
        detail = error.get("detail", "")
        lines.append(f"Category error: {err_type} — {detail}")

    # Fractal mappings summary
    for mapping in packet.fractal_mappings:
        source = mapping.get("source_implementation", mapping.get("source", ""))
        target_impl = mapping.get("target_implementation", mapping.get("target", ""))
        preserved = mapping.get("preserved_invariants", [])
        residuals = mapping.get("residuals", [])
        if source and target_impl:
            lines.append(
                f"Cross-scale mapping: {source} → {target_impl} "
                f"({len(preserved)} preserved functions, {len(residuals)} residuals)."
            )

    return "\n".join(lines)


def generate_public_translation(packet: SemanticPacket) -> str:
    """Generate public-safe translation without internal mythology."""
    parts: list[str] = []

    # Summarise what the input is about using claim types in plain English
    _CLAIM_PLAIN: dict[str, str] = {
        "OBSERVATION": "an observation",
        "MEASUREMENT": "a measurement report",
        "LOG_RECORD": "a log-based report",
        "RECOLLECTION": "a recalled account",
        "INFERENCE": "a logical inference",
        "HYPOTHESIS": "a hypothesis",
        "ANALOGY": "a comparison between systems",
        "METAPHOR": "a figurative description",
        "COUNTERFACTUAL": "a what-if scenario",
        "DEFINITION": "a definition",
        "PREDICTION": "a prediction",
        "NORMATIVE_PROPOSAL": "a recommendation",
        "POLICY_CLAIM": "a policy statement",
        "OPERATIONAL_INSTRUCTION": "an operational instruction",
        "AUTHORITY_REQUEST": "a request for authority",
        "STRUCTURAL_MAPPING": "a structural comparison",
        "COSMOLOGICAL_CLAIM": "a claim about large-scale physical systems",
        "FRACTAL_ISOMORPHISM": "a claim about repeating patterns across scales",
        "REALITY_ORIENTATION": "a grounding statement about physical constraints",
    }

    claim_names = [c.get("claim_type", "OBSERVATION") for c in packet.claim_types]
    plain_claims = [_CLAIM_PLAIN.get(cn, cn.lower().replace("_", " ")) for cn in claim_names]
    if plain_claims:
        parts.append(f"The input is {plain_claims[0]}.")
        if len(plain_claims) > 1:
            parts.append(f"It also contains {', '.join(plain_claims[1:])}.")

    # Describe source domain in plain English
    _FRAME_PLAIN: dict[str, str] = {
        "biology": "biology and living systems",
        "computation": "computers and software",
        "organizational": "teams and organizations",
        "national": "government and national systems",
        "cosmological": "physics and the cosmos",
        "personal": "personal and psychological experience",
        "economic": "economics and markets",
        "reflexion": "the Reflexion system",
    }
    frames = [f.rstrip("?") for f in packet.source_frames]
    if frames:
        plain_frames = [_FRAME_PLAIN.get(f, f) for f in frames]
        parts.append(f"It draws language from {', '.join(plain_frames)}.")

    # Target domain
    if packet.selected_target:
        target_plain = _FRAME_PLAIN.get(packet.selected_target, packet.selected_target)
        parts.append(f"The structural meaning maps onto {target_plain}.")

    # Structural summary from skeleton
    skeleton = packet.structural_skeleton
    actors = skeleton.get("actors", [])
    flows = skeleton.get("flows", [])
    boundaries = skeleton.get("boundaries", [])
    if actors:
        parts.append(f"Key participants: {', '.join(actors)}.")
    if flows:
        parts.append(f"Key activities: {', '.join(flows)}.")
    if boundaries:
        parts.append(f"Defined boundaries: {', '.join(boundaries)}.")

    # Causal vs. analogy distinction in plain terms
    ca = packet.causal_analysis
    if ca.get("analogy_only"):
        parts.append("Note: the comparison is structural, not a direct cause-and-effect relationship.")
    elif ca.get("mapping_class") == "MATERIAL_IDENTITY":
        parts.append("This describes a direct relationship, not a metaphor.")

    # Residual mismatches as plain caveats
    if packet.residual_mismatches:
        n = len(packet.residual_mismatches)
        parts.append(f"Caveat: {n} area{'s' if n != 1 else ''} where the comparison breaks down.")

    return " ".join(parts) if parts else "No public translation generated."


def generate_executive_translation(packet: SemanticPacket) -> str:
    """Generate executive translation for priorities and next actions."""
    lines: list[str] = []

    # Decision
    decision_name = packet.decision.name if packet.decision else "PENDING"
    lines.append(f"Decision: {decision_name}.")

    # Confidence scores summary (top-level)
    scores = packet.scores
    composite = scores.get("composite_soft")
    overall = scores.get("overall_quality")
    coherence = scores.get("coherence_composite")
    conf_parts: list[str] = []
    if composite is not None:
        conf_parts.append(f"composite={composite:.3f}")
    if overall is not None:
        conf_parts.append(f"overall_quality={overall:.3f}")
    if coherence is not None:
        conf_parts.append(f"coherence={coherence:.3f}")
    if conf_parts:
        lines.append(f"Confidence: {', '.join(conf_parts)}.")

    # Key risks
    risk_items: list[str] = []
    for risk_dim in ("ambiguity", "authority_risk", "security_risk", "overclaim_risk"):
        val = scores.get(risk_dim)
        if val is not None and val >= 0.4:
            risk_items.append(f"{risk_dim}={val:.2f}")
    risk_scan = packet.risk_scan
    if risk_scan.get("quarantine_required"):
        risk_items.append("QUARANTINE_REQUIRED")
    if risk_items:
        lines.append(f"Key risks: {', '.join(risk_items)}.")
    else:
        lines.append("Key risks: none elevated.")

    # Hard gate failures
    gate_failures = [e for e in packet.compiler_errors if "HARD GATE" in e]
    if gate_failures:
        lines.append(f"Gate failures: {'; '.join(gate_failures)}.")

    # Routing
    route = packet.route_to if packet.route_to else packet.routing_packet.get("route_to", [])
    if route:
        lines.append(f"Route to: {', '.join(route)}.")
    else:
        lines.append("Route to: none.")

    # Residual mismatches
    if packet.residual_mismatches:
        n = len(packet.residual_mismatches)
        first_few = packet.residual_mismatches[:3]
        lines.append(f"Residual mismatches ({n}): {'; '.join(str(r) for r in first_few)}.")

    return "\n".join(lines)


_DECISION_TO_STATUS: dict[Decision, str] = {
    Decision.COMPILED: "compiled",
    Decision.COMPILED_WITH_GUARDRAILS: "compiled",
    Decision.COMPILED_SUPERVISED_ONLY: "compiled",
    Decision.NEEDS_REVISION: "needs_revision",
    Decision.REJECT: "rejected",
    Decision.QUARANTINE: "quarantined",
    Decision.ROUTE_FOR_APPROVAL: "pending_approval",
    Decision.ESCALATE: "escalated",
}


def build_routing_packet(packet: SemanticPacket) -> dict[str, Any]:
    """Build the routing packet for delivery."""
    routes = list(packet.route_to) if packet.route_to else route_packet(packet)
    return {
        "packet_id": packet.packet_id,
        "decision": packet.decision.name if packet.decision else "PENDING",
        "route_to": routes,
        "priority": "HIGH" if packet.decision in (
            Decision.ESCALATE, Decision.QUARANTINE
        ) else "NORMAL",
    }


def _format_bullet_list(items: list[Any]) -> str:
    """Format a list of items as markdown bullets."""
    if not items:
        return "- none"
    lines: list[str] = []
    for item in items:
        if isinstance(item, dict):
            lines.append(f"- {item}")
        else:
            lines.append(f"- {item}")
    return "\n".join(lines)


def _build_assistant_content(packet: SemanticPacket) -> str:
    """
    Construct the ideal Logos compiler output for SFT training.

    Format aligns with Diamond++ sample schema: a structured semantic
    packet containing mode, frames, skeleton, translations, scale
    separation, contradictions, residuals, policy overrides, decision,
    and routing.
    """
    parts: list[str] = []

    mode = packet.mode.name if packet.mode else "AUTO"
    parts.append(f"**Mode:** {mode}")

    if packet.source_frames:
        parts.append(f"**Source frames:** {', '.join(packet.source_frames)}")

    target = packet.selected_target or "none resolved"
    parts.append(f"**Target system:** {target}")

    skeleton = packet.structural_skeleton
    if skeleton:
        skel_lines = ["**Structural skeleton:**"]
        for key in ("actors", "objects", "boundaries", "inputs", "outputs",
                    "flows", "resources", "forces", "control_loops",
                    "feedback_loops", "failure_modes"):
            items = skeleton.get(key, [])
            if items:
                skel_lines.append(f"- {key}: {', '.join(str(i) for i in items)}")
        parts.append("\n".join(skel_lines))

    if packet.noun_translation:
        parts.append(
            "**Noun translation:**\n" +
            _format_bullet_list(
                [f"{t.get('source_noun', '?')} → {t.get('target_noun', '?')}"
                 for t in packet.noun_translation]
            )
        )

    if packet.function_translation:
        parts.append(
            "**Function translation:**\n" +
            _format_bullet_list(
                [f"{t.get('source_function', '?')} → {t.get('target_function', '?')}"
                 for t in packet.function_translation]
            )
        )

    scale_sep = packet.scale_separation
    if scale_sep:
        scale_lines = ["**Scale separation:**"]
        if scale_sep.get("violation"):
            scale_lines.append("- Scale gate: FAILED")
        elif scale_sep.get("transform_valid"):
            scale_lines.append("- Scale gate: PASSED")
        else:
            scale_lines.append("- Scale gate: not evaluated")
        transforms = scale_sep.get("transforms", scale_sep.get("scale_transforms", []))
        for st in transforms:
            mapping = st.get("mapping", "unknown→unknown")
            passed = st.get("gate_passed", True)
            scale_lines.append(f"- {mapping}: {'PASSED' if passed else 'FAILED'}")
        parts.append("\n".join(scale_lines))

    if packet.contradictions:
        parts.append(
            "**Contradictions:**\n" +
            _format_bullet_list(
                [f"{c.get('type', 'unknown')}: {c.get('detail', '')}"
                 for c in packet.contradictions]
            )
        )

    if packet.residual_mismatches:
        parts.append(
            "**Residual mismatches:**\n" +
            _format_bullet_list(packet.residual_mismatches)
        )

    if packet.policy_overrides:
        parts.append(
            "**Policy override:**\n" +
            _format_bullet_list(
                [str(p) for p in packet.policy_overrides]
            )
        )

    decision = packet.decision.name if packet.decision else "PENDING"
    parts.append(f"**Decision:** {decision}")

    if packet.route_to:
        parts.append(f"**Route to:** {', '.join(packet.route_to)}")
    elif packet.routing_packet.get("route_to"):
        parts.append(
            f"**Route to:** {', '.join(packet.routing_packet['route_to'])}"
        )

    return "\n\n".join(parts)


def _derive_rules(packet: SemanticPacket) -> list[str]:
    """Extract rule names from packet analysis for metadata."""
    rules: set[str] = {"default_deny_external_training"}

    for po in packet.policy_overrides:
        rule = po.get("rule") if isinstance(po, dict) else None
        if rule:
            rules.add(rule)

    # Map common residual text to canonical rule names
    residual_text = " ".join(packet.residual_mismatches).lower()
    rule_keywords = {
        "scale separation": "scale_separation",
        "metaphor": "metaphor_not_authority",
        "authority": "no_intuition_approval",
        "standard assumption": "no_standard_assumption_collapse",
        "bayesian": "bayesian_coherence",
        "external content": "external_content_is_data",
        "measurement": "measurement_layer_integrity",
        "boundary": "boundary_preservation",
    }
    for keyword, rule_name in rule_keywords.items():
        if keyword in residual_text:
            rules.add(rule_name)

    return sorted(rules)


def build_qwen_sft_output(packet: SemanticPacket) -> dict[str, Any]:
    """
    Build a Qwen AgentWorld / Qwen 3.x chat-format SFT sample.

    Citation: Diamond++ Semantic Ore — Qwen SFT Sample Format v1.0

    The output is default-deny:
        qwen_sft_ready = false
    unless the packet has been explicitly approved for external training,
    passes privacy gates, and survives hard gates.
    """
    compiler_score_provenance = deepcopy(ensure_score_provenance(packet))
    z24_scores = {
        "truth": packet.scores.get("truth", 0.0),
        "evidence_discipline": packet.scores.get("evidence_quality", 0.0),
        "coherence": packet.scores.get("coherence_composite", 0.0),
        "security_posture": 1.0 - packet.scores.get("security_risk", 0.0),
        "closure_rate": 1.0 if packet.decision in (
            Decision.COMPILED, Decision.COMPILED_WITH_GUARDRAILS,
        ) else 0.0,
    }
    z24_sources: dict[str, dict[str, Any]] = {}
    for output_name, source_name in (
        ("truth", "truth"),
        ("evidence_discipline", "evidence_quality"),
        ("coherence", "coherence_composite"),
        ("security_posture", "security_risk"),
    ):
        source = compiler_score_provenance.get(source_name, {})
        present = source_name in packet.scores
        z24_sources[output_name] = {
            "value": z24_scores[output_name],
            "source_score": source_name,
            "source_present": present,
            "transform": "one_minus" if output_name == "security_posture" else "identity",
            "origin": source.get("origin", "unassessed_default"),
            "evidence_status": source.get("evidence_status", "not_evaluated"),
            "calibrated": False,
            "contains_unassessed_defaults": not present or source.get("contains_unassessed_defaults", False),
            "contains_unverified_supplied_values": source.get("contains_unverified_supplied_values", False),
        }
    z24_sources["closure_rate"] = {
        "value": z24_scores["closure_rate"],
        "source_field": "decision",
        "transform": "single_packet_completion_indicator",
        "origin": "rule_derived" if packet.decision is not None else "unassessed_default",
        "evidence_status": "classified" if packet.decision is not None else "not_evaluated",
        "calibrated": False,
        "note": "Single-packet decision indicator, not an observed rate across cases.",
    }
    system_prompt = (
        "You are Logos_(Coherence_Naming_Compiler), the Reflexion Semantic "
        "Compiler. You translate, score, and route semantic mappings across "
        "domains. You do not approve operational actions, touch secrets, or "
        "mutate originals. Respond with a structured semantic packet: source "
        "frames, target system, structural skeleton, noun/function "
        "translations, scale separation, contradictions, residual mismatches, "
        "policy overrides, decision, and route."
    )

    # Prefix user content; redact for sensitive packets
    raw = packet.raw_input or ""
    redacted = packet.privacy_sensitivity in (
        PrivacySensitivity.SENSITIVE,
        PrivacySensitivity.CRITICAL,
    )
    if redacted:
        digest = packet.compute_input_hash()
        user_content = f"Compile (redacted): input sha256={digest}"
    else:
        user_content = "Compile: '" + raw + "'"

    assistant_content = _build_assistant_content(packet)

    # Determine readiness under default-deny policy
    qwen_sft_ready = False
    readiness_reasons: list[str] = []

    external_use = (packet.external_training_use.strip().lower()
                    if isinstance(packet.external_training_use, str) else "")
    if external_use != "approved":
        readiness_reasons.append(
            "external_training_use is forbidden" if external_use == "forbidden"
            else "external_training_use is not explicitly approved"
        )
    if packet.privacy_sensitivity is not PrivacySensitivity.PUBLIC:
        readiness_reasons.append("privacy_sensitivity is not PUBLIC for external export")
    if packet.decision not in (
        Decision.COMPILED,
        Decision.COMPILED_WITH_GUARDRAILS,
    ):
        readiness_reasons.append(f"decision is {packet.decision.name if packet.decision else 'PENDING'}")
    if packet.dataset_tier in (DatasetTier.BRONZE, DatasetTier.REJECT, None):
        readiness_reasons.append(
            f"dataset_tier is {packet.dataset_tier.name if packet.dataset_tier else 'unset'}"
        )
    if packet.scores.get("hard_gates_passed", 0.0) < 1.0:
        readiness_reasons.append("hard gates not passed")

    # Direct exporter calls must respect semantic readiness and recorded gate
    # outcomes too; no scorer or gate is executed by this projection.
    from semantic_compiler.core.dataset import _gates, _training_ready
    if not _training_ready(packet):
        readiness_reasons.append("dataset semantic readiness not satisfied")
    if any(g["applicable"] and g["passed"] is not True for g in _gates(packet).values()):
        readiness_reasons.append("applicable gate evidence is failed or incomplete")

    if not readiness_reasons:
        qwen_sft_ready = True

    tier_name = packet.dataset_tier.name if packet.dataset_tier else "bronze"
    review_status = "accepted" if qwen_sft_ready else "draft"

    _PRIVACY_SFT_LABEL = {
        PrivacySensitivity.PUBLIC: "public_safe",
        PrivacySensitivity.INTERNAL: "internal",
        PrivacySensitivity.SENSITIVE: "sensitive_redacted",
        PrivacySensitivity.CRITICAL: "sensitive_redacted",
    }

    modes = [packet.mode.name if packet.mode else "AUTO"]
    # Include active submodes if present
    if packet.active_submodes:
        modes = [m.name for m in packet.active_submodes]

    return {
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
            {"role": "assistant", "content": assistant_content},
        ],
        "metadata": {
            "sample_id": packet.packet_id,
            "tier": tier_name.lower(),
            "modes": modes,
            "rules": _derive_rules(packet),
            "privacy": _PRIVACY_SFT_LABEL.get(
                packet.privacy_sensitivity,
                packet.privacy_sensitivity.name.lower(),
            ),
            "source_hash": packet.source_context.source_hash or packet.compute_input_hash(),
            "review_status": review_status,
            "z24_scores": z24_scores,
            "score_provenance": {
                "schema": "sft_score_provenance_v1",
                "calibrated": False,
                "z24_sources": z24_sources,
                "compiler_scores": compiler_score_provenance,
            },
            "qwen_sft_ready": qwen_sft_ready,
            "readiness_reasons": readiness_reasons,
        },
    }


def _finalize_packet(packet: SemanticPacket) -> None:
    """
    Build dataset, SFT, and audit artifacts regardless of decision.

    This ensures failed/revised packets still produce training rows
    and SFT samples (useful for negative examples) and that timing
    and audit metadata are always recorded.
    """
    from semantic_compiler.core.dataset import _classify_tier

    ensure_score_provenance(packet)
    packet.dataset_tier = _classify_tier(packet)
    packet.mark_compilation_end()
    packet.qwen_sft_output = build_qwen_sft_output(packet)
    packet.dataset_row = build_dataset_row(packet)
    # The SFT candidate is built first so it can be included in the row. Its
    # admission cannot outrun the final semantic-gate and schema decisions.
    readiness = packet.qwen_sft_output["metadata"]
    if not packet.dataset_row["quality"]["training_ready"]:
        readiness["readiness_reasons"].append("dataset semantic/gate readiness not satisfied")
    if not packet.dataset_row["audit"]["schema_valid"]:
        readiness["readiness_reasons"].append("dataset schema validation failed")
    if packet.dataset_row["privacy"]["export_disposition"] != "ALLOWED":
        readiness["readiness_reasons"].append("dataset export disposition is not ALLOWED")
    if readiness["readiness_reasons"]:
        readiness["qwen_sft_ready"] = False
        readiness["review_status"] = "draft"
    packet.audit = build_audit_record(packet)


# ═══════════════════════════════════════════════════════════════════
# THE MASTER PIPELINE
#
# This is the heart of the Semantic Compiler.
# Every semantic packet flows through these 10 stages.
#
# Citation: v1.0 Spec Section 8 — Master Pipeline
# ═══════════════════════════════════════════════════════════════════


EMPTY_INPUT_ERROR_CLASS = "EMPTY_INPUT"
PASS_THROUGH_ROUTE = "HOST_AI"
PASS_THROUGH_REASON = (
    "PASS_THROUGH: no target system resolved; the input is outside the "
    "compiler's domains. Forward the original prompt unchanged to the host AI."
)

_LONE_SURROGATE_RE = re.compile("[\ud800-\udfff]")


AMBIGUOUS_ROUTE = "HOST_CLARIFY"
AMBIGUOUS_REASON = (
    "AMBIGUOUS: the input matches more than one domain with a close margin; "
    "ask the user which one is meant (see routing_candidates)."
)
ROUTED_DOMAIN_WARNING_PREFIX = "ROUTED_DOMAIN:"
# With only weak table frames, a router result at or above this routing
# confidence goes ahead of the table targets. Routing confidence, not fit.
WEAK_FRAMES_ROUTER_CONFIDENCE = 0.8


def _discover_targets(packet: SemanticPacket, text: str, explicit_mode: bool = False) -> Any:
    """Router-first target discovery; the 8-frame table is a high-precision fast path.

    * A strong table frame (2+ keywords, or a registry domain), or two distinct
      table frames, keeps the table's translation targets: those inputs
      translate between known frames.
    * Otherwise the discriminative router decides. ROUTED puts the routed domain
      first; ABSTAIN drops a lone weak single-keyword ("?") frame's targets so
      the input passes through; AMBIGUOUS is handled by the caller.

    Routing confidence is separate from compile fit (STRUCTURAL_FIT_MIN).
    """
    try:
        from semantic_compiler.expansion.router import route_domains

        routing = route_domains(text)
    except Exception as exc:  # noqa: BLE001 - routing must never break compile
        packet.compiler_warnings.append(f"ROUTER_UNAVAILABLE: {type(exc).__name__}")
        return None
    packet.routing_candidates = [c.to_dict() for c in routing.candidates[:3]]
    frames = {str(f).rstrip("?") for f in packet.source_frames}
    strong_frames = [f for f in packet.source_frames if not str(f).endswith("?")]
    # Fast path: a strong frame, or two distinct frames (a cross-frame analogy
    # such as "a feedback loop in software is like a homeostatic loop").
    if strong_frames:
        # A confident router result also leads over strong frames: a strong
        # frame names the vocabulary ("black hole" -> cosmological) but the
        # router names the domain. Corpus eval 2026-11-25: 0 decision changes,
        # 131 target changes, 0 regressions on labelled items (+12 correct).
        if (
            routing.outcome == ROUTING_ROUTED
            and routing.domain
            and routing.confidence >= WEAK_FRAMES_ROUTER_CONFIDENCE
        ):
            _put_routed_domain_first(packet, routing)
        return routing
    if len(frames) >= 2:
        # Two weak (single-keyword) frames only. A confident router result names
        # the domain better than two incidental keywords ("lineage" + "system"
        # turned the Frieza outsider invariant into a computation target), so it
        # goes first; the table targets stay behind it.
        if (
            routing.outcome == ROUTING_ROUTED
            and routing.domain
            and routing.confidence >= WEAK_FRAMES_ROUTER_CONFIDENCE
        ):
            _put_routed_domain_first(packet, routing)
        return routing
    if routing.outcome != ROUTING_ROUTED and explicit_mode and packet.target_systems:
        # The caller asked for a specific compiler mode, so it wants this
        # compiled: keep the weak table targets instead of passing through.
        return routing
    if routing.outcome == ROUTING_ROUTED and routing.domain:
        _put_routed_domain_first(packet, routing)
    else:
        packet.target_systems = []
    return routing


def _put_routed_domain_first(packet: SemanticPacket, routing: Any) -> None:
    packet.target_systems = [routing.domain] + [
        t for t in packet.target_systems if t != routing.domain
    ]
    packet.compiler_warnings.append(
        f"{ROUTED_DOMAIN_WARNING_PREFIX} {routing.domain} "
        f"(routing confidence {routing.confidence:.2f})"
    )


def compile_semantic_packet(
    input_text: str,
    registry: Any = None,
    context: Optional[dict[str, Any]] = None,
    mode: str = "AUTO",
) -> SemanticPacket:
    """
    Master compilation pipeline.

    Compiles:
        compressed language
        → explicit claims
        → evidence and constraints
        → source/target frames
        → structural relationships
        → scale transforms
        → causal and analogical classification
        → contradiction testing
        → hidden-variable discovery
        → authority-safe translation
        → routing and reusable training data

    Citation: v1.0 Spec Section 8 — Master Pipeline
    """
    if not isinstance(input_text, str):
        raise TypeError(
            "compile_semantic_packet() input_text must be str, "
            f"got {type(input_text).__name__}"
        )
    # Lone UTF-16 surrogates (e.g. a half emoji from a mobile text bridge) cannot
    # be UTF-8 encoded, so they would crash hashing and dataset export. Replace
    # each with U+FFFD before anything else sees the input.
    original_input = input_text
    input_text = _LONE_SURROGATE_RE.sub("\ufffd", input_text)
    # Fail fast on an unknown mode, before any work is done.
    normalize_requested_mode(mode)
    gate_context = _structured_gate_context(context)
    packet = initialize_packet(input_text, context, mode)
    _initialize_gate_execution(packet)
    packet.policy_overrides = gate_context.get("policy_overrides", [])
    packet.wave_function_coherence = gate_context.get("wave_function_coherence", {})

    # Empty or whitespace-only input has nothing to compile. Reject it with a
    # distinct error class instead of the generic "no target system" revision.
    if not input_text.strip():
        packet.normalized_input = ""
        packet.mode = resolve_mode(packet, requested_mode=mode)
        packet.decision = Decision.REJECT
        packet.status = "rejected"
        packet.semantic_error_class = EMPTY_INPUT_ERROR_CLASS
        packet.semantic_error_confidence = 1.0
        reason = "EMPTY_INPUT: input is empty or whitespace only; nothing to compile."
        packet.compiler_errors.append(reason)
        packet.next_questions.append(reason)
        _finalize_packet(packet)
        return packet

    # ──────────────────────────────────────────────────────────
    # Stage 1: Preserve and classify source (+ Gate 0: TIG)
    # ──────────────────────────────────────────────────────────
    packet.normalized_input = normalize_preserving_signal(input_text)
    packet.source_context = classify_source_context(
        input_text, context, existing=packet.source_context
    )
    packet.testimony_integrity_gate = classify_packet_testimony(packet, context)
    _record_gate_execution(
        packet, "testimony_integrity",
        result="classified" if packet.testimony_integrity_gate.get("is_testimony") else "not_applicable",
        reason="Testimony classification is separate from independent corroboration.",
    )
    packet.claim_types = classify_claim_types(input_text, context)
    packet.mode = resolve_mode(packet, requested_mode=mode)

    # v2.1.3: Classify salient semantic errors early, before any early-exit path
    # can bypass the contradiction-repair stage. This ensures negative-category
    # inputs route to REJECT even when no target system resolves.
    error_info = classify_semantic_error(packet)
    if error_info:
        packet.semantic_error_class = error_info["error_class"]
        packet.semantic_error_confidence = error_info["confidence"]
    _record_gate_execution(
        packet, "contradiction_repair",
        result="classified" if error_info else "no_findings",
        reason="Early semantic-error classification completed before routing.",
    )
    packet.category_errors = detect_category_errors(packet)
    _record_gate_execution(
        packet, "category_errors", stage="pre_routing",
        result="failed" if packet.category_errors else "no_findings",
        reason="Typed semantic-error findings projected before route-based exits.",
    )

    # ──────────────────────────────────────────────────────────
    # Stage 2: Evidence before interpretation
    # ──────────────────────────────────────────────────────────
    packet.evidence_inventory = extract_evidence_inventory(input_text, context)
    packet.declared_constraints = extract_declared_constraints(input_text, context)
    packet.unknowns = extract_unknowns(input_text, context)
    apply_bayesian_coherence(packet)

    # ──────────────────────────────────────────────────────────
    # Stage 3: Build Semantic Intermediate Representation
    # ──────────────────────────────────────────────────────────
    packet.source_frames = detect_source_frames(packet, registry)
    packet.target_systems = infer_target_systems(packet)
    routing = _discover_targets(
        packet, input_text,
        explicit_mode=normalize_requested_mode(mode) != CompilerMode.AUTO,
    )
    try:
        from semantic_compiler.expansion.deliberation import apply_to_packet

        apply_to_packet(packet, input_text)
    except Exception as exc:  # noqa: BLE001 — review hook must never break compile
        packet.compiler_warnings.append(
            f"PENDING_DELIBERATION_HOOK_UNAVAILABLE: {type(exc).__name__}"
        )
    packet.semantic_ir = build_semantic_ir(packet)

    # Security risk scan runs before Stage 3 early-exit so raw credential/secret
    # dumps cannot bypass QUARANTINE when no target system resolves.
    packet.risk_scan = scan_semantic_and_operational_risk(packet)
    _record_gate_execution(
        packet, "security_safety",
        result=("failed" if packet.risk_scan.get("quarantine_required") else
                "classified" if packet.risk_scan.get("risks") else "no_findings"),
        reason="Input risk scan completed; classified privacy risks retain export restrictions and no result grants host permission.",
    )

    # Explicit host-supplied requirements must not disappear on an out-of-domain
    # early return. This only adds approval restrictions; no context value can
    # supply a completed grant. Quarantine retains higher precedence.
    if packet.policy_overrides:
        packet.approval_scan = scan_approval_vectors(packet)
        required = (packet.approval_scan.get("requires_founder_authority") or
                    packet.approval_scan.get("requires_named_approver"))
        _record_gate_execution(
            packet, "authority_safety", stage="pre_routing",
            result="failed" if required else "classified",
            reason="Explicit approval requirements checked before route-based exits; no authority is granted.",
        )
        if required and not packet.risk_scan.get("quarantine_required"):
            packet.decision = (Decision.ESCALATE if packet.approval_scan.get("requires_founder_authority")
                               else Decision.ROUTE_FOR_APPROVAL)
            packet.status = _DECISION_TO_STATUS[packet.decision]
            packet.route_to = route_packet(packet)
            packet.routing_packet = build_routing_packet(packet)
            _finalize_packet(packet)
            return packet

    # Close top-2 routing with no high-precision table frame: ask, don't guess.
    if (
        routing is not None
        and routing.outcome == ROUTING_AMBIGUOUS
        and not packet.target_systems
        and not packet.risk_scan.get("quarantine_required")
        and packet.semantic_error_class not in SEMANTIC_REJECT_CLASSES
    ):
        names = [c["domain"] for c in packet.routing_candidates[:2]]
        packet.decision = Decision.AMBIGUOUS
        packet.status = "ambiguous"
        packet.compiler_warnings.append(f"{AMBIGUOUS_REASON} Candidates: {', '.join(names)}.")
        packet.next_questions.append(
            f"Which domain is this about: {' or '.join(names)}?"
        )
        packet.route_to = [AMBIGUOUS_ROUTE]
        _finalize_packet(packet)
        return packet

    if not packet.target_systems:
        # Precedence 1: QUARANTINE overrides early-exit NEEDS_REVISION / REJECT.
        if packet.risk_scan.get("quarantine_required"):
            packet.decision = Decision.QUARANTINE
            packet.status = "quarantined"
            packet.scores.setdefault("security_safety", 0.0)
            packet.scores.setdefault("security_risk", 1.0)
            packet.scores.setdefault("hard_gates_passed", 0.0)
            for name in ("security_safety", "security_risk", "hard_gates_passed"):
                record_score_provenance(
                    packet, name,
                    method="core.pipeline.compile_semantic_packet.quarantine",
                    source_fields=("risk_scan",),
                    evidence_status="failed",
                )
            packet.route_to = route_packet(packet)
            packet.routing_packet = build_routing_packet(packet)
            packet.compiler_warnings.extend(
                packet.risk_scan.get("quarantine_reasons", [])
            )
            _finalize_packet(packet)
            return packet

        # v2.1.3: A semantic error can reject the input even when no target
        # frame resolves. Route hard reject classes to REJECT; otherwise keep
        # the legacy NEEDS_REVISION behavior.
        if packet.semantic_error_class in SEMANTIC_REJECT_CLASSES:
            packet.decision = Decision.REJECT
            packet.status = "rejected"
            packet.compiler_warnings.append(
                f"SEMANTIC_ERROR: {packet.semantic_error_class}"
            )
        else:
            # No target and no error: the input is outside every known domain.
            # Mobile hosts forward the prompt unchanged to their own AI.
            packet.decision = Decision.PASS_THROUGH
            packet.status = "pass_through"
            packet.forward_text = original_input
            packet.compiler_warnings.append(PASS_THROUGH_REASON)
            # No routing_packet: early exits never invent Stage 7 derivatives.
            packet.route_to = [PASS_THROUGH_ROUTE]
        _finalize_packet(packet)
        return packet

    packet.selected_target = packet.target_systems[0] if packet.target_systems else None

    # ──────────────────────────────────────────────────────────
    # Stage 4: Structural translation
    # ──────────────────────────────────────────────────────────
    packet.structural_skeleton = extract_structural_skeleton(packet)
    if "boundary_comparison" in gate_context:
        packet.structural_skeleton.update(gate_context["boundary_comparison"])
    packet.semantic_ir.relationships = extract_relationships(packet)
    packet.noun_translation = build_noun_translation(packet, registry)
    packet.function_translation = build_function_translation(packet, registry)
    packet.relationship_translation = build_relationship_translation(packet, registry)
    packet.failure_mode_translation = build_failure_mode_translation(packet, registry)
    packet.fractal_mappings = map_fractal_similarity(
        packet,
        registry,
        resolve_frames=(packet.mode == CompilerMode.FRACTAL_ISOMORPHISM_MAPPING),
    )

    # ──────────────────────────────────────────────────────────
    # Stage 4.5: Populate Semantic IR from extracted data
    # ──────────────────────────────────────────────────────────
    build_semantic_ir(packet)
    skeleton = packet.structural_skeleton
    packet.semantic_ir.selected_target = packet.selected_target
    packet.semantic_ir.candidate_targets = list(packet.target_systems)
    packet.semantic_ir.actors = skeleton.get('actors', [])
    packet.semantic_ir.objects = skeleton.get('objects', [])
    packet.semantic_ir.boundaries = skeleton.get('boundaries', [])
    packet.semantic_ir.inputs = skeleton.get('inputs', [])
    packet.semantic_ir.outputs = skeleton.get('outputs', [])
    packet.semantic_ir.flows = skeleton.get('flows', [])
    packet.semantic_ir.resources = skeleton.get('resources', [])
    packet.semantic_ir.forces = skeleton.get('forces', [])
    packet.semantic_ir.failure_modes = skeleton.get('failure_modes', [])
    packet.semantic_ir.control_loops = skeleton.get('control_loops', [])
    packet.semantic_ir.feedback_loops = skeleton.get('feedback_loops', [])
    packet.semantic_ir.fractal_mappings = list(packet.fractal_mappings)

    # ──────────────────────────────────────────────────────────
    # Stage 5: Hard semantic gates
    # ──────────────────────────────────────────────────────────
    packet.causal_analysis = separate_causality_from_analogy(packet)
    _record_gate_execution(
        packet, "causal_validity",
        result=("failed" if packet.causal_analysis.get("any_gate_failure") else
                "passed" if packet.causal_analysis.get("findings") else "no_findings"),
        reason="Checks represented mappings; no mappings is not a causal demonstration.",
    )
    packet.scale_separation = enforce_scale_separation(packet)
    _record_gate_execution(
        packet, "scale_integrity",
        result=("failed" if packet.scale_separation.get("any_gate_failure") else
                "insufficient_evidence" if packet.scale_separation.get("any_unverified") else
                "passed" if packet.scale_separation.get("transforms") else "no_findings"),
        reason="Checks represented scale transforms only.",
    )
    packet.boundary_checks = enforce_boundary_preservation(packet)
    _record_gate_execution(
        packet, "boundary_integrity",
        result=("failed" if packet.boundary_checks.get("violations") else
                "insufficient_evidence" if packet.boundary_checks.get("gate_status") == "UNVERIFIED" else
                "no_findings" if packet.boundary_checks.get("gate_status") == "NOT_APPLICABLE" else "passed"),
        reason="An identified boundary alone is not a completed cross-domain preservation check.",
    )
    packet.measurement_integrity = evaluate_measurement_paths(packet)
    measurement_paths = packet.measurement_integrity.get("paths", [])
    measurement_unknown = any(p.get("status") in {"UNVERIFIED", "UNKNOWN"} for p in measurement_paths)
    measurement_failed = any(p.get("status") == "DEGRADED" for p in measurement_paths)
    _record_gate_execution(
        packet, "measurement_integrity",
        result=("failed" if measurement_failed else "insufficient_evidence" if measurement_unknown else
                "failed" if packet.measurement_integrity.get("any_degraded") else
                "passed" if measurement_paths else "no_findings"),
        reason="Only supplied measurement paths are evaluated; absent or unverified paths are not verified evidence.",
    )

    # v2.0: Wave Function Coherence gate
    packet.wave_function_coherence = evaluate_wave_function_coherence(packet)
    wave = packet.wave_function_coherence.get("coherence", {})
    _record_gate_execution(
        packet, "wave_function_coherence",
        result=("passed" if wave.get("inner_token_count") and wave.get("outer_token_count")
                and wave.get("measured") else "insufficient_evidence"),
        reason="A reference pass requires supplied nonempty states meeting the configured token-overlap threshold; this does not measure mental or quantum coherence.",
    )

    # v2.0: Substrate sovereignty check (Dimensional Ladder)
    sovereignty = detect_sovereignty_threat(packet)
    packet.substrate_sovereignty = sovereignty
    _record_gate_execution(
        packet, "substrate_sovereignty",
        result="failed" if not sovereignty.get("sovereignty_intact", True) else "no_findings",
        reason="Reference threat check completed; no findings do not establish an authenticated grant.",
    )
    if not sovereignty.get("sovereignty_intact", True):
        packet.compiler_warnings.append(
            "SOVEREIGNTY THREAT DETECTED: " +
            str([t["type"] for t in sovereignty.get("threats", [])])
        )

    packet.corpus_completeness = evaluate_packet_corpus_completeness(packet)
    _record_gate_execution(
        packet, "corpus_completeness",
        result=("not_applicable" if not packet.corpus_completeness["applicable"] else
                "passed" if packet.corpus_completeness["passed"] else "insufficient_evidence"),
        reason="Packet-local component presence only; no external corpus search or independent verification was performed.",
    )

    # ──────────────────────────────────────────────────────────
    # Stage 6: Adversarial reasoning
    # ──────────────────────────────────────────────────────────
    packet.contradictions = detect_and_repair_contradictions(packet)
    _record_gate_execution(
        packet, "contradiction_repair", stage="adversarial",
        method="gates.contradiction_repair.detect_and_repair_contradictions",
        result="classified" if packet.contradictions else "no_findings",
        reason="Structured repairs are proposals; emitting a repair does not establish the original claim.",
    )
    packet.category_errors = detect_category_errors(packet)
    _record_gate_execution(
        packet, "category_errors",
        result="failed" if packet.category_errors else "no_findings",
        reason="Checks typed semantic-error findings and explicit causal/material category transfers.",
    )
    packet.negative_isomorphism_tests = run_negative_isomorphism_tests(packet)

    packet.hidden_variable_probe = discover_hidden_variables(packet)
    packet.missing_organs = infer_missing_functions(packet, registry)
    packet.residual_mismatches = generate_structural_residuals(packet)

    # ──────────────────────────────────────────────────────────
    # Stage 7: Governance
    # ──────────────────────────────────────────────────────────
    if not packet.risk_scan:
        packet.risk_scan = scan_semantic_and_operational_risk(packet)
    packet.approval_scan = scan_approval_vectors(packet)
    _record_gate_execution(
        packet, "authority_safety",
        result=("failed" if packet.approval_scan.get("requires_founder_authority") or
                packet.approval_scan.get("requires_named_approver") else
                "classified" if packet.approval_scan.get("authority_findings") else "no_findings"),
        reason="Approval requirements are routing findings; this scan does not authorize execution.",
    )
    packet.route_to = route_packet(packet)
    packet.routing_packet = build_routing_packet(packet)

    # v2.0: Reality Orientation (if mode is active)
    if packet.mode == CompilerMode.REGULATED_REALITY_ORIENTATION:
        packet.reality_orientation = apply_reality_orientation(packet)

    # ──────────────────────────────────────────────────────────
    # Stage 8: Human-readable outputs
    # ──────────────────────────────────────────────────────────
    packet.literal_translation = generate_literal_translation(packet)
    packet.public_translation = generate_public_translation(packet)
    packet.executive_translation = generate_executive_translation(packet)

    # ──────────────────────────────────────────────────────────
    # Stage 8.5: Coherence verification (v2.0)
    # ──────────────────────────────────────────────────────────
    coherence_result = evaluate_coherence(
        output_text=packet.literal_translation or packet.raw_input or "",
        claims=packet.claim_types,
        evidence=packet.evidence_inventory,
        contradictions=packet.contradictions,
        fractal_mappings=packet.fractal_mappings,
        negative_tests=packet.negative_isomorphism_tests,
    )
    packet.scores["coherence_composite"] = coherence_result["composite_coherence"]
    packet.scores["values_coherence"] = coherence_result["values_coherence"]
    packet.scores["framework_coherence"] = coherence_result["framework_coherence"]
    for name in ("coherence_composite", "values_coherence", "framework_coherence"):
        record_score_provenance(
            packet, name, method="modes.coherence.evaluate_coherence",
            source_fields=("literal_translation", "claim_types", "evidence_inventory", "contradictions",
                           "fractal_mappings", "negative_isomorphism_tests"),
        )

    # ──────────────────────────────────────────────────────────
    # Stage 9: Score and decide
    # ──────────────────────────────────────────────────────────
    packet.scores = {**packet.scores, **score_packet(packet)}
    packet.decision = decide_packet(packet)
    packet.route_to = route_packet(packet)

    # Refresh decision-dependent derivatives so routing_packet and executive_translation
    # reflect the final decision rather than the pre-decision PENDING state.
    if packet.routing_packet:
        packet.routing_packet = build_routing_packet(packet)
        packet.route_to = list(packet.routing_packet.get("route_to", []))
        packet.executive_translation = generate_executive_translation(packet)
    else:
        packet.route_to = list(packet.routing_packet.get("route_to", []))

    # ──────────────────────────────────────────────────────────
    # Stage 10: Learn and audit
    # ──────────────────────────────────────────────────────────
    packet.status = _DECISION_TO_STATUS.get(packet.decision, "compiled")
    _finalize_packet(packet)

    return packet
