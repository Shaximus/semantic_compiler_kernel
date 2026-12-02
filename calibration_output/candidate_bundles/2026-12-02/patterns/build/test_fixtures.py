"""Mathematical and synthetic-data regressions for the public pattern pack."""
import pathlib
import sys
import unittest
from unittest.mock import patch

HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import fixtures as F
import sources as S


class PublicFixtures(unittest.TestCase):
    def test_puzzle_identifiability(self):
        r = F.balance_puzzle()
        self.assertEqual((r["diamond"], r["two_diamonds"]), (7, 14))
        self.assertEqual(r["star_and_square_individually"], "UNDETERMINED")
        self.assertGreater(len(r["witnesses_same_totals_different_parts"]), 1)

    def test_declared_arithmetic_tables(self):
        self.assertTrue(F.birth_number_groups()["matches_card"])
        self.assertTrue(F.pythagorean_letter_map()["matches_card"])
        self.assertEqual(F.birth_number_groups()["days_covered"], 31)

    def test_reduction_sweep_and_synthetic_worked_input(self):
        r = F.life_path_methods()
        self.assertEqual((r["dates_checked"], r["always_agree"], r["dates_where_methods_differ_under_that_convention"]),
                         (73049, True, 15188))
        self.assertEqual(r["synthetic_example"], {"kind": "SYNTHETIC_ARITHMETIC_INPUT", "date": [2000, 1, 2], "results": [5, 5, 5]})

    def test_directed_cycle_relations(self):
        r = F.pentagram_relations()
        self.assertTrue(r["controls_equals_created_applied_twice"])
        self.assertFalse(r["created_equals_controls"])
        self.assertEqual(r["relation_preserving_bijections_to_second_list"], 5)
        self.assertFalse(r["node_sets_equal"])

    def test_reflection_does_not_merge_distinct_categories(self):
        r = F.zodiac_wheel()
        s, g = r["shared_metal_relation"], r["geometric_reflection_relation"]
        self.assertEqual(s["wheel_class_sizes"], [2] * 6)
        self.assertEqual(s["traditional_class_sizes"], [1, 1, 2, 2, 2, 2, 2])
        self.assertFalse(s["class_structures_equal"])
        self.assertTrue(g["the_two_traditional_singletons_are_mirror_images_under_that_reflection"])
        self.assertFalse(g["and_they_share_a_metal"])

    def test_catalogue_overlap_remains_conditional(self):
        r = F.archangel_catalogues()
        self.assertEqual(len(r["names_in_both_with_declared_labels"]), 6)
        self.assertEqual(len(r["names_in_both_if_proposed_labels_are_accepted"]), 8)
        self.assertEqual(sorted(r["proposed_identities"]), ["Azrael", "Raziel"])

    def test_synthetic_percentages_do_not_establish_a_partition(self):
        r = F.synthetic_percentage_chart()
        self.assertEqual((r["input_kind"], r["category_count"], r["sum"]), ("SYNTHETIC", 4, 130))
        self.assertFalse(r["consistent_with_exhaustive_disjoint_shares"])

    def test_synthetic_capture_join_and_label_branches(self):
        r = F.synthetic_capture_inventory()
        self.assertEqual((r["input_kind"], r["captures"], r["sightings"]), ("SYNTHETIC", 3, 8))
        self.assertEqual((r["identities_without_joins"], r["identities_with_artwork_joins"], r["identities_with_all_joins"]), (8, 6, 5))
        self.assertEqual(r["counts"], {"label_visible": 2, "inferred": 2, "label_status_unknown": 1})
        self.assertEqual(r["merged_records"]["Teal tile"]["label_classification"], "INFERRED")
        self.assertEqual(r["merged_records"]["Paper square"]["label_classification"], "NO_LABEL_VISIBLE")

    def test_repeat_sighting_does_not_inflate_identity_count(self):
        with patch.object(S, "CAPTURE_SIGHTINGS", S.CAPTURE_SIGHTINGS + [S.CAPTURE_SIGHTINGS[0]]):
            r = F.synthetic_capture_inventory()
        self.assertEqual(r["sightings"], 9)
        self.assertEqual(r["identities_with_all_joins"], 5)
        self.assertEqual(r["counts"], {"label_visible": 2, "inferred": 2, "label_status_unknown": 1})

    def test_unaccepted_continuation_keeps_fragments_separate(self):
        with patch.object(S, "CAPTURE_JOINS", [j for j in S.CAPTURE_JOINS if j["kind"] == "SAME_ARTWORK"]):
            r = F.synthetic_capture_inventory()
        self.assertEqual(r["identities_with_all_joins"], 6)
        self.assertNotIn("Teal tile", r["merged_records"])

    def test_repeated_certificate_covers_one_requirement(self):
        r = F.duplicate_coverage()
        self.assertEqual((r["records"], r["required"], r["distinct_covered"]), (5, 3, 1))
        self.assertFalse(r["complete"])
        self.assertTrue(r["after_adding_missing"])

    def test_decision_table_permission_boundaries(self):
        r = F.decision_table()
        self.assertEqual(r["combinations"], 36)
        self.assertEqual(r["permission_omitted"], "REFUSED_TypeError")
        self.assertEqual(r["results_when_permission_denied"], ["STOP_NOT_PERMITTED"])
        self.assertNotIn("EARTH_CONTINUE", r["results_when_permission_unknown"])
        self.assertEqual(r["results_when_not_changeable_and_justification_unknown"], ["WATER_ACCEPT"])
        self.assertEqual(F.decide(True, True, permission="NOT_REQUIRED"), "EARTH_CONTINUE")
        self.assertEqual(F.decide(True, False, permission="GRANTED"), "FIRE_SEEK_ALTERNATIVE")

    def test_decision_inputs_are_typed_and_explicit(self):
        with self.assertRaises(TypeError):
            F.decide(True, True)
        for value in (0, 1, 0.0, 1.0):
            for c, j in ((value, True), (True, value)):
                with self.subTest(changeable=c, justified=j), self.assertRaises(ValueError):
                    F.decide(c, j, permission="GRANTED")

    def test_equal_counts_retain_collection_types(self):
        r = F.typed_counts()
        self.assertEqual(r["by_count"]["4"], ["prayer elements", "symbolic blood-type categories"])
        self.assertEqual(r["by_count"]["12"], ["karma headings", "zodiac positions"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
