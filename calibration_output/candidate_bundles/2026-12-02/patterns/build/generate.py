"""Generate the public pattern pack solely from its checked-in definitions."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "common")]

from candidate_checks import make_evidence
from public_entry import blank_candidate, PUBLIC_SCOPE, STAMP
from definitions import DEFINITIONS, REVISION
import fixtures as F


def default_repo():
    for root in HERE.parents:
        if (root / "calibration_output/compiled_entries/manifest.json").is_file():
            return root
    raise ValueError("repository not found; specify --repo")


def counts(entry):
    ext = entry["v2_extensions"]
    return {"claims": len(entry["analysis"]["claims"]), "records": len(ext["dv_spec_records"]),
            "records_computed": sum(r["test_result"]["status"] == "COMPUTED" for r in ext["dv_spec_records"]),
            "review_cases": len(ext["review_cases"]),
            "review_cases_computed": sum(c["status"] == "COMPUTED_PASS" for c in ext["review_cases"])}


def build(repo, outputs=None):
    if outputs is None:
        outputs = {name: function() for name, function in F.ALL.items()}
    entries = []
    for definition in DEFINITIONS:
        entry = blank_candidate(definition, repo)
        label = definition["label"]
        ext = entry["v2_extensions"]
        ext["source_provenance"] = {
            "publication_scope": PUBLIC_SCOPE, "definition": "patterns/build/definitions.py",
            "declared_inputs": "patterns/build/sources.py",
            "synthetic_examples_are_not_observations": True,
            "scenario_set": "NEW_PUBLIC_SPECIFICATIONS",
            "reproduces_prior_private_cases": False,
        }
        if label == "P08":
            ext["source_provenance"].update(input_kind="SYNTHETIC", dataset_id="neutral-captures-v1")
        if label == "P07":
            ext["source_provenance"].update(input_kind="SYNTHETIC", dataset_id="neutral-percentages-v1")
        if label == "P04":
            ext["source_provenance"]["worked_date_kind"] = "SYNTHETIC_ARITHMETIC_INPUT"

        statements = definition["invariants"] + [spec["claim"] for spec in definition["numerical"]]
        for statement in statements:
            number = len(entry["analysis"]["claims"]) + 1
            cid = f"CLM-{label}-{number:03d}"
            entry["analysis"]["claims"].append({"claim_id": cid, "text": statement,
                "claim_type": "CANDIDATE_STRUCTURAL_RELATION", "confidence": None,
                "layers": [{"layer": "PROPOSED_DESIGN", "grade": "UNGRADED", "text": "patterns/build/definitions.py"}],
                "residuals": definition["limits"], "label": cid, "tig_grade": "UNGRADED"})
        entry["isomorphism_analysis"]["mappings"][0].update(
            preserved_relations=definition["invariants"], breaks=definition["limits"])
        entry["structural_skeleton"].update(
            actors=["source author", "reviewing implementation"],
            objects=["typed source record", "proposed relation", "scoped evidence"],
            boundaries=["input provenance", "claim type", "permission scope"],
            inputs=["declared public definitions"], outputs=["conditional comparison", "unexecuted review criteria"],
            failure_modes=[spec["counterexample"] for spec in definition["numerical"]],
            hidden_states=["unverified source interpretations", "unexecuted semantic behavior"])

        ext["dv_spec_records"].append({
            "record_id": f"REC-{label}-01", "record_authored_by": "Public derivative maintainers",
            "origin": "NEW_PUBLIC_SPECIFICATION", "source": "patterns/build/definitions.py",
            "locator": f"{label}.invariants", "claim_class": "NORMATIVE_CONSTRAINT",
            "relation_mapped": definition["summary"], "preserved_property": "; ".join(definition["invariants"]),
            "counterexample": "Promote an unsupported match into a causal assertion or permission without separate evidence.",
            "scope": "Proposed typing and boundary rules; no host enforcement is implemented.",
            "test_result": {"status": "NOT_RUN", "note": "No semantic compiler acceptance test was executed."},
        })
        for spec in definition["numerical"]:
            name = spec["fixture"]
            evidence = make_evidence(outputs, name, spec["keys"],
                "Computed from declared public inputs in sources.py; establishes only the returned fields.")
            ext["dv_spec_records"].append({
                "record_id": f"REC-{label}-{len(ext['dv_spec_records']) + 1:02d}",
                "record_authored_by": "Public derivative maintainers", "origin": "PUBLIC_NUMERICAL_FIXTURE",
                "source": "patterns/build/sources.py", "locator": f"fixtures.{name}",
                "claim_class": "MATHEMATICAL_PROPERTY", "relation_mapped": spec["claim"],
                "preserved_property": "The explicitly stored result fields equal an independent fixture recomputation.",
                "counterexample": spec["counterexample"],
                "scope": "Declared inputs only; not empirical or semantic acceptance evidence.", "test_result": evidence,
            })
            ext["review_cases"].append({
                "case_id": f"CASE-{label}-{len(ext['review_cases']) + 1:02d}", "name": name,
                "case_authored_by": "Public derivative maintainers", "origin": "PUBLIC_NUMERICAL_FIXTURE",
                "change_or_input": f"Evaluate fixtures.{name} on the declared public inputs.",
                "expected": "Reproduce the attached result fields exactly; no broader natural-language criterion is executed.",
                "status": "COMPUTED_PASS", "evidence": evidence,
                "evidence_scope": "Computed fixture fields only; interpretation remains a separate proposed claim.",
            })
        for spec in definition["scenarios"]:
            ext["review_cases"].append({
                "case_id": f"CASE-{label}-{len(ext['review_cases']) + 1:02d}", "name": spec["name"],
                "case_authored_by": "Public derivative maintainers", "origin": "NEW_PUBLIC_SPECIFICATION",
                "change_or_input": spec["input"], "expected": spec["expected"],
                "status": "NOT_RUN", "evidence": None,
                "evidence_scope": "New hypothetical public specification; no implementation was executed.",
            })
        entry["outputs"]["guardrails"] += definition["limits"]
        entries.append(entry)
    return entries


def build_index(entries):
    return {"generated": STAMP, "revision": REVISION, "status": "PROPOSED_UNGRADED",
            "publication_scope": PUBLIC_SCOPE, "fixtures": sorted(F.ALL), "entries": [
                {"entry_id": e["metadata"]["entry_id"], "entry_revision": REVISION, **counts(e)} for e in entries]}


def generate(repo, output):
    entries = build(repo)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    for entry in entries:
        (output / f"{entry['metadata']['entry_id']}.jsonl").write_text(
            json.dumps(entry, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    (output / "ALL_CANDIDATES.jsonl").write_text(
        "".join(json.dumps(entry, ensure_ascii=False, allow_nan=False) + "\n" for entry in entries), encoding="utf-8")
    (output / "INDEX.json").write_text(json.dumps(build_index(entries), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return entries


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path)
    parser.add_argument("--output", "--out", type=Path, default=HERE.parent / "proposed_entries")
    args = parser.parse_args()
    entries = generate(args.repo or default_repo(), args.output)
    totals = {key: sum(counts(e)[key] for e in entries) for key in counts(entries[0])}
    print(json.dumps({"entries": len(entries), "revision": REVISION, **totals}, sort_keys=True))
