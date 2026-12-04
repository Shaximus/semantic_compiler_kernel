"""Organ assessment: which organs does the described system have, lack or contradict?

``assess_system`` routes text to one or two organ families, observes each organ in the text,
and reports present and absent organs, the ontology pathologies that follow from absent ones,
treatments, and incoherences (an organ that exists although something it depends on does not).

Everything here is lexical evidence read from the supplied text. It is not calibrated, does not
inspect code, and treats a silent text as unobserved, never as proof of absence.
"""
from __future__ import annotations

from typing import Any

from semantic_compiler.expansion.advisor.improvements import remediation_for
from semantic_compiler.expansion.organs.catalog import FAMILIES
from semantic_compiler.expansion.organs.model import PRIORITY_WEIGHT, Organ, OrganFamily
from semantic_compiler.expansion.organs.observer import (
    STATUSES,
    Prepared,
    observe_organ,
    prepare,
    term_occurs,
)

SCHEMA = "organ_assessment_v1"
BASIS = (
    "lexical evidence: terms and negations read from the supplied text against a reference organ catalog; "
    "no code inspection, no execution, no probabilities"
)
LIMITS = (
    "Absence of a mention in the text is not evidence of absence in the system: MISSING means unobserved. "
    "ABSENT_CONFIRMED means the text itself says the organ is absent or only planned. The catalog is a "
    "reference set, not an exhaustive standard, and lexical_coverage is not a calibrated score."
)
_ROUTE_MIN_SCORE = 2
_MAX_FAMILIES = 2


def _score_family(prepared: Prepared, family: OrganFamily) -> tuple[int, list[str]]:
    strong = term_occurs(prepared, family.strong_terms)
    weak = term_occurs(prepared, family.route_terms)
    return 2 * len(strong) + len(weak), strong + weak


def select_families(prepared: Prepared, requested: str) -> tuple[list[str], dict[str, int]]:
    scores: dict[str, int] = {}
    if requested != "AUTO":
        if requested not in FAMILIES:
            raise ValueError(f"unknown family {requested!r}; valid: AUTO, {', '.join(sorted(FAMILIES))}")
        return [requested], scores
    for fid, family in FAMILIES.items():
        if fid != "generic_service":
            scores[fid] = _score_family(prepared, family)[0]
    ranked = sorted((s, fid) for fid, s in scores.items() if s >= _ROUTE_MIN_SCORE)
    ranked.sort(key=lambda t: (-t[0], t[1]))
    if not ranked:
        return ["generic_service"], scores
    chosen = [ranked[0][1]]
    for score, fid in ranked[1:_MAX_FAMILIES]:
        if score * 2 >= ranked[0][0]:
            chosen.append(fid)
    return chosen, scores


def _prognosis(organs: list[dict[str, Any]]) -> str:
    def has(priority: str, *statuses: str) -> bool:
        return any(o["priority"] == priority and o["status"] in statuses for o in organs)

    if has("P0", "ABSENT_CONFIRMED"):
        return "critical"
    if has("P0", "MISSING", "CONFLICTING") or has("P1", "ABSENT_CONFIRMED", "CONFLICTING"):
        return "at_risk"
    if any(o["status"] == "MISSING" for o in organs):
        return "unobserved_gaps"
    return "no_gaps_found"


def _assess_family(prepared: Prepared, family: OrganFamily) -> dict[str, Any]:
    organs: list[dict[str, Any]] = []
    by_id: dict[str, dict[str, Any]] = {}
    for organ in family.organs:
        obs = observe_organ(prepared, organ)
        record = {
            "organ_id": organ.organ_id,
            "name": organ.name,
            "priority": organ.priority,
            "medical_map": organ.medical_map,
            "status": obs["status"],
            "matched_evidence": obs["matched_evidence"],
            "cues": obs["cues"],
            "excerpt": obs["excerpt"],
        }
        organs.append(record)
        by_id[organ.organ_id] = record

    organ_index = {o.organ_id: o for o in family.organs}
    order = {"P0": 0, "P1": 1, "P2": 2}

    risks: list[dict[str, Any]] = []
    for record in organs:
        if record["status"] not in ("ABSENT_CONFIRMED", "MISSING"):
            continue
        organ: Organ = organ_index[record["organ_id"]]
        risks.append({
            "organ_id": organ.organ_id,
            "name": organ.name,
            "priority": organ.priority,
            "medical_map": organ.risk_concept,
            "failure_modes": list(organ.guards),
            "basis": "stated_absent" if record["status"] == "ABSENT_CONFIRMED" else "not_observed",
            "evidence": record["excerpt"],
            "treatment": organ.remediation,
            "ontology_treatment": remediation_for(organ.risk_concept),
        })
    risks.sort(key=lambda r: (order[r["priority"]], r["basis"] != "stated_absent", r["organ_id"]))

    treatments = [
        {"organ_id": r["organ_id"], "priority": r["priority"], "basis": r["basis"],
         "action": r["treatment"], "ontology_treatment": r["ontology_treatment"]}
        for r in risks
    ]

    incoherences: list[dict[str, Any]] = []
    for record in organs:
        if record["status"] not in ("PRESENT", "CONFLICTING"):
            continue
        for dep in organ_index[record["organ_id"]].requires:
            dep_status = by_id[dep]["status"]
            if dep_status in ("ABSENT_CONFIRMED", "MISSING"):
                incoherences.append({
                    "organ_id": record["organ_id"],
                    "requires": dep,
                    "dependency_status": dep_status,
                    "detail": (
                        f"{record['name']} is described but depends on {by_id[dep]['name']}, "
                        f"which the text {'says is absent' if dep_status == 'ABSENT_CONFIRMED' else 'does not mention'}"
                    ),
                })

    applicable = [o for o in organs if o["status"] != "NOT_APPLICABLE"]
    total = sum(PRIORITY_WEIGHT[o["priority"]] for o in applicable)
    covered = sum(PRIORITY_WEIGHT[o["priority"]] for o in applicable if o["status"] == "PRESENT")
    by_status = {s: sum(1 for o in organs if o["status"] == s) for s in STATUSES}
    return {
        "family": family.family_id,
        "name": family.name,
        "templates": list(family.templates),
        "organs": organs,
        "summary": {
            "applicable": len(applicable),
            "by_status": by_status,
            "lexical_coverage": round(covered / total, 3) if total else 0.0,
            "p0_unresolved": [o["organ_id"] for o in applicable if o["priority"] == "P0" and o["status"] != "PRESENT"],
        },
        "prognosis": _prognosis(organs),
        "pathology_risks": risks,
        "treatments": treatments,
        "incoherences": incoherences,
    }


def assess_system(text: str, family: str = "AUTO") -> dict[str, Any]:
    """Assess ``text`` against the organ catalog.

    ``family`` is ``AUTO`` (route by vocabulary, falling back to ``generic_service``) or a key of
    ``FAMILIES``. Raises ``ValueError`` for empty or non-string text and for an unknown family.
    """
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    if not text.strip():
        raise ValueError("text must not be empty")
    import semantic_compiler

    prepared = prepare(text)
    selected, scores = select_families(prepared, family)
    return {
        "schema": SCHEMA,
        "compiler": "Reflexion Semantic Compiler",
        "version": semantic_compiler.__version__,
        "calibrated": False,
        "basis": BASIS,
        "limits": LIMITS,
        "family_selection": {"requested": family, "scores": scores, "selected": selected},
        "assessments": [_assess_family(prepared, FAMILIES[fid]) for fid in selected],
    }
