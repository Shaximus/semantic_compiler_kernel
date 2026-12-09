"""Compact, JSON-ready public facade for hosted MCP / HTTP and mobile SDKs.

``compile_semantic_packet`` remains the canonical compile entry point and still
returns a full ``SemanticPacket``. This module adds:

- ``summary_v1(packet)`` — a stable, compact dict for tool results and
  on-device bridges. Raw input, normalized input, and ``forward_text`` are
  omitted unless explicitly opted in. ``unknowns``, ``next_questions``, and
  ``compiler_warnings`` may still carry input excerpts of up to 200 characters.
- ``compile_json(text, ...)`` — compile then return that summary.

``summary_v1`` includes additive compact score-origin groups. The full packet
holds methods and dependency lineage; neither format claims calibrated scores.
The six characterization fixtures target 3 KiB with the origin groups included.

The TIG structural weights appear in ``testimony_integrity`` whenever testimony
is present or a weight departs from the classification default; the full
classification — weights included — is always on ``packet.testimony_integrity_gate``.

This module is not imported by ``semantic_compiler.__init__``, so
``import semantic_compiler`` is unchanged.
"""

from __future__ import annotations

from typing import Any, Optional

from semantic_compiler.core.packet import SemanticPacket
from semantic_compiler.core.pipeline import compile_semantic_packet

SUMMARY_SCHEMA = "summary_v1"
_MAX_CANDIDATES = 5
_MAX_LIST_ITEMS = 5
_MAX_TEXT = 200

# Allowlist is exactly the keys that producers put on packet.contradictions
# and packet.category_errors (no fallback).
# contradictions: type, resolved (gates/contradiction_repair.py). Nested
# claim_a/claim_b/repair are omitted. ruling/law do not flow into these lists
# (measurement-gate records live on packet.measurement_integrity).
# category_errors: error, detail (core/pipeline.py detect_category_errors).
# mapping is omitted: on category-error records it is the whole mapping dict;
# on negative-isomorphism tests it is a source→target string built from input.
_RECORD_KEYS = (
    "type",
    "resolved",
    "error",
)
_RECORD_TEXT_KEYS = ("detail",)


def _enum_name(value: Any) -> Optional[str]:
    if value is None:
        return None
    name = getattr(value, "name", None)
    return name if isinstance(name, str) else str(value)


def _truncate(value: Any) -> Any:
    if isinstance(value, str) and len(value) > _MAX_TEXT:
        return value[:_MAX_TEXT]
    return value


def _compact_records(items: list[Any] | None) -> list[dict[str, Any]]:
    compact: list[dict[str, Any]] = []
    for item in list(items or [])[:_MAX_LIST_ITEMS]:
        if not isinstance(item, dict):
            compact.append({"value": _truncate(str(item))})
            continue
        row: dict[str, Any] = {}
        for key in _RECORD_KEYS:
            if key in item:
                row[key] = item[key]
        for key in _RECORD_TEXT_KEYS:
            if key in item:
                row[key] = _truncate(item[key])
                break
        compact.append(row)
    return compact


def _compact_candidates(items: list[Any] | None) -> list[dict[str, Any]]:
    compact: list[dict[str, Any]] = []
    for item in list(items or [])[:_MAX_CANDIDATES]:
        if not isinstance(item, dict):
            continue
        compact.append(
            {
                "domain": item.get("domain"),
                "score": item.get("score"),
                "confidence": item.get("confidence"),
            }
        )
    return compact


_TIG_WEIGHT_KEYS = (
    "structural_weight",
    "eligible_for_structural_gates",
    "can_establish_pattern_alone",
    "open_contradiction",
)


def _compact_testimony(gate: dict[str, Any] | None) -> Optional[dict[str, Any]]:
    if not gate:
        return None
    row: dict[str, Any] = {
        "is_testimony": gate.get("is_testimony"),
        "consistency": gate.get("consistency"),
        "isomorphism": gate.get("isomorphism"),
        "corroboration": gate.get("corroboration"),
        "composite_classification": gate.get("composite_classification"),
    }
    # TIG structural weights classify how testimony-derived evidence should be
    # weighted (advisory for hosts; the structural gates do not apply them).
    # They are included whenever testimony is present or any weight departs
    # from the classification default, so default-classified inputs keep the
    # compact facade inside its 3 KiB characterization budget.
    if gate.get("is_testimony") or any(gate.get(key) for key in _TIG_WEIGHT_KEYS):
        for key in _TIG_WEIGHT_KEYS:
            row[key] = gate.get(key)
    return row


def _risk_flags(scan: dict[str, Any] | None) -> dict[str, Any]:
    scan = scan or {}
    return {
        "quarantine_required": bool(scan.get("quarantine_required")),
        "gate_status": scan.get("gate_status"),
    }


def _compact_score_provenance(packet: SemanticPacket) -> dict[str, Any]:
    """Return static labels and known score names, never source/evidence text."""
    from semantic_compiler.core.scoring import (
        DEFAULT_SOFT_WEIGHTS, HARD_GATE_NAMES, RISK_DIMENSION_NAMES,
        SCORE_PROVENANCE_SCHEMA, ensure_score_provenance,
    )

    records = ensure_score_provenance(packet)
    known_names = set(DEFAULT_SOFT_WEIGHTS) | set(HARD_GATE_NAMES) | set(RISK_DIMENSION_NAMES) | {
        "composite_soft", "hard_gates_passed", "overall_quality",
        "coherence_composite", "values_coherence", "framework_coherence",
    }
    origins: dict[str, list[str]] = {}
    gate_evidence: dict[str, list[str]] = {}
    composites_with_defaults: list[str] = []
    composites_with_supplied: list[str] = []
    composites_with_uncertainty: list[str] = []
    allowed_status = {
        "passed", "failed", "no_findings", "insufficient_evidence",
        "not_applicable", "not_evaluated", "no_evidence", "unverified",
    }
    for name in sorted(set(records) & known_names):
        item = records[name]
        origins.setdefault(item["origin"], []).append(name)
        if name in HARD_GATE_NAMES:
            status = item.get("evidence_status", "unverified")
            if not isinstance(status, str) or status not in allowed_status:
                status = "unverified"
            gate_evidence.setdefault(status, []).append(name)
        if item["origin"] == "composite":
            if item["contains_unassessed_defaults"]:
                composites_with_defaults.append(name)
            if item["contains_unverified_supplied_values"]:
                composites_with_supplied.append(name)
            if item["contains_uncertain_inputs"]:
                composites_with_uncertainty.append(name)
    result: dict[str, Any] = {
        "schema": SCORE_PROVENANCE_SCHEMA,
        "origins": origins,
        "gate_evidence": gate_evidence,
        "composites_with_defaults": composites_with_defaults,
        "composites_with_supplied_values": composites_with_supplied,
        "composites_with_uncertain_inputs": composites_with_uncertainty,
        "other_metrics": {
            "routing_candidates": "match_and_margin_rule",
            "semantic_error_confidence": "classifier_rule",
        },
        "calibrated": False,
    }
    other_count = len(set(records) - known_names)
    if other_count:
        # Caller-defined dimension names may themselves contain input data.
        # Their values remain in the existing scores contract, but provenance
        # does not introduce another copy of those names or arbitrary metadata.
        result["other_score_count"] = other_count
    return result


def summary_v1(
    packet: SemanticPacket,
    *,
    include_raw_input: bool = False,
) -> dict[str, Any]:
    """Return a compact ``summary_v1`` dict for a compiled packet.

    By default this omits ``raw_input``, ``normalized_input``, and
    ``forward_text``. Pass ``include_raw_input=True`` to include them;
    ``forward_text`` is always present on opt-in and may be ``None``.

    ``unknowns``, ``next_questions``, and ``compiler_warnings`` may still
    carry input excerpts of up to 200 characters.
    """
    summary: dict[str, Any] = {
        "schema": SUMMARY_SCHEMA,
        "compiler": packet.compiler,
        "version": packet.version,
        "decision": _enum_name(packet.decision),
        "status": packet.status,
        "dataset_tier": _enum_name(packet.dataset_tier),
        "mode": _enum_name(packet.mode),
        "selected_target": packet.selected_target,
        "target_systems": list(packet.target_systems or []),
        "source_frames": list(packet.source_frames or []),
        "routing_candidates": _compact_candidates(packet.routing_candidates),
        "scores": dict(packet.scores or {}),
        "score_provenance": _compact_score_provenance(packet),
        "unknowns": [_truncate(item) for item in list(packet.unknowns or [])[:_MAX_LIST_ITEMS]],
        "contradictions": _compact_records(packet.contradictions),
        "category_errors": _compact_records(packet.category_errors),
        "semantic_error_class": packet.semantic_error_class,
        "semantic_error_confidence": packet.semantic_error_confidence,
        "testimony_integrity": _compact_testimony(packet.testimony_integrity_gate),
        "risk_flags": _risk_flags(packet.risk_scan),
        "needs_review": bool(packet.needs_review),
        "route_to": list(packet.route_to or []),
        "next_questions": [
            _truncate(item) for item in list(packet.next_questions or [])[:_MAX_LIST_ITEMS]
        ],
        "compiler_warnings": [
            _truncate(item) for item in list(packet.compiler_warnings or [])[:_MAX_LIST_ITEMS]
        ],
    }
    if include_raw_input:
        summary["raw_input"] = packet.raw_input
        summary["normalized_input"] = packet.normalized_input
        summary["forward_text"] = packet.forward_text
    return summary


def compile_json(
    text: str,
    registry: Any = None,
    context: Optional[dict[str, Any]] = None,
    mode: str = "AUTO",
    *,
    include_raw_input: bool = False,
) -> dict[str, Any]:
    """Compile ``text`` and return a compact ``summary_v1`` dict.

    Positional and default arguments match ``compile_semantic_packet``.
    The result is a dict (JSON-ready), not a JSON string, so hosts can
    inspect it before serializing.
    """
    packet = compile_semantic_packet(
        text, registry=registry, context=context, mode=mode
    )
    return summary_v1(packet, include_raw_input=include_raw_input)


__all__ = [
    "SUMMARY_SCHEMA",
    "compile_json",
    "summary_v1",
]
