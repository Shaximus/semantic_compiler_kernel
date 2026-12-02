"""Generate the public coherence derivative from public definitions and fixtures.

Usage: generate.py --repo <public checkout> [--output <directory>]
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "common")]
from candidate_checks import make_evidence  # noqa: E402
from public_entry import blank_candidate, STAMP  # noqa: E402
from definitions import DEFINITIONS, PUBLIC_SOURCES, REVISION  # noqa: E402
import fixtures as F  # noqa: E402

AGGREGATE = "ALL_COHERENCE_CANDIDATES.jsonl"
INDEX = "INDEX.json"
BASIS = "Seeded numerical illustration from declared public inputs; outside the semantic compiler."


def default_repo():
    if os.environ.get("SC_REPO"):
        return pathlib.Path(os.environ["SC_REPO"]).resolve()
    for root in HERE.parents:
        if (root / "calibration_output/compiled_entries/manifest.json").is_file():
            return root
    return None


def scope(computation, limits, computed):
    return {"method": "NUMERICAL_ILLUSTRATION" if computed else "NOT_EXECUTED",
            "computation_covers": computation, "limitations": list(limits),
            "full_semantic_expectation_executed": False, "compiler_case_executed": False,
            "empirical_agent_validation": False, "external_artifact_validated": False}


def build_entries(repo, outputs=None):
    outputs = outputs if outputs is not None else {name: fn() for name, fn in F.ALL.items()}
    entries = []
    for definition in DEFINITIONS:
        e = blank_candidate(definition, repo)
        label = definition["label"]
        e["metadata"]["source"] = "Public technical definitions, algebraic constructions and declared numerical illustrations."
        e["metadata"]["evidence_scope"] = "Conditional numerical projections only; semantic expectations, deployed agents and external artifacts are not validated."
        claims = e["analysis"]["claims"]
        for number, text in enumerate(definition["principles"], 2):
            cid = f"CLM-{label}-{number:03d}"
            source_report = label == "ICI-C06" and number >= 4
            claims.append({"claim_id": cid, "text": text, "claim_type": "CANDIDATE_STRUCTURAL_RELATION", "confidence": None,
                           "layers": [{"layer": "PUBLIC_RESEARCH" if source_report else "PUBLIC_TECHNICAL_DEFINITION",
                                       "grade": "UNGRADED", "text": "Public references in source_provenance." if source_report else "build/definitions.py; bounded mathematical or design statement."}],
                           "residuals": list(definition["limits"]), "label": cid, "tig_grade": "UNGRADED"})
        e["analysis"]["entities"] = [{"entity_id": f"ENT-{label}-{i:02d}", "name": name,
                                      "type": "STRUCTURAL_ELEMENT", "role": "declared model component"}
                                     for i, name in enumerate(definition["components"], 1)]
        skeleton = e["structural_skeleton"]
        skeleton.update(objects=list(definition["components"]), boundaries=list(definition["limits"]),
                        inputs=["declared model parameters"], outputs=["conditional numerical projections", "unexecuted semantic expectations"],
                        flows=["declared input -> model computation -> scoped result"],
                        failure_modes=[definition["failure"]], hidden_states=["unmeasured real-system outcomes"],
                        extraction_warnings=["This public specification is not an extracted observation or a historical review record."])
        skeleton["metrics"].update(actor_count=0, object_count=len(definition["components"]), relationship_count=0,
                                    boundary_count=len(definition["limits"]), loop_count=0, failure_mode_count=1)
        e["translations"]["failure_modes"] = [{"source_failure": definition["failure"],
                                                "target_failure": "The inference exceeds the declared evidence scope.", "confidence": None}]
        e["isomorphism_analysis"]["mappings"][0]["breaks"] = list(definition["limits"])
        ext = e["v2_extensions"]
        records, cases = ext["dv_spec_records"], ext["review_cases"]
        for number, check in enumerate(definition["checks"], 1):
            evidence = make_evidence(outputs, check["fixture"], check["keys"], BASIS)
            evidence_scope = scope(check["scope"], definition["limits"], True)
            records.append({"record_id": f"REC-{label}-{number:02d}", "source": f"build/fixtures.py::{check['fixture']}",
                            "locator": "Declared function and stored projection keys", "claim_class": "MATHEMATICAL_PROPERTY",
                            "relation_mapped": "declared numerical inputs -> scoped computed quantities",
                            "preserved_property": check["expectation"], "counterexample": definition["failure"],
                            "scope": check["scope"], "test_result": evidence, "evidence_scope": evidence_scope,
                            "origin": "PUBLIC_TECHNICAL_DEFINITION"})
            cases.append({"case_id": f"CASE-{label}-{number:02d}", "name": f"Illustrative {check['fixture']} projection {number}",
                          "change_or_input": check["scope"], "expected": check["expectation"],
                          "status": "REPRODUCED_OUTSIDE_COMPILER", "evidence": evidence, "evidence_scope": evidence_scope,
                          "execution_status": "NOT_RUN_IN_COMPILER", "actual_compiler_result": None,
                          "origin": "PUBLIC_NUMERICAL_ILLUSTRATION"})
        number = len(records) + 1
        records.append({"record_id": f"REC-{label}-{number:02d}", "source": "build/definitions.py",
                        "locator": label, "claim_class": "NORMATIVE_CONSTRAINT", "relation_mapped": definition["summary"],
                        "preserved_property": "The model's assumptions, result scope and independent authorization boundaries.",
                        "counterexample": definition["failure"], "scope": "Proposed assessment rule; no semantic implementation tested.",
                        "test_result": {"status": "NOT_RUN", "note": "This design criterion is not executed by the numerical fixtures."},
                        "evidence_scope": scope("No semantic policy execution supplied.", definition["limits"], False),
                        "origin": "PUBLIC_TECHNICAL_DEFINITION"})
        case_def = definition["unexecuted_case"]
        cases.append({"case_id": f"CASE-{label}-{len(cases)+1:02d}", "name": "Independent public semantic specification",
                      "change_or_input": case_def["input"], "expected": case_def["expected"], "status": "NOT_RUN", "evidence": None,
                      "evidence_scope": scope("A proposed semantic expectation; no compiler or production execution supplied.", definition["limits"], False),
                      "execution_status": "NOT_RUN_IN_COMPILER", "actual_compiler_result": None, "origin": "PUBLIC_SEMANTIC_SPECIFICATION"})
        if "source_report" in definition:
            report = definition["source_report"]
            source = PUBLIC_SOURCES[report["source"]]
            records.append({"record_id": f"REC-{label}-{len(records)+1:02d}", "source": source["url"], "locator": source["locator"],
                            "claim_class": "EMPIRICAL_RESULT", "relation_mapped": "specified arrangement -> reported packing fraction",
                            "preserved_property": "Keep the study system, comparator and reported outcome together.",
                            "counterexample": "Treating aperiodicity as an automatic packing advantage.", "scope": report["scope"],
                            "test_result": {"status": "NOT_RUN", "note": "Published source report; this package does not rerun the simulation."},
                            "reported_by_source": {"url": source["url"], "claim": report["claim"]},
                            "evidence_scope": scope("Public literature attribution only.", definition["limits"], False),
                            "origin": "PUBLIC_RESEARCH_REPORT"})
        e["outputs"].update(guardrails=["Use the result only under its declared assumptions.",
                                       "Numerical illustration does not execute the semantic acceptance criterion.",
                                       "A score or model result does not create permission to act."],
                            uncertainty_statement="Ungraded. " + " ".join(definition["limits"]),
                            correction="Standalone public technical definition; no claim to validate an external artifact.")
        entries.append(e)
    return entries


def index_counts(e):
    ext = e["v2_extensions"]
    return {"claims": len(e["analysis"]["claims"]), "records": len(ext["dv_spec_records"]),
            "records_computed": sum(r["test_result"]["status"] == "COMPUTED" for r in ext["dv_spec_records"]),
            "review_cases": len(ext["review_cases"]),
            "review_cases_computed": sum(c["evidence"] is not None for c in ext["review_cases"]),
            "semantic_cases_executed": 0}


def build_index(entries):
    return {"generated": STAMP, "status": "PROPOSED_UNGRADED", "revision": REVISION,
            "publication_scope": "SOURCE_MINIMIZED_PUBLIC_DERIVATIVE",
            "entries": [{"entry_id": e["metadata"]["entry_id"], "label": e["metadata"]["local_label"],
                         "title": e["metadata"]["title"], "entry_revision": REVISION, **index_counts(e)} for e in entries],
            "fixtures": sorted(F.ALL)}


def write_bundle(output, repo):
    output = pathlib.Path(output)
    output.mkdir(parents=True, exist_ok=True)
    entries = build_entries(repo)
    render = lambda value: json.dumps(value, ensure_ascii=False, allow_nan=False)
    for e in entries:
        (output / f"{e['metadata']['entry_id']}.jsonl").write_text(render(e) + "\n", encoding="utf-8")
    (output / AGGREGATE).write_text("".join(render(e) + "\n" for e in entries), encoding="utf-8")
    (output / INDEX).write_text(json.dumps(build_index(entries), ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return entries


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=pathlib.Path, help="Public repository checkout supplying schema key order and canonical reference IDs")
    parser.add_argument("--output", "--out", dest="output", type=pathlib.Path, default=HERE.parent / "proposed_entries")
    args = parser.parse_args()
    repo = args.repo or default_repo()
    if repo is None:
        parser.error("repository not found; pass --repo")
    entries = write_bundle(args.output, repo)
    totals = {key: sum(index_counts(e)[key] for e in entries) for key in index_counts(entries[0])}
    print(json.dumps({"entries": len(entries), "revision": REVISION, **totals}, sort_keys=True))
