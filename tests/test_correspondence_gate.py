"""
Tests for the correspondence gate — the fix for a categorical error in how
mappings were being REJECTED.

THE DEFECT THIS CLOSES
----------------------
A mapping could be rejected by naming any property the TARGET lacks, without
checking whether the SOURCE's *corresponding* element has that property either.

Worked example (NEG_015, black-hole containment family): the mapping was
rejected because "privilege escalation is a directed act by an agent, and a
black hole has no agency." But agency in the source belongs to the escaping
PROCESS, not to the sandbox. The sandbox has no agency either. The rejection
compared the target's container against the source's actor — non-corresponding
elements — and any mapping in the registry can be killed that way.

A disanalogy is only informative between elements that actually correspond.

THE SECOND FIX
--------------
The compiler previously had one verdict for disagreement: REJECT. But the
compiler is not the translator. Where a translation and its target domain
disagree at a nameable point of contact, that is a COLLISION to be repaired by
the translator, not a demotion issued on the compiler's own authority.
Collisions carry the contact point and stay open. Rejections are reserved for
mappings that fail on their own terms.
"""
from __future__ import annotations

import pytest

from semantic_compiler.registry.rules import GLOBAL_LAWS, RuleRegistry
from semantic_compiler.registry.correspondence import (
    Collision,
    CollisionRegistry,
    Disanalogy,
    validate_disanalogy,
)


# ---------------------------------------------------------------------------
# The rule exists and is loadable
# ---------------------------------------------------------------------------

def test_correspondence_law_is_registered():
    assert "correspondence_before_disanalogy" in GLOBAL_LAWS
    text = GLOBAL_LAWS["correspondence_before_disanalogy"]
    assert "corresponding" in text.lower()


def test_correspondence_law_reachable_through_registry():
    reg = RuleRegistry()
    rule = reg.get_rule("correspondence_before_disanalogy")
    assert rule is not None
    assert rule.category == "global_law"


# ---------------------------------------------------------------------------
# The gate rejects a malformed disanalogy
# ---------------------------------------------------------------------------

def test_disanalogy_must_name_both_elements():
    """A disanalogy with no named source element cannot be checked at all."""
    d = Disanalogy(
        mapping_id="COSMO_XXX",
        property_name="agency",
        target_element="black hole",
        target_lacks=True,
        source_element="",          # not named — this is the defect
        source_has=True,
    )
    warnings = validate_disanalogy(d)
    assert any("CORRESPONDENCE_BEFORE_DISANALOGY" in w for w in warnings)
    assert any("source_element" in w for w in warnings)


def test_non_corresponding_disanalogy_is_flagged():
    """
    The NEG_015 defect, reproduced exactly: the target's CONTAINER is compared
    against the source's ACTOR. Both containers lack agency; the disanalogy is
    not between corresponding elements and proves nothing.
    """
    d = Disanalogy(
        mapping_id="COSMO_015",
        property_name="agency",
        target_element="black hole (container)",
        target_lacks=True,
        source_element="escaping process (actor)",
        source_has=True,
        corresponding=False,        # explicitly not the paired element
    )
    warnings = validate_disanalogy(d)
    assert any("CORRESPONDENCE_BEFORE_DISANALOGY" in w for w in warnings)
    assert any("not corresponding" in w.lower() for w in warnings)


def test_disanalogy_where_source_also_lacks_the_property_is_void():
    """
    If the source's corresponding element ALSO lacks the property, the target
    lacking it is not a disanalogy — it is a shared feature.
    """
    d = Disanalogy(
        mapping_id="COSMO_015",
        property_name="agency",
        target_element="black hole (container)",
        target_lacks=True,
        source_element="sandbox (container)",
        source_has=False,           # the sandbox has no agency either
        corresponding=True,
    )
    warnings = validate_disanalogy(d)
    assert any("SHARED_ABSENCE" in w for w in warnings)


# ---------------------------------------------------------------------------
# The gate PASSES a well-formed disanalogy — it must not block real ones
# ---------------------------------------------------------------------------

def test_well_formed_disanalogy_passes_clean():
    """
    A real disanalogy: corresponding elements, source has the property, target
    does not. This must produce NO warnings, or the gate would suppress the
    honest residuals the compiler depends on.
    """
    d = Disanalogy(
        mapping_id="COSMO_013",
        property_name="directedness of outward flux",
        target_element="Hawking radiation",
        target_lacks=True,
        source_element="exfiltrated payload",
        source_has=True,
        corresponding=True,
    )
    assert validate_disanalogy(d) == []


# ---------------------------------------------------------------------------
# Collisions: disagreement that stays open instead of being demoted
# ---------------------------------------------------------------------------

def test_collision_requires_a_named_contact_point():
    with pytest.raises(ValueError):
        Collision(
            collision_id="COL_TEST",
            mapping_id="NAT_DIV_001",
            translation_claim="separation is generative",
            domain_finding="slab pull dominates the force budget ~10x",
            contact_point="",       # unnamed — refused
        )


def test_collision_defaults_to_open_and_translator_authority():
    c = Collision(
        collision_id="COL_TEST",
        mapping_id="NAT_DIV_001",
        translation_claim="separation is generative",
        domain_finding="slab pull dominates the force budget ~10x",
        contact_point="which element is the driver vs the site",
    )
    assert c.status == "OPEN"
    assert c.resolution_authority == "translator"


def test_collision_registry_roundtrip_and_open_filter():
    reg = CollisionRegistry()
    reg.add(
        Collision(
            collision_id="COL_001",
            mapping_id="NAT_DIV_001",
            translation_claim="separation is generative",
            domain_finding="ridges are largely passive; slab pull dominates ~10x",
            contact_point="driver vs site",
        )
    )
    reg.add(
        Collision(
            collision_id="COL_002",
            mapping_id="SEIS_001",
            translation_claim="suppression stores and pays out later",
            domain_finding="budget confirmed; schedule refuted (seismic gap tests failed)",
            contact_point="size of invoice vs due date",
            status="REPAIRED",
        )
    )
    assert len(reg.all()) == 2
    assert [c.collision_id for c in reg.open()] == ["COL_001"]
    assert reg.get("COL_002").status == "REPAIRED"


def test_collision_ids_must_be_unique():
    reg = CollisionRegistry()
    c = Collision(
        collision_id="COL_001",
        mapping_id="X",
        translation_claim="a",
        domain_finding="b",
        contact_point="c",
    )
    reg.add(c)
    with pytest.raises(ValueError):
        reg.add(c)


# ---------------------------------------------------------------------------
# Negative control: the gate must be capable of failing
# ---------------------------------------------------------------------------

def test_gate_can_fail_negative_control():
    """
    A check that cannot fail proves nothing. Confirm the gate actually rejects
    something before trusting that it passes anything.
    """
    bad = Disanalogy(
        mapping_id="X",
        property_name="intent",
        target_element="fault line",
        target_lacks=True,
        source_element="",
        source_has=True,
    )
    good = Disanalogy(
        mapping_id="X",
        property_name="intent",
        target_element="fault line",
        target_lacks=True,
        source_element="attacker",
        source_has=True,
        corresponding=True,
    )
    assert validate_disanalogy(bad) != []
    assert validate_disanalogy(good) == []
