"""Validate the minimized public pattern pack against the current repository."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "common")]

from candidate_checks import Validator, load_reference, json_fingerprint, strict_json_loads
from public_entry import PUBLIC_SCOPE
from definitions import REVISION
from generate import build, build_index, counts, default_repo as discover_repo
import fixtures as F


def default_repo():
    return Path(os.environ["SC_REPO"]) if os.environ.get("SC_REPO") else discover_repo()


def validate(out_dir, repo_dir):
    template, exemplar, manifest = load_reference(repo_dir)
    validator = Validator(F.ALL, template, exemplar, manifest,
                          evidence_statuses=("COMPUTED_PASS", "NOT_RUN"), case_status_computed="COMPUTED_PASS")
    entries = validator.check_bundle(out_dir, "ALL_CANDIDATES.jsonl", "INDEX.json", counts)
    validator.ok([e["metadata"]["entry_id"] for e in entries] == [f"PC-20261202-P{i:02d}" for i in range(1, 11)],
                 "public pattern entry set differs")
    for entry in entries:
        md, ext = entry["metadata"], entry["v2_extensions"]
        label = md["local_label"]
        validator.ok(md["entry_revision"] == REVISION and md.get("publication_scope") == PUBLIC_SCOPE,
                     f"{label}: public revision or scope differs")
        p = ext["source_provenance"]
        validator.ok(p.get("publication_scope") == PUBLIC_SCOPE
                     and p.get("synthetic_examples_are_not_observations") is True
                     and p.get("reproduces_prior_private_cases") is False
                     and p.get("scenario_set") == "NEW_PUBLIC_SPECIFICATIONS",
                     f"{label}: public provenance differs")
        validator.ok("original_case_reconciliation" not in ext and "original_case_source" not in ext,
                     f"{label}: private source correspondence is outside this public derivative")
        if label in ("P07", "P08"):
            dataset_id = "neutral-percentages-v1" if label == "P07" else "neutral-captures-v1"
            validator.ok(p.get("input_kind") == "SYNTHETIC" and p.get("dataset_id") == dataset_id,
                         f"{label}: synthetic input provenance differs")
        if label == "P04":
            validator.ok(p.get("worked_date_kind") == "SYNTHETIC_ARITHMETIC_INPUT",
                         f"{label}: worked date provenance differs")
        for case in ext["review_cases"]:
            cid = case["case_id"]
            expected_origin = "PUBLIC_NUMERICAL_FIXTURE" if case["status"] == "COMPUTED_PASS" else "NEW_PUBLIC_SPECIFICATION"
            validator.ok(case.get("origin") == expected_origin and case.get("case_authored_by") == "Public derivative maintainers",
                         f"{cid}: public scenario provenance differs")
            validator.ok(isinstance(case.get("evidence_scope"), str) and case["evidence_scope"].strip(),
                         f"{cid}: evidence scope missing")
    expected = build(repo_dir, {name: validator.fresh(name) for name in F.ALL})
    for actual, fresh in zip(entries, expected):
        validator.ok(json_fingerprint(actual) == json_fingerprint(fresh),
                     f"{actual['metadata']['entry_id']}: entry differs from the public technical definitions")
    index = strict_json_loads((Path(out_dir) / "INDEX.json").read_text(encoding="utf-8"), "INDEX.json")
    validator.ok(json_fingerprint(index) == json_fingerprint(build_index(expected)),
                 "index differs from public definitions")
    return validator, entries


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entries", nargs="?", type=Path, default=HERE.parent / "proposed_entries")
    parser.add_argument("--repo", type=Path)
    args = parser.parse_args()
    v, entries = validate(args.entries, args.repo or default_repo())
    print(f"{len(entries)} entries, {v.checks} checks passed; recomputed {v.recomputed_records} record results and {v.recomputed_cases} case results")
