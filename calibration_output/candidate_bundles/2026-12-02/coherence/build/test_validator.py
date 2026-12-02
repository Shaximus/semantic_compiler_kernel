"""Corruption probes for the independently generated public coherence pack."""
import copy
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "common")]
from candidate_checks import ValidationError  # noqa: E402
import mutation_tools as M  # noqa: E402
from generate import AGGREGATE, INDEX, default_repo  # noqa: E402
from validate import validate  # noqa: E402

BUNDLE = HERE.parent / "proposed_entries"
REPO = default_repo()
C01, C02, C03, C04, C05, C06, C07, C08 = (f"PC-20261202-ICI-C0{i}" for i in range(1, 9))


def rec(entry, number):
    return entry["v2_extensions"]["dv_spec_records"][number - 1]


def case(entry, number):
    return entry["v2_extensions"]["review_cases"][number - 1]


def duplicate_key(tmp):
    p = tmp / f"{C02}.jsonl"
    p.write_text(p.read_text().replace('"status": "PROPOSED_UNGRADED"',
                                     '"status": "PROPOSED_UNGRADED", "status": "PROPOSED_UNGRADED"', 1))


def promote_different_dynamics(tmp):
    def mutate(entry):
        c = case(entry, 2)
        c.update(status="REPRODUCED_OUTSIDE_COMPILER", evidence=copy.deepcopy(rec(entry, 1)["test_result"]))
        c["evidence_scope"]["method"] = "NUMERICAL_ILLUSTRATION"
    M.edit(tmp, C04, mutate, AGGREGATE)
    M.edit_index(tmp, INDEX, lambda value: value["entries"][3].update(review_cases_computed=2))


PROBES = {
    "aggregate_payload_changed": (lambda t: M.edit(t, C02, lambda e: e.update(input=e["input"] + " changed"), AGGREGATE, in_file=False), "aggregate record differs"),
    "effective_count_inflated": (lambda t: M.edit(t, C02, lambda e: rec(e, 2)["test_result"]["result"]["effective_independent_count"].update(N_33_rho_0_5=33.0), AGGREGATE), "stored result differs"),
    "finite_count_at_singular_boundary": (lambda t: M.edit(t, C02, lambda e: rec(e, 2)["test_result"]["result"]["negative_correlation"].update(finite_variance_equivalent_count_at_boundary=1), AGGREGATE), "stored result differs"),
    "tautology_direction_result_corrupted": (lambda t: M.edit(t, C03, lambda e: rec(e, 1)["test_result"]["result"]["psi_defined_from_inputs"].update(holds_for_every_triple=False), AGGREGATE), "stored result differs"),
    "false_interior_optimum": (lambda t: M.edit(t, C07, lambda e: rec(e, 1)["test_result"]["result"]["fixed_chi_and_delta"].update(interior_maximum=True), AGGREGATE), "stored result differs"),
    "numeric_impostor_for_boolean": (lambda t: M.edit(t, C07, lambda e: rec(e, 1)["test_result"]["result"]["fixed_chi_and_delta"].update(interior_maximum=0), AGGREGATE), "stored result differs"),
    "nonfinite_value": (lambda t: M.edit(t, C02, lambda e: rec(e, 2)["test_result"]["result"]["effective_independent_count"].update(N_33_rho_0_5=float("nan")), AGGREGATE), "non-finite"),
    "duplicate_json_key": (duplicate_key, "duplicate JSON key"),
    "extra_result_field": (lambda t: M.edit(t, C08, lambda e: rec(e, 1)["test_result"]["result"].update(unsupported_conclusion=True), AGGREGATE), "unexpected or missing fields"),
    "unknown_fixture": (lambda t: M.edit(t, C08, lambda e: rec(e, 1)["test_result"].update(fixture="fixtures.unknown"), AGGREGATE), "unknown fixture"),
    "unknown_projection": (lambda t: M.edit(t, C07, lambda e: rec(e, 1)["test_result"].update(keys=["not_a_result"]), AGGREGATE), "key not produced"),
    "empty_projection": (lambda t: M.edit(t, C07, lambda e: rec(e, 1)["test_result"].update(keys=[]), AGGREGATE), "keys must be a non-empty"),
    "semantic_result_claimed": (lambda t: M.edit(t, C07, lambda e: case(e, 1).update(actual_compiler_result="PASS"), AGGREGATE), "semantic compiler result is claimed"),
    "semantic_execution_claimed": (lambda t: M.edit(t, C07, lambda e: case(e, 1)["evidence_scope"].update(full_semantic_expectation_executed=True), AGGREGATE), "promoted beyond its scope"),
    "empirical_validation_claimed": (lambda t: M.edit(t, C07, lambda e: case(e, 1)["evidence_scope"].update(empirical_agent_validation=True), AGGREGATE), "promoted beyond its scope"),
    "external_artifact_validation_claimed": (lambda t: M.edit(t, C07, lambda e: case(e, 1)["evidence_scope"].update(external_artifact_validated=True), AGGREGATE), "promoted beyond its scope"),
    "scope_removed": (lambda t: M.edit(t, C07, lambda e: case(e, 1).pop("evidence_scope"), AGGREGATE), "numerical evidence scope missing"),
    "source_report_marked_computed": (lambda t: M.edit(t, C06, lambda e: rec(e, 4).update(test_result=copy.deepcopy(rec(e, 1)["test_result"])), AGGREGATE), "only a mathematical property"),
    "grade_injected": (lambda t: M.edit(t, C05, lambda e: e["isomorphism_quality"].update(score=0.9), AGGREGATE), "grade present"),
    "runtime_loading_claimed": (lambda t: M.edit(t, C05, lambda e: e["metadata"].update(runtime_loaded=True), AGGREGATE), "promotion flag set"),
    "index_count_changed": (lambda t: M.edit_index(t, INDEX, lambda i: i["entries"][0].update(records_computed=99)), "index counts differ"),
    "index_revision_changed": (lambda t: M.edit_index(t, INDEX, lambda i: i.update(revision="9.9.9")), "index differs from public definitions"),
    "different_dynamics_counted_as_run": (promote_different_dynamics, "entry differs from the public technical definitions"),
    "extra_source_payload": (lambda t: M.edit(t, C03, lambda e: e["v2_extensions"].update(unexpected_source_payload={"example": "unapproved extra data"}), AGGREGATE), "entry differs from the public technical definitions"),
    "mathematical_claim_replaced": (lambda t: M.edit(t, C02, lambda e: e["analysis"]["claims"][1].update(text="Nominal head-count guarantees independent corroboration."), AGGREGATE), "entry differs from the public technical definitions"),
}


class PublicValidator(unittest.TestCase):
    def test_public_bundle_passes(self):
        validator, entries = validate(BUNDLE, REPO)
        self.assertEqual((len(entries), validator.recomputed_records, validator.recomputed_cases), (8, 15, 15))

    def test_all_corruptions_are_rejected_for_the_expected_reason(self):
        for name, (mutate, fragment) in PROBES.items():
            with self.subTest(probe=name):
                tmp = M.copy_bundle(BUNDLE)
                try:
                    mutate(tmp)
                    with self.assertRaises(ValidationError) as caught:
                        validate(tmp, REPO)
                    self.assertIn(fragment, str(caught.exception))
                finally:
                    M.cleanup(tmp)


if __name__ == "__main__":
    unittest.main(verbosity=2)
