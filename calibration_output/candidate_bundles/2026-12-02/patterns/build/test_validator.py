"""Public-pack corruption tests: result integrity, types and synthetic provenance."""
import json
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "common")]
from candidate_checks import ValidationError, Validator, canonical, json_fingerprint, strict_json_loads
import mutation_tools as M
from validate import validate, default_repo

BUNDLE = HERE.parent / "proposed_entries"
REPO = default_repo()
AGG, IDX = "ALL_CANDIDATES.jsonl", "INDEX.json"
P04, P05, P08 = (f"PC-20261202-{p}" for p in ("P04", "P05", "P08"))


def record(entry, number):
    return entry["v2_extensions"]["dv_spec_records"][number - 1]


def case(entry, number):
    return entry["v2_extensions"]["review_cases"][number - 1]


def duplicate_key(tmp):
    path = tmp / f"{P04}.jsonl"
    path.write_text('{"duplicate_probe":1,"duplicate_probe":2,' + path.read_text()[1:])


def overflow_number(tmp):
    M.edit(tmp, P04, lambda e: e["metadata"].update(probe=float("nan")), AGG)
    for path in (tmp / f"{P04}.jsonl", tmp / AGG):
        path.write_text(path.read_text().replace('"probe": NaN', '"probe": 1e400'))


PROBES = {
    "aggregate_payload": (lambda t: M.edit(t, P04, lambda e: e.update(input="altered"), AGG, in_file=False), "aggregate record differs"),
    "record_puzzle_999": (lambda t: M.edit(t, P04, lambda e: record(e, 2)["test_result"]["result"].update(two_diamonds=999), AGG), "stored result differs"),
    "case_puzzle_999": (lambda t: M.edit(t, P04, lambda e: case(e, 1)["evidence"]["result"].update(two_diamonds=999), AGG), "stored result differs"),
    "unknown_fixture": (lambda t: M.edit(t, P04, lambda e: record(e, 2)["test_result"].update(fixture="fixtures.unknown"), AGG), "unknown fixture"),
    "unknown_result_key": (lambda t: M.edit(t, P04, lambda e: record(e, 2)["test_result"]["result"].update(approved=True), AGG), "unexpected or missing fields"),
    "unknown_projection": (lambda t: M.edit(t, P04, lambda e: case(e, 1)["evidence"].update(keys=["unknown"]), AGG), "key not produced"),
    "extra_evidence_field": (lambda t: M.edit(t, P04, lambda e: case(e, 1)["evidence"].update(grade="GOLD"), AGG), "evidence has unexpected"),
    "normative_record_computed": (lambda t: M.edit(t, P04, lambda e: record(e, 1).update(test_result=record(e, 2)["test_result"]), AGG), "only a mathematical property"),
    "computed_without_evidence": (lambda t: M.edit(t, P05, lambda e: case(e, 1).update(status="COMPUTED_PASS"), AGG), "computed status and evidence disagree"),
    "grade_injected": (lambda t: M.edit(t, P05, lambda e: e["isomorphism_quality"].update(score=0.99), AGG), "grade present"),
    "gate_result": (lambda t: M.edit(t, P05, lambda e: e["gates"]["causal_validity"].update(passed=True), AGG), "gate result present"),
    "positive_tier": (lambda t: M.edit(t, P05, lambda e: e.update(dataset_tier="GOLD"), AGG), "tier present"),
    "training_flag": (lambda t: M.edit(t, P05, lambda e: e.update(training_ready=True), AGG), "promotion flag"),
    "training_payload": (lambda t: M.edit(t, P05, lambda e: e.update(training_payloads={"data": []}), AGG), "training payloads present"),
    "unknown_cross_reference": (lambda t: M.edit(t, P05, lambda e: e["metadata"]["cross_references"].append("SC-UNKNOWN-001"), AGG), "cross-reference not in manifest"),
    "missing_dv_field": (lambda t: M.edit(t, P05, lambda e: record(e, 1).pop("counterexample"), AGG), "SC-DV-001 field is missing"),
    "index_count": (lambda t: M.edit_index(t, IDX, lambda x: x["entries"][3].update(review_cases=999)), "index counts differ"),
    "missing_file": (lambda t: (t / f"{P08}.jsonl").unlink(), "different number of records"),
    "bool_to_int": (lambda t: M.edit(t, P04, lambda e: record(e, 3)["test_result"]["result"].update(matches_card=1), AGG), "stored result differs"),
    "int_to_float": (lambda t: M.edit(t, P04, lambda e: record(e, 2)["test_result"]["result"].update(two_diamonds=14.0), AGG), "stored result differs"),
    "aggregate_false_to_zero": (lambda t: M.edit(t, P04, lambda e: e.update(training_ready=0), AGG, in_file=False), "aggregate record differs"),
    "index_int_to_float": (lambda t: M.edit_index(t, IDX, lambda x: x["entries"][3].update(review_cases=float(x["entries"][3]["review_cases"]))), "index counts differ"),
    "nan": (lambda t: M.edit(t, P04, lambda e: e["metadata"].update(probe=float("nan")), AGG), "non-finite"),
    "infinity": (lambda t: M.edit(t, P04, lambda e: e["metadata"].update(probe=float("inf")), AGG), "non-finite"),
    "numeric_overflow": (overflow_number, "non-finite"),
    "duplicate_key": (duplicate_key, "duplicate JSON key"),
    "array_result": (lambda t: M.edit(t, P04, lambda e: record(e, 2)["test_result"].update(result=[]), AGG), "non-empty object"),
    "empty_result": (lambda t: M.edit(t, P04, lambda e: record(e, 2)["test_result"].update(result={}), AGG), "non-empty object"),
    "nonstring_key": (lambda t: M.edit(t, P04, lambda e: case(e, 1)["evidence"].update(keys=[1]), AGG), "non-empty string list"),
    "duplicate_projection_key": (lambda t: M.edit(t, P04, lambda e: case(e, 1)["evidence"].update(keys=["diamond", "diamond"]), AGG), "non-empty string list"),
    "empty_basis": (lambda t: M.edit(t, P04, lambda e: case(e, 1)["evidence"].update(basis=" "), AGG), "basis must be non-empty text"),
    "synthetic_recast_as_observed": (lambda t: M.edit(t, P08, lambda e: e["v2_extensions"]["source_provenance"].update(input_kind="OBSERVED"), AGG), "synthetic input provenance differs"),
    "synthetic_provenance_bool_as_int": (lambda t: M.edit(t, P08, lambda e: e["v2_extensions"]["source_provenance"].update(synthetic_examples_are_not_observations=1), AGG), "public provenance differs"),
    "worked_date_provenance": (lambda t: M.edit(t, P04, lambda e: e["v2_extensions"]["source_provenance"].update(worked_date_kind="PERSONAL_RECORD"), AGG), "worked date provenance differs"),
    "synthetic_label_count_inflated": (lambda t: M.edit(t, P08, lambda e: record(e, 2)["test_result"]["result"]["counts"].update(label_visible=5), AGG), "stored result differs"),
    "missing_case_scope": (lambda t: M.edit(t, P05, lambda e: case(e, 1).pop("evidence_scope"), AGG), "evidence scope missing"),
    "extra_provenance_prose": (lambda t: M.edit(t, P08, lambda e: e["v2_extensions"]["source_provenance"].update(unapproved_annotation="Extra prose outside the public definitions."), AGG), "entry differs from the public technical definitions"),
}


class PublicValidatorTests(unittest.TestCase):
    def test_public_bundle(self):
        v, entries = validate(BUNDLE, REPO)
        self.assertEqual(len(entries), 10)
        self.assertEqual((v.recomputed_records, v.recomputed_cases), (12, 12))

    def test_corruption_probes(self):
        for name, (mutate, fragment) in PROBES.items():
            with self.subTest(probe=name):
                tmp = M.copy_bundle(BUNDLE)
                try:
                    mutate(tmp)
                    with self.assertRaises(ValidationError) as error:
                        validate(tmp, REPO)
                    self.assertIn(fragment, str(error.exception))
                finally:
                    M.cleanup(tmp)

    def test_strict_json_boundary(self):
        self.assertNotEqual(json_fingerprint(True), json_fingerprint(1))
        self.assertNotEqual(json_fingerprint(1), json_fingerprint(1.0))
        self.assertEqual(canonical({1: (True, 2)}), {"1": [True, 2]})
        for text in ('{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}', '{"x":1e400}'):
            with self.subTest(text=text), self.assertRaises(ValidationError):
                strict_json_loads(text)
        for value in (object(), float("inf"), {1: True, "1": False}):
            with self.subTest(value_type=type(value).__name__), self.assertRaises(ValidationError):
                canonical(value)

    def test_nonfinite_fixture_output(self):
        validator = Validator({"bad": lambda: {"value": float("inf")}}, {}, {}, set(),
                              evidence_statuses=("COMPUTED_PASS", "NOT_RUN"), case_status_computed="COMPUTED_PASS")
        with self.assertRaises(ValidationError):
            validator.fresh("bad")


if __name__ == "__main__":
    unittest.main(verbosity=2)
