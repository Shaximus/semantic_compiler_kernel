"""Tests for the geophysics <-> political-structure mapping family (POLI_001..).

Translator: Curtis Kingsley. Compiler: Hannah (this arm).

The translated claim: tectonic plate separation and political secession share a
mechanism — accumulation under continued forcing, accommodation vs locking,
rupture, and construction at the separation boundary.

Source research: /home/shax/Documents/Research/nature_ontology/03_fault_mechanics.md
— which itself splits the thesis into an ESTABLISHED budget claim and a REFUTED
schedule claim. These tests hold the family to that split:

  * every member validates against validate_mapping() with zero warnings,
  * every member carries populated, honest residual_mismatches,
  * ids are unique and collide with nothing pre-existing,
  * classification is conservative (mostly HEURISTIC_METAPHOR, nothing near
    MATERIAL_IDENTITY, no confidence above the family ceiling),
  * NO member encodes a timing claim — the refuted schedule half travels as the
    mandatory companion POLI_005, and POLI_001/POLI_003 cannot be retrieved
    through the family accessor without it,
  * every recorded disanalogy passes the correspondence gate
    (correspondence_before_disanalogy — the NEG_015 lesson),
  * the rejected/colliding components are recorded as named COLLISIONS
    (COL_006..) and a negative sample (NEG_016), not silently dropped,
  * political neutrality: no endorsement/condemnation vocabulary, no outcome
    prediction for any real polity.

Negative controls are included: the validators must be able to fail.
"""

from __future__ import annotations

import unittest

from semantic_compiler.registry.correspondence import (
    Collision,
    validate_disanalogy,
)
from semantic_compiler.registry.isomorphism_table import (
    COSMOLOGICAL_MAPPINGS,
    IsomorphismMapping,
    validate_mapping,
)
from semantic_compiler.registry.negative_samples import NegativeSampleRegistry
from semantic_compiler.registry.political_separation import (
    MANDATORY_COMPANIONS,
    POLITICAL_SEPARATION_COLLISIONS,
    POLITICAL_SEPARATION_DISANALOGIES,
    POLITICAL_SEPARATION_MAPPINGS,
    contains_endorsement,
    contains_unnegated_timing_claim,
    get_political_mapping,
    get_political_mapping_with_companions,
    political_collision_registry,
    validate_political_mapping,
)


FAMILY_IDS = ("POLI_001", "POLI_002", "POLI_003", "POLI_004", "POLI_005")


def _all_text(m: IsomorphismMapping) -> str:
    return " ".join(
        [m.source_phenomenon, m.target_phenomenon, m.citation]
        + m.preserved_functions
        + m.residual_mismatches
    )


class FamilyStructureTests(unittest.TestCase):
    def test_family_present_and_ordered(self) -> None:
        ids = [m.mapping_id for m in POLITICAL_SEPARATION_MAPPINGS]
        self.assertEqual(ids, list(FAMILY_IDS))

    def test_ids_unique_within_family_and_against_cosmo_table(self) -> None:
        ids = [m.mapping_id for m in POLITICAL_SEPARATION_MAPPINGS]
        self.assertEqual(len(ids), len(set(ids)), "duplicate id within family")
        cosmo_ids = {m.mapping_id for m in COSMOLOGICAL_MAPPINGS}
        self.assertFalse(set(ids) & cosmo_ids, "POLI id collides with COSMO table")

    def test_lookup_roundtrip(self) -> None:
        for mid in FAMILY_IDS:
            m = get_political_mapping(mid)
            self.assertIsNotNone(m, f"{mid} missing")
            assert m is not None
            self.assertEqual(m.mapping_id, mid)
        self.assertIsNone(get_political_mapping("POLI_999"))


class LawComplianceTests(unittest.TestCase):
    def test_every_member_validates_cleanly(self) -> None:
        for m in POLITICAL_SEPARATION_MAPPINGS:
            self.assertEqual(
                validate_mapping(m), [],
                f"{m.mapping_id} produced base-validator warnings",
            )
            self.assertEqual(
                validate_political_mapping(m), [],
                f"{m.mapping_id} produced political-validator warnings",
            )

    def test_residual_mismatches_populated_everywhere(self) -> None:
        for m in POLITICAL_SEPARATION_MAPPINGS:
            self.assertGreaterEqual(
                len(m.residual_mismatches), 3,
                f"{m.mapping_id}: this family's mismatches are severe; "
                "fewer than three residuals is not honest",
            )

    def test_preserved_functions_populated_everywhere(self) -> None:
        for m in POLITICAL_SEPARATION_MAPPINGS:
            self.assertTrue(m.preserved_functions, m.mapping_id)

    def test_citation_justifies_confidence(self) -> None:
        # Requirement: justify each confidence value in the citation/notes field.
        for m in POLITICAL_SEPARATION_MAPPINGS:
            self.assertGreater(
                len(m.citation), 100,
                f"{m.mapping_id}: citation must carry the confidence justification",
            )
            self.assertIn("onfidence", m.citation, m.mapping_id)


class ConservativeClassificationTests(unittest.TestCase):
    def test_mostly_heuristic_metaphor(self) -> None:
        heuristic = [
            m for m in POLITICAL_SEPARATION_MAPPINGS
            if m.mapping_class == "HEURISTIC_METAPHOR"
        ]
        self.assertGreaterEqual(
            len(heuristic), 4,
            "most of this family must be HEURISTIC_METAPHOR",
        )

    def test_nothing_near_material_identity(self) -> None:
        for m in POLITICAL_SEPARATION_MAPPINGS:
            self.assertNotEqual(m.mapping_class, "MATERIAL_IDENTITY", m.mapping_id)

    def test_confidence_ceiling(self) -> None:
        for m in POLITICAL_SEPARATION_MAPPINGS:
            self.assertLessEqual(
                m.confidence, 0.60,
                f"{m.mapping_id} confidence inflated for a cross-substrate "
                "family with a non-conserved target quantity",
            )
            self.assertGreater(m.confidence, 0.0, m.mapping_id)

    def test_weakest_member_is_the_rupture_magnitude_component(self) -> None:
        rupture = get_political_mapping("POLI_003")
        assert rupture is not None
        for m in POLITICAL_SEPARATION_MAPPINGS:
            self.assertGreaterEqual(m.confidence, rupture.confidence, m.mapping_id)


class TimingClaimBanTests(unittest.TestCase):
    """The refuted schedule half must not leak back in as a positive claim."""

    def test_no_member_encodes_a_timing_claim(self) -> None:
        for m in POLITICAL_SEPARATION_MAPPINGS:
            for text in m.preserved_functions:
                self.assertFalse(
                    contains_unnegated_timing_claim(text),
                    f"{m.mapping_id} preserved_function asserts timing: {text!r}",
                )

    def test_companion_carries_the_refutation(self) -> None:
        comp = get_political_mapping("POLI_005")
        assert comp is not None
        text = _all_text(comp).lower()
        self.assertIn("refuted", text)
        self.assertTrue("schedule" in text or "timing" in text)
        self.assertTrue(
            "kagan" in text or "seismic gap" in text,
            "the companion must name the source-domain falsification",
        )

    def test_mandatory_companion_declared_for_accumulation_members(self) -> None:
        self.assertEqual(MANDATORY_COMPANIONS.get("POLI_001"), "POLI_005")
        self.assertEqual(MANDATORY_COMPANIONS.get("POLI_003"), "POLI_005")

    def test_companion_travels_with_the_mapping(self) -> None:
        # POLI_001 cannot be retrieved through the family accessor without its
        # refutation — the anti-cherry-picking mechanism, per SEIS_006 in the
        # source research.
        got = get_political_mapping_with_companions("POLI_001")
        ids = [m.mapping_id for m in got]
        self.assertIn("POLI_001", ids)
        self.assertIn("POLI_005", ids)
        got3 = get_political_mapping_with_companions("POLI_003")
        self.assertIn("POLI_005", [m.mapping_id for m in got3])

    def test_companion_of_itself_is_just_itself(self) -> None:
        got = get_political_mapping_with_companions("POLI_005")
        self.assertEqual([m.mapping_id for m in got], ["POLI_005"])

    def test_timing_scanner_negative_control(self) -> None:
        # A check that cannot fail proves nothing.
        self.assertTrue(contains_unnegated_timing_claim("rupture is imminent"))
        self.assertTrue(contains_unnegated_timing_claim("secession is inevitable"))
        self.assertTrue(contains_unnegated_timing_claim("the blowup is overdue"))
        self.assertFalse(
            contains_unnegated_timing_claim(
                "the 'overdue therefore imminent' claim is refuted"
            )
        )
        self.assertFalse(contains_unnegated_timing_claim("pressure accumulates"))

    def test_political_validator_rejects_a_timing_claim_mapping(self) -> None:
        bad = IsomorphismMapping(
            mapping_id="POLI_BAD",
            source_phenomenon="locked fault",
            source_scale="GEOPHYSICAL",
            target_phenomenon="federation",
            target_scale="NATIONAL",
            preserved_functions=["pressure builds, so rupture is imminent"],
            residual_mismatches=["none worth naming"],
            confidence=0.5,
            mapping_class="HEURISTIC_METAPHOR",
            citation="negative control",
        )
        warnings = validate_political_mapping(bad)
        self.assertTrue(any("TIMING" in w for w in warnings))


class NeutralityTests(unittest.TestCase):
    def test_no_endorsement_vocabulary_anywhere(self) -> None:
        for m in POLITICAL_SEPARATION_MAPPINGS:
            for text in (
                [m.source_phenomenon, m.target_phenomenon, m.citation]
                + m.preserved_functions
                + m.residual_mismatches
            ):
                self.assertFalse(
                    contains_endorsement(text),
                    f"{m.mapping_id} carries endorsement language: {text!r}",
                )

    def test_no_live_movement_named_in_mapping_fields(self) -> None:
        # Contemporary movements named in the translator's brief stay in the
        # documentation as attribution, never inside a mapping, where they
        # would read as a claim about a real polity.
        for m in POLITICAL_SEPARATION_MAPPINGS:
            text = _all_text(m).lower()
            for name in ("alberta", "quebec", "catalonia", "scotland"):
                self.assertNotIn(name, text, m.mapping_id)

    def test_historical_completed_anchor_is_allowed(self) -> None:
        # Czechoslovakia 1993 is a completed historical event used as an
        # anchor (house style: COSMO_017's 1915/1974), not a prediction.
        m = get_political_mapping("POLI_004")
        assert m is not None
        self.assertIn("1993", _all_text(m))

    def test_endorsement_scanner_negative_control(self) -> None:
        self.assertTrue(contains_endorsement("the movement is justified"))
        self.assertTrue(contains_endorsement("they should secede"))
        self.assertTrue(contains_endorsement("an illegitimate grievance"))
        self.assertFalse(
            contains_endorsement("accumulation continues under forcing")
        )

    def test_political_validator_rejects_endorsement(self) -> None:
        bad = IsomorphismMapping(
            mapping_id="POLI_BAD2",
            source_phenomenon="divergent margin",
            source_scale="GEOPHYSICAL",
            target_phenomenon="a secession that should succeed",
            target_scale="NATIONAL",
            preserved_functions=["separation builds institutions"],
            residual_mismatches=["plenty"],
            confidence=0.4,
            mapping_class="HEURISTIC_METAPHOR",
            citation="negative control",
        )
        warnings = validate_political_mapping(bad)
        self.assertTrue(any("NEUTRALITY" in w for w in warnings))


class ResidualContentTests(unittest.TestCase):
    """The specified severe mismatches must actually be stated, plainly."""

    def _family_residuals(self) -> str:
        return " ".join(
            r for m in POLITICAL_SEPARATION_MAPPINGS for r in m.residual_mismatches
        ).lower()

    def test_demobilisation_stated(self) -> None:
        # The sharpest mismatch: actors can demobilise; rock cannot.
        self.assertIn("demobilis", self._family_residuals())

    def test_no_conservation_law_stated(self) -> None:
        self.assertIn("conserv", self._family_residuals())

    def test_constructed_contested_stress_stated(self) -> None:
        res = self._family_residuals()
        self.assertIn("constructed", res)
        self.assertIn("mpa", res)

    def test_no_preferences_elites_media_stated(self) -> None:
        res = self._family_residuals()
        self.assertTrue("preference" in res or "identity entrepreneur" in res)
        self.assertIn("elite", res)
        self.assertIn("media", res)

    def test_constitutive_not_chosen_stated(self) -> None:
        # From the source research: locking vs creeping is imposed mineralogy,
        # not policy — the single most important disanalogy for agentic transfer.
        res = self._family_residuals()
        self.assertTrue("constitutive" in res or "mineralogy" in res)


class CorrespondenceGateTests(unittest.TestCase):
    """Requirement 2: every recorded disanalogy passes the gate (NEG_015 lesson)."""

    def test_disanalogies_are_recorded(self) -> None:
        self.assertGreaterEqual(len(POLITICAL_SEPARATION_DISANALOGIES), 4)

    def test_every_disanalogy_passes_the_gate(self) -> None:
        for d in POLITICAL_SEPARATION_DISANALOGIES:
            self.assertEqual(
                validate_disanalogy(d), [],
                f"disanalogy on {d.mapping_id} ({d.property_name!r}) failed the "
                "correspondence gate",
            )

    def test_every_disanalogy_names_both_elements_and_corresponds(self) -> None:
        for d in POLITICAL_SEPARATION_DISANALOGIES:
            self.assertTrue(d.source_element.strip())
            self.assertTrue(d.target_element.strip())
            self.assertTrue(d.corresponding)
            self.assertTrue(d.source_has)

    def test_disanalogies_cover_each_accepted_structural_member(self) -> None:
        covered = {d.mapping_id for d in POLITICAL_SEPARATION_DISANALOGIES}
        for mid in ("POLI_001", "POLI_002", "POLI_003", "POLI_004"):
            self.assertIn(mid, covered, f"no gated disanalogy backs {mid}")


class CollisionTests(unittest.TestCase):
    def test_collisions_recorded_not_silently_rejected(self) -> None:
        ids = [c.collision_id for c in POLITICAL_SEPARATION_COLLISIONS]
        self.assertEqual(ids, ["COL_006", "COL_007", "COL_008"])

    def test_collisions_open_for_the_translator(self) -> None:
        for c in POLITICAL_SEPARATION_COLLISIONS:
            self.assertEqual(c.status, "OPEN", c.collision_id)
            self.assertEqual(c.resolution_authority, "translator", c.collision_id)
            self.assertTrue(c.contact_point.strip(), c.collision_id)
            self.assertTrue(c.repair_route.strip(), c.collision_id)
            self.assertTrue(c.evidence, c.collision_id)

    def test_occurrence_collision_names_the_translated_sentence(self) -> None:
        # COL_006: 'build enough pressure and it happens' — occurrence is not
        # entailed by accumulation in either domain.
        c = POLITICAL_SEPARATION_COLLISIONS[0]
        self.assertEqual(c.collision_id, "COL_006")
        self.assertIn("it happens", c.translation_claim.lower())

    def test_magnitude_collision_targets_poli_003(self) -> None:
        c = POLITICAL_SEPARATION_COLLISIONS[1]
        self.assertEqual(c.mapping_id, "POLI_003")
        self.assertIn("conserv", (c.domain_finding + c.contact_point).lower())

    def test_site_vs_engine_collision_inherits_col_001(self) -> None:
        c = POLITICAL_SEPARATION_COLLISIONS[2]
        self.assertEqual(c.mapping_id, "POLI_004")
        text = (c.domain_finding + " " + c.repair_route + " " + " ".join(c.evidence))
        self.assertIn("COL_001", text)

    def test_registry_holds_defaults_plus_family(self) -> None:
        reg = political_collision_registry()
        for cid in ("COL_001", "COL_002", "COL_003", "COL_004", "COL_005",
                    "COL_006", "COL_007", "COL_008"):
            self.assertIsNotNone(reg.get(cid), f"{cid} missing from registry")
        self.assertEqual(len(reg.all()), 8)

    def test_registry_defaults_unmodified(self) -> None:
        # Additive-only: COL_001..005 must be exactly the shipped defaults.
        from semantic_compiler.registry.correspondence import DEFAULT_COLLISIONS
        self.assertEqual(
            [c.collision_id for c in DEFAULT_COLLISIONS],
            ["COL_001", "COL_002", "COL_003", "COL_004", "COL_005"],
        )


class NegativeSampleTests(unittest.TestCase):
    def test_neg_016_records_the_political_forecast_overclaim(self) -> None:
        reg = NegativeSampleRegistry()
        sample = reg.get("NEG_016")
        self.assertIsNotNone(sample, "NEG_016 missing")
        assert sample is not None
        self.assertIn("forecast", sample.category.lower())
        why = sample.why_it_fails.lower()
        self.assertTrue("schedule" in why or "timing" in why)
        self.assertTrue(
            "seismic gap" in why or "kagan" in why or "parkfield" in why,
            "NEG_016 must cite the source-domain falsification",
        )
        # Neutrality inside the negative sample too: no real polity named.
        text = (sample.raw_input + sample.description).lower()
        for name in ("alberta", "quebec", "catalonia", "scotland"):
            self.assertNotIn(name, text)

    def test_neg_015_untouched(self) -> None:
        reg = NegativeSampleRegistry()
        sample = reg.get("NEG_015")
        assert sample is not None
        self.assertIn("translation_collision", sample.category)
        self.assertIn("privilege escalation", sample.description.lower())


if __name__ == "__main__":
    unittest.main()
