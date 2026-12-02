"""Validate the independently generated public coherence derivative.

Usage: validate.py [proposed_entries] --repo <public checkout>
An explicit legacy positional repository argument remains accepted.
"""
import argparse
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "common")]
from candidate_checks import Validator, load_reference, json_fingerprint, strict_json_loads  # noqa: E402
from definitions import DEFINITIONS, REVISION  # noqa: E402
from generate import AGGREGATE, INDEX, build_entries, build_index, default_repo, index_counts  # noqa: E402
import fixtures as F  # noqa: E402


def validate(out_dir, repo_dir):
    template, exemplar, manifest = load_reference(repo_dir)
    v = Validator(F.ALL, template, exemplar, manifest,
                  evidence_statuses=("REPRODUCED_OUTSIDE_COMPILER", "NOT_RUN"), case_status_computed="REPRODUCED_OUTSIDE_COMPILER")
    entries = v.check_bundle(out_dir, AGGREGATE, INDEX, index_counts)
    v.ok([e["metadata"]["entry_id"] for e in entries] == [d["entry_id"] for d in DEFINITIONS], "public candidate identity or coverage differs")
    for e in entries:
        md, ext = e["metadata"], e["v2_extensions"]
        v.ok(md["entry_revision"] == REVISION and md.get("publication_scope") == "SOURCE_MINIMIZED_PUBLIC_DERIVATIVE",
             f"{md['entry_id']}: public revision or publication scope differs")
        for c in ext["review_cases"]:
            v.ok(c.get("execution_status") == "NOT_RUN_IN_COMPILER" and c.get("actual_compiler_result") is None,
                 f"{c['case_id']}: a semantic compiler result is claimed")
            scope = c.get("evidence_scope", {})
            v.ok(scope.get("method") == ("NUMERICAL_ILLUSTRATION" if c["evidence"] is not None else "NOT_EXECUTED")
                 and isinstance(scope.get("computation_covers"), str) and bool(scope["computation_covers"].strip()),
                 f"{c['case_id']}: numerical evidence scope missing or inconsistent")
            v.ok(all(scope.get(key) is False for key in ("full_semantic_expectation_executed", "compiler_case_executed",
                                                        "empirical_agent_validation", "external_artifact_validated")),
                 f"{c['case_id']}: numerical evidence promoted beyond its scope")
    expected = build_entries(repo_dir, {name: v.fresh(name) for name in F.ALL})
    for actual, fresh in zip(entries, expected):
        v.ok(json_fingerprint(actual) == json_fingerprint(fresh),
             f"{actual['metadata']['entry_id']}: entry differs from the public technical definitions")
    index = strict_json_loads((pathlib.Path(out_dir) / INDEX).read_text(encoding="utf-8"), INDEX)
    v.ok(json_fingerprint(index) == json_fingerprint(build_index(expected)), "index differs from public definitions")
    return v, entries


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entries", nargs="?", type=pathlib.Path, default=HERE.parent / "proposed_entries")
    parser.add_argument("legacy_repo", nargs="?", type=pathlib.Path, help=argparse.SUPPRESS)
    parser.add_argument("--repo", type=pathlib.Path)
    args = parser.parse_args()
    if args.repo and args.legacy_repo:
        parser.error("use --repo or the legacy repository argument, not both")
    repo = args.repo or args.legacy_repo or default_repo()
    if repo is None:
        parser.error("repository not found; pass --repo")
    v, entries = validate(args.entries, repo)
    print(f"{len(entries)} entries; {v.checks} checks passed; {v.recomputed_records} record and {v.recomputed_cases} case projections recomputed; no semantic cases executed")
