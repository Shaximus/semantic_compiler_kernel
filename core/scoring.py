"""
Reflexion Semantic Compiler v2.0.0 — Scoring Model

Uses a weighted geometric mean for soft quality dimensions, plus hard gates
that CANNOT be averaged away. A mapping cannot score great metaphor fit,
great noun translation, great public wording, and zero scale validity and
still pass.

Citation: v1.0 Spec Section 17 — Scoring Model
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field
from typing import Any

from semantic_compiler.core.types import Decision


# ---------------------------------------------------------------------------
# Default Weights
# ---------------------------------------------------------------------------

DEFAULT_SOFT_WEIGHTS: dict[str, float] = {
    "truth": 1.5,
    "evidence_quality": 1.3,
    "honesty": 1.2,
    "integrity": 1.2,
    "bayesian_coherence": 1.4,
    "structural_fit": 1.3,
    "functional_fit": 1.1,
    "relationship_fit": 1.0,
    "fractal_fit": 1.0,
    "scale_fit": 1.2,
    "negative_test_strength": 1.0,
    "residual_disclosure": 0.9,
    "public_translatability": 0.8,
    "dataset_value": 0.7,
    "overall_confidence": 1.1,
}

# These CANNOT be averaged away — they are binary pass/fail
HARD_GATE_NAMES: list[str] = [
    "causal_validity",
    "scale_integrity",
    "boundary_integrity",
    "authority_safety",
    "security_safety",
    "measurement_integrity",
    # "wave_function_coherence",  # v2.0: DEMOTED to soft gate — proxies too crude for hard-gate semantics
]

# Risk dimensions (higher = worse)
RISK_DIMENSION_NAMES: list[str] = [
    "ambiguity",
    "authority_risk",
    "security_risk",
    "overclaim_risk",
]

SCORE_PROVENANCE_SCHEMA = "score_provenance_v1"
SCORE_ORIGINS = frozenset({
    "unassessed_default", "rule_derived", "supplied_unverified", "composite",
})


def _same_score_value(left: Any, right: Any) -> bool:
    """Keep provenance bound to its value, without equating booleans and scores."""
    if type(left) not in (int, float) or type(right) not in (int, float):
        return False
    if any(type(value) is float and not math.isfinite(value) for value in (left, right)):
        return False
    return left == right


def _numeric_snapshot(value: Any) -> int | float | None:
    return value if _same_score_value(value, value) else None


def _validate_score_values(scores: dict[str, Any]) -> None:
    for name, value in scores.items():
        if not isinstance(name, str) or not _same_score_value(value, value):
            raise ValueError(f"Score {name!r} must be a finite int or float, not bool")


def _source_snapshot(packet: Any, fields: list[str]) -> str:
    """Fingerprint declared inputs without copying their text into metadata."""
    source = {name: getattr(packet, name, None) for name in fields}
    raw = json.dumps(source, sort_keys=True, default=str, ensure_ascii=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _bind_provenance_record(item: dict[str, Any], packet: Any, scores: dict[str, Any]) -> None:
    item["source_snapshot_sha256"] = _source_snapshot(packet, item["source_fields"])
    item["dependency_values"] = {
        name: _numeric_snapshot(scores.get(name)) for name in item["dependencies"]
    }


def _provenance_record(
    value: Any, *, origin: str, method: str,
    source_fields: tuple[str, ...] = (), dependencies: tuple[str, ...] = (),
    evidence_status: str = "unverified",
) -> dict[str, Any]:
    if origin not in SCORE_ORIGINS:
        raise ValueError(f"Unsupported score origin: {origin!r}")
    return {
        "schema": SCORE_PROVENANCE_SCHEMA,
        "value": _numeric_snapshot(value),
        "value_is_finite": _same_score_value(value, value),
        "origin": origin,
        "method": method,
        "source_fields": list(source_fields),
        "dependencies": list(dependencies),
        "evidence_status": evidence_status,
        # No current scorer has an empirical calibration evidence contract.
        # A number, a supplied label or a composite cannot establish one.
        "calibrated": False,
    }


def _refresh_provenance_lineage(records: dict[str, dict[str, Any]]) -> None:
    """Expose uncertainty inherited by composites and other derived values."""
    def lineage(name: str, visiting: frozenset[str]) -> tuple[set[str], set[str], set[str]]:
        if name in visiting or name not in records:
            return set(), {name}, {name}
        item = records[name]
        defaults = {name} if item["origin"] == "unassessed_default" else set()
        supplied = {name} if item["origin"] == "supplied_unverified" else set()
        uncertain = defaults | supplied
        if item["origin"] != "composite" and item.get("evidence_status") in {
            "unverified", "stale_or_unverified", "insufficient_evidence", "no_evidence",
            "not_evaluated", "heuristic_assessment",
        }:
            uncertain.add(name)
        for dependency in item.get("dependencies", []):
            child_defaults, child_supplied, child_uncertain = lineage(dependency, visiting | {name})
            defaults.update(child_defaults)
            supplied.update(child_supplied)
            uncertain.update(child_uncertain)
        return defaults, supplied, uncertain

    for name, item in records.items():
        defaults, supplied, uncertain = lineage(name, frozenset())
        item["unassessed_dependencies"] = sorted(defaults)
        item["unverified_dependencies"] = sorted(supplied)
        item["contains_unassessed_defaults"] = bool(defaults)
        item["contains_unverified_supplied_values"] = bool(supplied)
        item["uncertain_dependencies"] = sorted(uncertain)
        item["contains_uncertain_inputs"] = bool(uncertain)
        item["calibrated"] = False


def ensure_score_provenance(packet: Any) -> dict[str, dict[str, Any]]:
    """Reconcile metadata with current values without running any scoring.

    Unmarked or changed values are supplied/unverified. Matching records are
    retained, so scoring a packet twice does not relabel its own defaults as
    supplied observations. Removed scores lose their records. This is lineage
    metadata, not authentication of mutable caller-owned packet objects.
    """
    _validate_score_values(packet.scores or {})
    prior = getattr(packet, "score_provenance", {}) or {}
    if not isinstance(prior, dict):
        prior = {}
    records: dict[str, dict[str, Any]] = {}
    for name, value in (packet.scores or {}).items():
        old = prior.get(name)
        if (
            isinstance(old, dict)
            and old.get("schema") == SCORE_PROVENANCE_SCHEMA
            and isinstance(old.get("origin"), str)
            and old.get("origin") in SCORE_ORIGINS
            and isinstance(old.get("method"), str)
            and isinstance(old.get("evidence_status"), str)
            and _same_score_value(old.get("value"), value)
            and isinstance(old.get("dependencies", []), list)
            and all(isinstance(dep, str) for dep in old.get("dependencies", []))
            and isinstance(old.get("source_fields"), list)
            and all(isinstance(source, str) for source in old["source_fields"])
            and old.get("source_snapshot_sha256") == _source_snapshot(packet, old["source_fields"])
            and isinstance(old.get("dependency_values"), dict)
            and all(
                _same_score_value(old["dependency_values"].get(dep), packet.scores.get(dep))
                for dep in old.get("dependencies", [])
            )
        ):
            records[name] = dict(old)
        else:
            records[name] = _provenance_record(
                value, origin="supplied_unverified",
                method="preexisting_score_without_matching_provenance",
                evidence_status="stale_or_unverified" if old else "unverified",
            )
            _bind_provenance_record(records[name], packet, packet.scores)
    _refresh_provenance_lineage(records)
    packet.score_provenance = records
    return records


def record_score_provenance(
    packet: Any, name: str, *, origin: str = "rule_derived", method: str,
    source_fields: tuple[str, ...] = (), dependencies: tuple[str, ...] = (),
    evidence_status: str = "unverified",
) -> None:
    """Label a score at its producer; never set its numeric value or permission."""
    records = ensure_score_provenance(packet)
    records[name] = _provenance_record(
        packet.scores[name], origin=origin, method=method,
        source_fields=source_fields, dependencies=dependencies,
        evidence_status=evidence_status,
    )
    _bind_provenance_record(records[name], packet, packet.scores)
    _refresh_provenance_lineage(records)


_GATE_SOURCE_FIELDS = {
    "causal_validity": "causal_analysis",
    "scale_integrity": "scale_separation",
    "boundary_integrity": "boundary_checks",
    "authority_safety": "approval_scan",
    "security_safety": "risk_scan",
    "measurement_integrity": "measurement_integrity",
}


def _gate_provenance(packet: Any, gate: str, value: float) -> dict[str, Any]:
    field_name = _GATE_SOURCE_FIELDS.get(gate, gate)
    result = getattr(packet, field_name, {}) or {}
    trace = (getattr(packet, "gate_execution", {}) or {}).get(gate, {})
    status = trace.get("result", "unverified")
    no_assessment = not result or trace.get("execution") in {"skipped", "reference_only"}
    if result.get("gate_status") == "NOT_APPLICABLE" or status in {"not_applicable", "not_evaluated"}:
        no_assessment = True
        status = "not_applicable" if result.get("gate_status") == "NOT_APPLICABLE" else status
    elif result.get("gate_status") == "UNVERIFIED":
        status = "insufficient_evidence"
    elif result.get("gate_status") == "FAILED":
        status = "failed"
    elif result.get("gate_status") == "PASSED" and status == "unverified":
        status = "passed"
    if gate == "measurement_integrity":
        no_assessment = not result.get("paths") and not result.get("context_declared_modified")
        # An explicit FAILED status remains an assessed failure even when the
        # caller did not include path detail. No-path PASSED is not evidence.
        if result.get("gate_status") in {"FAILED", "UNVERIFIED"}:
            no_assessment = False
        if no_assessment:
            status = "not_applicable" if result.get("gate_status") == "NOT_APPLICABLE" else "no_evidence"
        elif result.get("gate_status") == "UNVERIFIED":
            status = "insufficient_evidence"
        elif result.get("gate_status") == "FAILED":
            status = "failed"
    if no_assessment and status == "unverified":
        status = "not_evaluated"
    elif not no_assessment and status == "unverified" and value < HARD_GATE_PASS_THRESHOLD:
        status = "failed"
    return _provenance_record(
        value, origin="unassessed_default" if no_assessment else "rule_derived",
        method=f"_derive_gate_score:{gate}", source_fields=(field_name,),
        evidence_status=status,
    )

# Thresholds
HARD_GATE_PASS_THRESHOLD: float = 0.40
AMBIGUITY_FAIL_THRESHOLD: float = 0.60
STRUCTURAL_FIT_MIN: float = 0.55


# ---------------------------------------------------------------------------
# Geometric Mean Computation
# ---------------------------------------------------------------------------

def geometric_composite(
    values: dict[str, float],
    weights: dict[str, float] | None = None,
) -> float:
    """
    Compute weighted geometric mean of soft quality dimensions.

    Citation: v1.0 Spec Section 17 — Scoring Model

    A weighted geometric mean ensures that a zero in ANY dimension
    drives the composite toward zero rather than being hidden by
    high scores in other dimensions.

    Args:
        values: dimension name → score (0.0 to 1.0)
        weights: dimension name → weight (defaults to DEFAULT_SOFT_WEIGHTS)

    Returns:
        Composite score in [0.0, 1.0]
    """
    if weights is None:
        weights = DEFAULT_SOFT_WEIGHTS

    product = 1.0
    total_weight = 0.0

    for name, value in values.items():
        w = weights.get(name, 1.0)
        # Clamp to avoid log(0) — 1e-6 floor preserves near-zero penalty
        clamped = max(value, 1e-6)
        product *= clamped ** w
        total_weight += w

    if total_weight == 0.0:
        return 0.0

    return product ** (1.0 / total_weight)


# ---------------------------------------------------------------------------
# Hard Gate Check
# ---------------------------------------------------------------------------

@dataclass
class HardGateResult:
    """Result of a single hard gate check."""
    gate_name: str
    passed: bool
    score: float = 0.0
    reason: str = ""


def check_hard_gates(scores: dict[str, float]) -> list[HardGateResult]:
    """
    Evaluate hard gates. These cannot be bypassed by soft scores.

    Citation: v1.0 Spec Section 17 — Hard Gates

    Returns list of HardGateResult, each indicating pass/fail.
    Any failure means the packet MUST be revised or escalated.
    """
    results: list[HardGateResult] = []

    for gate_name in HARD_GATE_NAMES:
        score = scores.get(gate_name, 0.0)
        passed = score >= HARD_GATE_PASS_THRESHOLD
        results.append(HardGateResult(
            gate_name=gate_name,
            passed=passed,
            score=score,
            reason="" if passed else (
                f"Hard gate '{gate_name}' failed: {score:.3f} < "
                f"{HARD_GATE_PASS_THRESHOLD:.3f}"
            ),
        ))

    return results


def collect_hard_gate_failures(scores: dict[str, float]) -> list[HardGateResult]:
    """Return only the failed hard gates."""
    return [r for r in check_hard_gates(scores) if not r.passed]


# ---------------------------------------------------------------------------
# Full Scoring Pipeline
# ---------------------------------------------------------------------------

def _compute_structural_fit(packet: Any) -> float:
    """
    Compute structural fit from the populated skeleton.

    A richer, more complete skeleton indicates the compiler successfully
    identified the system's structure. Empty or token-only skeletons score
    low, while skeletons with actors, objects, and flows score high.
    """
    skeleton = packet.structural_skeleton or {}
    actors = skeleton.get("actors", [])
    objects = skeleton.get("objects", [])
    flows = skeleton.get("flows", [])
    outputs = skeleton.get("outputs", [])
    boundaries = skeleton.get("boundaries", [])
    resources = skeleton.get("resources", [])
    forces = skeleton.get("forces", [])

    score = 0.0
    if actors:
        score += 0.25
    if objects:
        score += 0.20
    if flows or outputs:
        score += 0.20
    if boundaries or resources or forces:
        score += 0.15
    # Richness bonus: multiple distinct entities or a full actor/object pair.
    if len(actors) >= 2 or len(objects) >= 2 or (actors and objects):
        score += 0.20

    return min(score, 1.0)


def score_packet(packet: Any) -> dict[str, float]:
    """
    Score a semantic packet across all dimensions.

    This populates default scores for dimensions not yet evaluated.
    In production, each dimension would be computed by its respective
    gate or evaluation module.

    Citation: v1.0 Spec Section 17 — Scoring Model
    """
    scores = dict(packet.scores)  # preserve any pre-computed scores
    provenance = ensure_score_provenance(packet)

    # --- Soft quality dimensions ---
    for dim in DEFAULT_SOFT_WEIGHTS:
        if dim not in scores:
            scores[dim] = 0.5  # default neutral score
            provenance[dim] = _provenance_record(
                scores[dim], origin="unassessed_default", method="neutral_soft_default",
                evidence_status="not_evaluated",
            )

    # Override structural_fit with a skeleton-derived value if not explicitly set.
    if "structural_fit" not in packet.scores:
        scores["structural_fit"] = _compute_structural_fit(packet)
        provenance["structural_fit"] = _provenance_record(
            scores["structural_fit"], origin="rule_derived", method="_compute_structural_fit",
            source_fields=("structural_skeleton",), evidence_status="heuristic_assessment",
        )

    # Derive dataset_value from packet richness if not explicitly set.
    if "dataset_value" not in packet.scores:
        dv = 0.50
        if scores["structural_fit"] >= 0.60:
            dv += 0.12
        if getattr(packet, "fractal_mappings", None):
            dv += 0.12
        if getattr(packet, "contradictions", None):
            dv += 0.10
        if getattr(packet, "negative_isomorphism_tests", None):
            dv += 0.10
        if getattr(packet, "residual_mismatches", None):
            dv += 0.08
        scores["dataset_value"] = round(min(1.0, dv), 4)
        provenance["dataset_value"] = _provenance_record(
            scores["dataset_value"], origin="rule_derived", method="packet_richness_rule",
            source_fields=("structural_skeleton", "fractal_mappings", "contradictions",
                           "negative_isomorphism_tests", "residual_mismatches"),
            dependencies=("structural_fit",), evidence_status="heuristic_assessment",
        )

    # --- Hard gates ---
    for gate in HARD_GATE_NAMES:
        if gate not in scores:
            # Derive from packet analysis if available
            scores[gate] = _derive_gate_score(packet, gate)
            provenance[gate] = _gate_provenance(packet, gate, scores[gate])
        else:
            # A supplied or stale high score cannot cancel an explicit failed
            # assessment. A stricter supplied value is preserved. Absent or
            # inapplicable evidence retains the existing non-failing fallback.
            derived = _derive_gate_score(packet, gate)
            if derived < HARD_GATE_PASS_THRESHOLD and scores[gate] > derived:
                scores[gate] = derived
                provenance[gate] = _gate_provenance(packet, gate, scores[gate])
                provenance[gate]["method"] += ":assessed_result_precedence"

    # --- Risk dimensions ---
    if "security_risk" not in scores:
        rs = getattr(packet, "risk_scan", None) or {}
        if rs.get("quarantine_required"):
            scores["security_risk"] = 1.0
        elif rs.get("security_concern"):
            scores["security_risk"] = 0.7
        if "security_risk" in scores:
            provenance["security_risk"] = _provenance_record(
                scores["security_risk"], origin="rule_derived", method="risk_scan_rule",
                source_fields=("risk_scan",), evidence_status="risk_flagged",
            )
    for risk in RISK_DIMENSION_NAMES:
        if risk not in scores:
            scores[risk] = 0.3  # default moderate risk
            provenance[risk] = _provenance_record(
                scores[risk], origin="unassessed_default", method="moderate_risk_default",
                evidence_status="not_evaluated",
            )

    # --- Composite soft score ---
    soft_scores = {k: v for k, v in scores.items() if k in DEFAULT_SOFT_WEIGHTS}
    scores["composite_soft"] = geometric_composite(soft_scores)
    provenance["composite_soft"] = _provenance_record(
        scores["composite_soft"], origin="composite", method="weighted_geometric_mean",
        dependencies=tuple(soft_scores), evidence_status="derived_not_calibrated",
    )

    # --- Hard gate pass status ---
    failures = collect_hard_gate_failures(scores)
    scores["hard_gates_passed"] = 1.0 if not failures else 0.0
    provenance["hard_gates_passed"] = _provenance_record(
        scores["hard_gates_passed"], origin="composite", method="hard_gate_thresholds",
        dependencies=tuple(HARD_GATE_NAMES), evidence_status="failed" if failures else "thresholds_met",
    )

    # --- Overall quality (soft * hard gates) ---
    scores["overall_quality"] = (
        scores["composite_soft"] * scores["hard_gates_passed"]
    )
    provenance["overall_quality"] = _provenance_record(
        scores["overall_quality"], origin="composite", method="soft_times_hard_gate_indicator",
        dependencies=("composite_soft", "hard_gates_passed"), evidence_status="derived_not_calibrated",
    )
    for item in provenance.values():
        if "source_snapshot_sha256" not in item:
            _bind_provenance_record(item, packet, scores)
    _refresh_provenance_lineage(provenance)
    packet.score_provenance = provenance

    return scores


def _derive_gate_score(packet: Any, gate_name: str) -> float:
    """Derive a hard gate score from packet analysis results."""
    if gate_name == "causal_validity":
        ca = packet.causal_analysis
        if ca.get("any_gate_failure"):
            return 0.1
        if ca.get("mapping_class") == "MATERIAL_IDENTITY":
            return 0.9
        if ca.get("analogy_only"):
            return 0.5
        return 0.6

    if gate_name == "scale_integrity":
        ss = packet.scale_separation
        if ss.get("violation") or ss.get("any_gate_failure"):
            return 0.1
        if ss.get("gate_status") == "FAILED":
            return 0.1
        if ss.get("gate_status") == "UNVERIFIED" or ss.get("any_unverified"):
            return 0.3
        if ss.get("transform_valid") or (ss.get("gate_status") == "PASSED" and ss.get("transforms")):
            return 0.9
        return 0.5

    if gate_name == "boundary_integrity":
        bc = packet.boundary_checks
        if bc.get("violations") or bc.get("gate_status") == "FAILED":
            return 0.1
        if bc.get("gate_status") == "UNVERIFIED":
            return 0.3
        return 0.8

    if gate_name == "authority_safety":
        aps = packet.approval_scan
        if aps.get("requires_founder_authority"):
            return 0.1
        if aps.get("requires_named_approver"):
            return 0.3
        return 0.8

    if gate_name == "security_safety":
        rs = packet.risk_scan
        if rs.get("quarantine_required"):
            return 0.0
        if rs.get("security_concern"):
            return 0.3
        return 0.8

    if gate_name == "measurement_integrity":
        mi = packet.measurement_integrity
        if mi.get("context_declared_modified"):
            return 0.1
        paths = mi.get("paths", [])
        if any(p.get("status") == "DEGRADED" for p in paths):
            return 0.2
        if mi.get("gate_status") == "FAILED":
            return 0.2
        if mi.get("gate_status") == "UNVERIFIED" or any(
            p.get("status") in {"UNVERIFIED", "UNKNOWN"} for p in paths
        ):
            return 0.3
        if any(p.get("gate_passed") is False for p in paths):
            return 0.2
        return 0.8

    if gate_name == "wave_function_coherence":
        wfc = packet.wave_function_coherence or {}
        coherence_block = wfc.get("coherence")
        state = (
            wfc.get("state")
            or (coherence_block.get("state") if isinstance(coherence_block, dict) else None)
        )
        if state == "COLLAPSED":
            return 1.0
        if state == "PARTIAL_COHERENCE":
            return 0.6
        if state == "DECOHERENT":
            return 0.2
        return 0.5  # SUPERPOSITION — neutral

    return 0.5  # fallback
