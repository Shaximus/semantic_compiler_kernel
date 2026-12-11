"""
Reflexion Semantic Compiler — Correspondence Gate and Collision Registry.

WHY THIS MODULE EXISTS
----------------------
A categorical error was found in how mappings were being REJECTED, not in how
they were being built.

A mapping could be killed by naming any property the TARGET lacks, without
first checking whether the SOURCE's *corresponding* element has that property
either. Worked case (NEG_015, black-hole containment family, 2026-08-22): the
mapping was rejected because "privilege escalation is a directed act by an
agent, and a black hole has no agency." But in the source, agency belongs to
the escaping PROCESS, not to the sandbox — and the sandbox has no agency
either. The rejection compared the target's container against the source's
actor. Non-corresponding elements. By that method any mapping in the registry
can be destroyed, because every target lacks *something* some part of the
source has.

A disanalogy is only informative between elements that actually correspond.

THE SECOND DEFECT
-----------------
The compiler had exactly one verdict available for disagreement: REJECT. But
the compiler is not the translator. Where a translation and its target domain
disagree at a nameable point of contact, that is a COLLISION — surfaced for
repair by the translator, not demoted on the compiler's own authority.

Rejections remain available, and remain correct, for mappings that fail on
their own terms (see NEG_015 as finally recorded: privilege escalation's
defining END STATE — the guest executing on the substrate while the container
persists — has no counterpart, because evaporation ends with the container
dissolving rather than the guest running on the host. That is a real
disanalogy between corresponding elements, and it survives this gate.)
"""
from __future__ import annotations

from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Disanalogy — a claim that source and target differ at some property
# ---------------------------------------------------------------------------

@dataclass
class Disanalogy:
    """
    A claim that a mapping fails because the target lacks some property.

    `corresponding` asserts that `source_element` and `target_element` are the
    PAIRED elements under the mapping — not merely two things drawn from the
    two domains. It defaults to True because the claimant is asserting a
    disanalogy; the gate's job is to make that assertion explicit and checkable
    rather than to assume it.
    """
    mapping_id: str
    property_name: str
    target_element: str
    target_lacks: bool
    source_element: str = ""
    source_has: bool = True
    corresponding: bool = True
    note: str = ""


def validate_disanalogy(d: Disanalogy) -> list[str]:
    """
    Check that a disanalogy is well-formed before it is allowed to defeat a
    mapping. Returns a list of warnings; empty means the disanalogy stands.

    A disanalogy is well-formed only when:
      1. both elements are named (otherwise correspondence cannot be checked),
      2. the two elements actually correspond under the mapping,
      3. the source's corresponding element genuinely HAS the property — if it
         does not, the target lacking it is a shared absence, not a difference.
    """
    warnings: list[str] = []

    if not d.source_element.strip():
        warnings.append(
            "CORRESPONDENCE_BEFORE_DISANALOGY: no source_element named. A "
            "disanalogy must identify which element of the SOURCE is being "
            "compared, or correspondence cannot be checked and the objection "
            "is unfalsifiable."
        )

    if not d.target_element.strip():
        warnings.append(
            "CORRESPONDENCE_BEFORE_DISANALOGY: no target_element named."
        )

    if not d.corresponding:
        warnings.append(
            f"CORRESPONDENCE_BEFORE_DISANALOGY: '{d.source_element}' and "
            f"'{d.target_element}' are not corresponding elements under "
            f"{d.mapping_id}. A property present in one part of the source and "
            "absent from an unrelated part of the target is not a disanalogy. "
            "Re-state the objection between the paired elements, or withdraw it."
        )

    if d.corresponding and d.source_element.strip() and not d.source_has:
        warnings.append(
            f"SHARED_ABSENCE: the source element '{d.source_element}' also "
            f"lacks '{d.property_name}'. The target lacking it is a shared "
            "feature of the mapping, not a defect in it. This objection does "
            "not reduce the mapping's confidence."
        )

    return warnings


# ---------------------------------------------------------------------------
# Collision — disagreement that stays open for the translator to repair
# ---------------------------------------------------------------------------

@dataclass
class Collision:
    """
    A named point of contact where a translation and its target domain
    disagree.

    A collision is NOT a rejection. The compiler surfaces it; the translator
    holds the authority to repair it, re-scope the claim, or accept the cost.
    `contact_point` is mandatory: a collision that cannot name where the two
    accounts touch is not a collision, it is an unspecific objection.
    """
    collision_id: str
    mapping_id: str
    translation_claim: str
    domain_finding: str
    contact_point: str
    status: str = "OPEN"                    # OPEN | REPAIRED | ACCEPTED_COST | WITHDRAWN
    resolution_authority: str = "translator"
    repair_route: str = ""
    evidence: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.contact_point.strip():
            raise ValueError(
                "Collision requires a named contact_point — the specific place "
                "where the translation and the domain touch and disagree. An "
                "unnamed collision cannot be repaired and is not admissible."
            )
        if self.status not in {"OPEN", "REPAIRED", "ACCEPTED_COST", "WITHDRAWN"}:
            raise ValueError(f"Unknown collision status: {self.status}")


class CollisionRegistry:
    """Registry of open and resolved collisions, keyed by collision_id."""

    def __init__(self) -> None:
        self._collisions: dict[str, Collision] = {}

    def add(self, collision: Collision) -> None:
        if collision.collision_id in self._collisions:
            raise ValueError(
                f"Collision id already registered: {collision.collision_id}"
            )
        self._collisions[collision.collision_id] = collision

    def get(self, collision_id: str) -> Collision | None:
        return self._collisions.get(collision_id)

    def all(self) -> list[Collision]:
        return list(self._collisions.values())

    def open(self) -> list[Collision]:
        """Collisions still awaiting the translator's repair."""
        return [c for c in self._collisions.values() if c.status == "OPEN"]

    def for_mapping(self, mapping_id: str) -> list[Collision]:
        return [c for c in self._collisions.values() if c.mapping_id == mapping_id]


# ---------------------------------------------------------------------------
# Collisions surfaced by the 2026-08-23 nature-ontology research pass.
# Each is OPEN and belongs to the translator. None of them demote a mapping.
# ---------------------------------------------------------------------------

DEFAULT_COLLISIONS: list[Collision] = [
    Collision(
        collision_id="COL_001",
        mapping_id="NAT_DIV_001",
        translation_claim="Separation is the generative act.",
        domain_finding=(
            "Divergent boundaries do create new crust — ~3.4 km^2/yr, ~20 km^3/yr, "
            "~2,000 tonnes/second, the majority of Earth's magma budget. But ridges "
            "are largely passive: slab pull dominates the plate-driving force budget "
            "by roughly 10x, and area created is balanced by area destroyed."
        ),
        contact_point="the generative SITE is not the generative ENGINE",
        repair_route=(
            "Re-scope to: separation is the generative phase of a "
            "creation-destruction circulation. The cycle is the unit, not either "
            "pole — which the translation's own higher law already asserts."
        ),
        evidence=["research/nature_ontology/01_divergent_boundaries.md"],
    ),
    Collision(
        collision_id="COL_002",
        mapping_id="VOLC_001",
        translation_claim="Suppression stores pressure and pays it out later.",
        domain_finding=(
            "Chamber walls fail at roughly fixed in-situ tensile strength "
            "(0.5-9 MPa, commonly 2-4 MPa) regardless of repose, so pressure "
            "cannot be banked by waiting. Global return times are memoryless; "
            "the best predictor of next VEI is the volcano's median past VEI "
            "(~53%), not repose."
        ),
        contact_point="what is stored is volume and volatile chemical potential, not pressure",
        repair_route=(
            "Re-scope to: suppressed throughput accumulates MASS and dissolved "
            "volatiles; the release threshold is constant. Common cause (path "
            "impedance) rather than direct mechanism. The analogy may not promise "
            "'longer quiet means bigger blowup' about any individual system."
        ),
        evidence=["research/nature_ontology/02_volcanism_pressure_release.md"],
    ),
    Collision(
        collision_id="COL_003",
        mapping_id="SEIS_001",
        translation_claim="A boundary that refuses to move pays out later, larger.",
        domain_finding=(
            "The BUDGET claim is established — Carrizo has banked ~5.7 m of slip "
            "deficit since 1857 at 34 mm/yr, matching the 5.3 +/- 1.4 m that 1857 "
            "released. The SCHEDULE claim is refuted — seismic gap hypothesis "
            "failed prospective tests; recently-active zones out-forecast overdue "
            "gaps. At fixed rupture area moment grows only LINEARLY with delay."
        ),
        contact_point="storage gives the size of the invoice, not the due date",
        repair_route=(
            "Keep the accumulation claim, drop any timing claim. Superlinearity "
            "requires area recruitment (multi-fault cascade) and that link is "
            "SPECULATIVE, not demonstrated."
        ),
        evidence=["research/nature_ontology/03_fault_mechanics.md"],
    ),
    Collision(
        collision_id="COL_004",
        mapping_id="BIO_ENDO_001",
        translation_claim="Integration preserves the sovereignty of the integrated party.",
        domain_finding=(
            "Mitochondria retain a genome (human: 16,569 bp, 37 genes) after ~2 Gyr, "
            "but cannot replicate it (POLG is nuclear), cannot build their own "
            "ribosomes, encode 13 of 1,136 proteome members (1.1%), and undergo "
            "host-executed fission, fusion and mitophagy. Monocercomonoides shows "
            "the genome can go to zero."
        ),
        contact_point="what persists is a policed inheritance channel, not an agent with authority",
        repair_route=(
            "Re-scope to: integration need not ERASE lineage, and retained lineage "
            "can carry divergent interests (cytoplasmic male sterility, selfish "
            "heteroplasmy). Sovereignty-as-agency is not supported; "
            "lineage-with-interests is."
        ),
        evidence=["research/nature_ontology/04_endosymbiosis_speciation.md"],
    ),
    Collision(
        collision_id="COL_005",
        mapping_id="GRAD_003",
        translation_claim=(
            "Total victory and heat death are the same terminal state: gradient zero."
        ),
        domain_finding=(
            "The two 'gradients' are homonyms — a spatial difference in an intensive "
            "variable versus a derivative in parameter space. WGAN escapes the GAN "
            "gradient-zero by re-metrisation; nothing escapes Carnot. Arjovsky & "
            "Bottou Thm 2.4 is conditional on disjoint or non-aligned low-dimensional "
            "supports and the saturating loss. In a GAN, zero difference is the "
            "SUCCESS condition — the valences invert."
        ),
        contact_point="thermodynamic gradient-zero is ontological; GAN gradient-zero is epistemic",
        repair_route=(
            "State as 'structurally analogous, not the same object': no resolvable "
            "difference signal means no directed improvement, instantiated "
            "independently in each domain. Do not cite the GAN theorem as proof of "
            "the cross-domain claim."
        ),
        evidence=["research/nature_ontology/05_gradients_and_structure.md"],
    ),
]


def default_collision_registry() -> CollisionRegistry:
    """A registry preloaded with the collisions surfaced to date."""
    reg = CollisionRegistry()
    for c in DEFAULT_COLLISIONS:
        reg.add(c)
    return reg
