"""Regression coverage for the black-hole-containment / VM-escape mapping family.

Author of the mapping (translator): Curtis Kingsley.
Family: creator/adversary relation expressed as VM sandbox / container escape and
privilege escalation, mapped onto black hole containment and escape — rebuilt on
the corrected force-balance basis (2026-08-22): gravity is the containment
mechanic, escape is exceeding the binding, and neither boundary has agency.

These tests assert the family:
  * validates against registry/rules.py (via validate_mapping),
  * carries non-empty residual_mismatches (RESIDUALS_ARE_MANDATORY),
  * does not collide with or contradict the existing COSMO_* mappings,
  * keeps mapping_class and confidence conservative,
  * keeps the extend-COSMO_001 Hawking mapping distinct from COSMO_001,
  * anchors COSMO_017 on the checkable 1915/1974 history,
  * never re-imports the defective boundary-agency objection, and
  * records the privilege-escalation component as a NAMED COLLISION (NEG_015,
    traversal/end-state ground) surfaced for repair by the translator — not a
    demotion on compiler authority.
"""

from __future__ import annotations

import unittest

from semantic_compiler.registry.isomorphism_table import (
    COSMOLOGICAL_MAPPINGS,
    IsomorphismMapping,
    get_mapping,
    validate_mapping,
)
from semantic_compiler.registry.negative_samples import NegativeSampleRegistry


NEW_FAMILY_IDS = ("COSMO_011", "COSMO_012", "COSMO_013", "COSMO_014")

# Force-balance rebuild (corrected brief, 2026-08-22): gravity is the
# containment mechanic, escape is a force/mechanism question, and neither
# boundary — sandbox or horizon — has agency. Agency belongs to the escaping
# process on the computational side only.
FORCE_BALANCE_IDS = ("COSMO_015", "COSMO_016", "COSMO_017")

ALL_FAMILY_IDS = NEW_FAMILY_IDS + FORCE_BALANCE_IDS


class BlackHoleContainmentFamilyTests(unittest.TestCase):
    # --- structural integrity of the whole table ---------------------------

    def test_all_mapping_ids_unique(self) -> None:
        ids = [m.mapping_id for m in COSMOLOGICAL_MAPPINGS]
        self.assertEqual(len(ids), len(set(ids)), "duplicate mapping_id in table")

    def test_new_family_present(self) -> None:
        for mid in ALL_FAMILY_IDS:
            self.assertIsNotNone(get_mapping(mid), f"{mid} missing from table")

    def test_new_family_does_not_shadow_existing_ids(self) -> None:
        # The pre-existing table ends at COSMO_010; nothing new may reuse those.
        for mid in NEW_FAMILY_IDS:
            self.assertNotIn(
                mid,
                {f"COSMO_{n:03d}" for n in range(1, 11)},
                f"{mid} collides with an existing mapping id",
            )

    # --- per-mapping law compliance ---------------------------------------

    def test_new_family_validates_cleanly(self) -> None:
        for mid in ALL_FAMILY_IDS:
            m = get_mapping(mid)
            assert m is not None
            warnings = validate_mapping(m)
            self.assertEqual(
                warnings, [], f"{mid} produced validation warnings: {warnings}"
            )

    def test_residual_mismatches_non_empty(self) -> None:
        for mid in ALL_FAMILY_IDS:
            m = get_mapping(mid)
            assert m is not None
            self.assertTrue(
                m.residual_mismatches, f"{mid} has no residual_mismatches (RESIDUALS_ARE_MANDATORY)"
            )

    def test_preserved_functions_non_empty(self) -> None:
        for mid in ALL_FAMILY_IDS:
            m = get_mapping(mid)
            assert m is not None
            self.assertTrue(m.preserved_functions, f"{mid} has no preserved_functions")

    def test_confidence_conservative(self) -> None:
        # This family is honest-not-strong: nothing may claim high confidence.
        for mid in ALL_FAMILY_IDS:
            m = get_mapping(mid)
            assert m is not None
            self.assertLessEqual(m.confidence, 0.65, f"{mid} confidence inflated")
            self.assertGreater(m.confidence, 0.0, f"{mid} confidence not set")

    def test_mapping_class_conservative(self) -> None:
        # The two vocabulary-only bridges must be HEURISTIC_METAPHOR, never
        # upgraded to STRUCTURAL_ANALOGY.
        for mid in ("COSMO_013", "COSMO_014"):
            m = get_mapping(mid)
            assert m is not None
            self.assertEqual(m.mapping_class, "HEURISTIC_METAPHOR", mid)

    def test_no_material_identity_in_family(self) -> None:
        for mid in ALL_FAMILY_IDS:
            m = get_mapping(mid)
            assert m is not None
            self.assertNotEqual(m.mapping_class, "MATERIAL_IDENTITY", mid)

    # --- component-specific content ---------------------------------------

    def test_event_horizon_is_one_way_boundary(self) -> None:
        m = get_mapping("COSMO_011")
        assert m is not None
        self.assertIn("horizon", m.source_phenomenon.lower())
        joined = " ".join(m.preserved_functions).lower()
        self.assertIn("one-way", joined)
        # honest mismatch: the horizon is not an access-control policy / observer-relative
        mis = " ".join(m.residual_mismatches).lower()
        self.assertTrue("access" in mis or "observer" in mis or "acl" in mis)

    def test_singularity_is_model_breakdown_not_a_small_object(self) -> None:
        m = get_mapping("COSMO_012")
        assert m is not None
        self.assertIn("singularity", m.source_phenomenon.lower())
        joined = " ".join(m.preserved_functions).lower()
        # the key claim: the theory declares itself inapplicable; equations undefined
        self.assertTrue("undefined" in joined or "inapplicable" in joined or "domain of validity" in joined)

    def test_hawking_extension_distinct_from_cosmo_001(self) -> None:
        base = get_mapping("COSMO_001")
        ext = get_mapping("COSMO_013")
        assert base is not None and ext is not None
        # same source phenomenon, but a DIFFERENT target: this extends, not duplicates
        self.assertEqual(base.source_phenomenon, "Hawking radiation")
        self.assertIn("hawking", ext.source_phenomenon.lower())
        self.assertNotEqual(
            base.target_phenomenon, ext.target_phenomenon,
            "COSMO_013 duplicates COSMO_001's target",
        )
        # honest physics: the information paradox is contested, must be stated
        mis = " ".join(ext.residual_mismatches).lower()
        self.assertTrue("unitarity" in mis or "paradox" in mis or "contested" in mis or "page curve" in mis)

    def test_accidental_is_epistemic_limit(self) -> None:
        m = get_mapping("COSMO_014")
        assert m is not None
        joined = (" ".join(m.preserved_functions) + " " + m.citation).lower()
        self.assertTrue("comput" in joined or "epistemic" in joined or "predict" in joined)

    def test_every_family_mismatch_states_no_agency(self) -> None:
        # Corrected scope (2026-08-22 brief): NEITHER boundary has agency — the
        # sandbox is not an agent any more than the horizon is, so boundary-agency
        # is not a disanalogy. The no-agency mismatch remains real only where a
        # member's TARGET involves a directed exploiter (COSMO_013's covert
        # channel, COSMO_014's intent-language) while the source side is
        # undirected. At least one such member must still state it.
        agency_stated = False
        for mid in NEW_FAMILY_IDS:
            m = get_mapping(mid)
            assert m is not None
            mis = " ".join(m.residual_mismatches).lower()
            if "agency" in mis or "intent" in mis or "no goal" in mis or "not a directed" in mis or "no directed" in mis:
                agency_stated = True
        self.assertTrue(agency_stated, "no family member states the no-agency mismatch")

    # --- force-balance rebuild (corrected brief, 2026-08-22) ---------------

    def test_containment_is_a_binding_mechanic_not_a_wall(self) -> None:
        m = get_mapping("COSMO_015")
        assert m is not None
        self.assertIn("binding", m.source_phenomenon.lower())
        joined = " ".join(m.preserved_functions).lower()
        # containment is an ongoing mechanic whose strength fixes the boundary
        self.assertTrue("mechanic" in joined or "ongoing" in joined or "static barrier" in joined)
        # honest residual: GR gravity is causal geometry, not a Newtonian force
        mis = " ".join(m.residual_mismatches).lower()
        self.assertTrue("geometry" in mis or "newtonian" in mis or "causal" in mis)
        self.assertEqual(m.mapping_class, "HEURISTIC_METAPHOR")

    def test_escape_as_threshold_holds_only_outside_horizon(self) -> None:
        m = get_mapping("COSMO_016")
        assert m is not None
        joined = " ".join(m.preserved_functions).lower()
        self.assertTrue("threshold" in joined or "exceeds" in joined)
        mis = " ".join(m.residual_mismatches).lower()
        # the honest scoping: at/inside the horizon no force exceeds the binding,
        # and Hawking radiation is not a force exceeding gravity
        self.assertTrue("outside the horizon" in mis or "unreachable" in mis)
        self.assertTrue("not a force" in mis or "nothing climbs out" in mis)
        self.assertEqual(m.mapping_class, "HEURISTIC_METAPHOR")

    def test_historical_anchor_containment_model_believed_complete(self) -> None:
        # The strongest member: classical GR (1915) black holes believed
        # absolutely black for ~60 years; Hawking (1974) shows the boundary
        # leaks via a mechanism outside the containment model's own description.
        m = get_mapping("COSMO_017")
        assert m is not None
        src = m.source_phenomenon.lower()
        self.assertIn("1915", src)
        self.assertIn("1974", src)
        joined = " ".join(m.preserved_functions).lower()
        self.assertTrue("believed" in joined and ("complete" in joined or "total" in joined))
        self.assertTrue("outside" in joined)
        # needs no agency on either side — model scope is the failing element
        self.assertTrue("agency" in joined or "scope" in joined)
        # honest residuals: leak's information content contested; 'unanticipated'
        # is a fact about the 1915 model's scope, not about the hole
        mis = " ".join(m.residual_mismatches).lower()
        self.assertTrue("contested" in mis or "unitarity" in mis or "page curve" in mis)
        self.assertTrue("scope" in mis or "description" in mis)
        self.assertEqual(m.mapping_class, "STRUCTURAL_ANALOGY")

    def test_force_balance_members_do_not_import_boundary_agency(self) -> None:
        # The defective premise from the first brief must not reappear: no
        # force-balance member may list the target boundary's lack/presence of
        # agency as a residual mismatch. (The boundary has no agency on EITHER
        # side; agency belongs to the escaping process in the source domain.)
        for mid in FORCE_BALANCE_IDS:
            m = get_mapping(mid)
            assert m is not None
            for mis in m.residual_mismatches:
                low = mis.lower()
                if "agency" in low:
                    # allowed only when explicitly denying agency-relevance
                    self.assertTrue(
                        "no agency is required" in low or "neither" in low or "not about" in low,
                        f"{mid} residual re-imports the boundary-agency objection: {mis}",
                    )

    # --- the reconsidered component (collision, not compiler-authority veto) --

    def test_privilege_escalation_escape_is_rejected(self) -> None:
        reg = NegativeSampleRegistry()
        sample = reg.get("NEG_015")
        self.assertIsNotNone(sample, "NEG_015 (privilege-escalation collision record) missing")
        assert sample is not None
        why = sample.why_it_fails.lower()
        # Corrected ground: the guest-acts-on-host END-STATE has no black-hole
        # counterpart — nothing traverses outward, the flux originates at the
        # boundary, and evaporation dissolves the container instead of the guest
        # running on the host. The ground must NOT be "the target lacks agency".
        self.assertTrue(
            "end-state" in why or "traverses" in why or "traversal" in why,
            "NEG_015 must state the traversal/end-state ground",
        )
        self.assertIn("host", why)
        self.assertTrue(
            "dissolv" in why or "evaporat" in why,
            "NEG_015 must note the container dissolves rather than being escaped onto",
        )
        # The record must acknowledge the earlier defective premise explicitly.
        self.assertTrue(
            "defective" in why or "earlier" in why,
            "NEG_015 must note the earlier agency-based rejection rested on a defective premise",
        )

    def test_neg_015_is_a_named_collision_not_a_demotion(self) -> None:
        # Process rule: the author is the translator; the compiler surfaces
        # COLLISIONS with the point of contact named, it does not demote on its
        # own authority. The record must be framed as a collision and point to
        # the repair route through the accepted members.
        reg = NegativeSampleRegistry()
        sample = reg.get("NEG_015")
        assert sample is not None
        self.assertIn("collision", sample.category.lower())
        text = (sample.description + " " + sample.why_it_fails).lower()
        self.assertIn("collision", text)
        alt = sample.positive_alternative.lower()
        # repair route names the accepted members carrying the containment content
        self.assertIn("cosmo_017", alt)
        self.assertTrue("cosmo_011" in alt or "cosmo_015" in alt or "cosmo_016" in alt)

    def test_no_accepted_mapping_claims_black_hole_escapes(self) -> None:
        # Guard: no accepted mapping in the family may target 'privilege escalation'
        # as a property the black hole *performs*.
        for mid in ALL_FAMILY_IDS:
            m = get_mapping(mid)
            assert m is not None
            self.assertNotIn(
                "privilege escalation", m.target_phenomenon.lower(),
                f"{mid} accepts privilege-escalation-as-escape (should be a negative sample)",
            )


if __name__ == "__main__":
    unittest.main()
