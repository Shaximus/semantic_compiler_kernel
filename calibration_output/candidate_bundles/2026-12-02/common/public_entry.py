"""Build a blank public candidate without copying any exemplar source prose.

The repository's existing public records supply key order, department names and
gate names only. All values and claims below are newly declared defaults.
"""
from __future__ import annotations

from copy import deepcopy

from candidate_checks import load_reference


PUBLIC_SCOPE = "SOURCE_MINIMIZED_PUBLIC_DERIVATIVE"
REVISION = "0.2.2rc1"
STAMP = "2026-12-02T00:00:00Z"  # Deterministic release date, not an execution timestamp.


def blank_candidate(definition, repo):
    """Create an ungraded scaffold from explicit public definition fields.

    Required: entry_id, label, title, summary, domain, tags, cross_references.
    Optional: revision, source_definition (relative path), source_provenance.
    The caller supplies DV records, review cases and more detailed statements.
    """
    template, exemplar, manifest = load_reference(repo)
    refs = list(definition["cross_references"])
    if not set(refs) <= manifest:
        raise ValueError("candidate cross-reference is absent from the current public manifest")
    label = definition["label"]
    revision = definition.get("revision", REVISION)
    source = definition.get("source_definition", "build/definitions.py")
    values = {
        "entry_id": definition["entry_id"], "title": definition["title"], "version": "3.5.0",
        "source": "Public technical definitions, generic chart tables and declared synthetic fixtures.",
        "timestamp": STAMP, "compiler_mode": "UNIVERSAL_DECOMPRESSION", "tags": list(definition["tags"]),
        "domain_primary": definition["domain"], "domain_secondary": [],
        "framework": "Systemic Isomorphic Invariants", "cross_references": refs,
        "patch_type": "NEW_ENTRY_CANDIDATE", "entry_type": "public_structural_candidate",
        "entry_revision": revision, "source_draft": source, "home_domain": definition["domain"],
        "evidence_scope": "Declared fixture outputs only; no semantic compiler grade or real-world validation.",
        "status": "PROPOSED_UNGRADED", "runtime_loaded": False, "gold_awarded": False,
        "pending_deliberation": True, "deliberation_status": "PROPOSED_UNGRADED",
        "cross_reference_resolution": {r: {"status": "RESOLVED", "note": "Listed in the current public manifest."} for r in refs},
        "candidate_cross_references": [],
        "self_grade": {"dataset_tier": "NONE", "isomorphism_quality": None, "gates": {},
                       "note": "No grade or gate evaluation is claimed."},
    }
    if set(values) != set(exemplar["metadata"]):
        raise ValueError("public exemplar metadata shape changed; review the candidate scaffold")
    metadata = {k: values[k] for k in exemplar["metadata"]}
    metadata.update(local_label=label, publication_scope=PUBLIC_SCOPE,
                    revision_history=[{"revision": revision, "date": "2026-12-02",
                                       "changes": ["New public derivative generated from public definitions."]}])
    claim_id = f"CLM-{label}-001"
    claims = [{"claim_id": claim_id, "text": definition["summary"],
               "claim_type": "CANDIDATE_STRUCTURAL_RELATION", "confidence": None,
               "layers": [{"layer": "PROPOSED_DESIGN", "grade": "UNGRADED", "text": source}],
               "residuals": ["A proposed structural relation is not an empirical result."],
               "label": claim_id, "tig_grade": "UNGRADED"}]
    skeleton = {k: [] for k in exemplar["structural_skeleton"]}
    skeleton["metrics"] = {k: None for k in exemplar["structural_skeleton"].get("metrics", {})}
    skeleton["extraction_warnings"] = ["Public candidate specification; no automatic source reconstruction."]
    payload = {
        "input": definition["summary"], "metadata": metadata,
        "analysis": {"claims": claims, "entities": [], "relationships": []},
        "structural_skeleton": skeleton,
        "translations": {"nouns": [], "functions": [], "relationships": [], "failure_modes": []},
        "functional_departments": [{"department": d["department"], "state": "NOT_ASSESSED",
                                     "implication": "Not assessed in this proposed entry."}
                                    for d in exemplar["functional_departments"]],
        "gates": {k: {"applicable": None, "passed": None, "score": None,
                       "reason": "Not assessed.", "evidence_ids": []} for k in exemplar["gates"]},
        "isomorphism_quality": {"score": None, "method": "PENDING_INDEPENDENT_REVIEW",
                                "hard_gate_passed": False, "confidence": None, "explanation": "No grade claimed."},
        "dataset_value": {k: None for k in exemplar["dataset_value"]},
        "semantic_quality_tier": "UNASSESSED", "dataset_utility_tier": "NONE", "dataset_tier": "NONE",
        "training_ready": False, "tier_reasons": ["Proposed, ungraded research candidate."],
        "isomorphism_analysis": {"mappings": [{"source": source, "target": definition["title"],
              "mapping_class": "CANDIDATE_STRUCTURAL_ANALOGY", "preserved_relations": [definition["summary"]],
              "breaks": ["Structural correspondence does not establish causation, permission or empirical validity."]}]},
        "v2_extensions": {"dv_spec_records": [], "review_cases": [],
              "source_provenance": deepcopy(definition.get("source_provenance", {
                  "publication_scope": PUBLIC_SCOPE, "definition": source,
                  "synthetic_examples_are_not_observations": True})),
              "deliberation": {"status": "PROPOSED_UNGRADED", "questions": [
                  "Which semantic acceptance criteria remain unexecuted?",
                  "What evidence would falsify or bound the proposed relation?"]}},
        "outputs": {"literal_translation": definition["summary"], "public_translation": definition["summary"],
                    "executive_translation": "Proposed structural candidate; no grade, training admission or operational authorization.",
                    "guardrails": ["Fixture outputs do not execute natural-language acceptance criteria."],
                    "uncertainty_statement": "Ungraded. Numerical outputs are conditional on declared inputs.",
                    "open_questions": ["Independent semantic evaluation remains outstanding."],
                    "correction": "Public definitions and synthetic examples are not historical source records."},
        "training_payloads": {},
    }
    if set(payload) != set(template):
        raise ValueError("public compiled template shape changed; review the candidate scaffold")
    return {k: payload[k] for k in template}
