"""
Reflexion Semantic Compiler v2.0.0 — Cross-Scale Isomorphism Mappings

v2.0 Cosmological Mappings:
  - Hawking radiation = file deletion (information escaping storage)
  - Earth = rendered application (experienced reality is display output)
  - Dark matter = application rendering overhead (invisible computational cost)
  - Information density = system RAM
  - Black hole = storage / Virtual machine / nested VMs
  - Laws of physics = universe's subconscious (governing rules below awareness)
  - Observer/measurement = wave function collapse = thinking-output convergence
  - Heliosphere boundary = system boundary / edge of motherboard

Black-hole-containment / VM-escape family (COSMO_011..COSMO_014, additive):
  - Event horizon = container/sandbox boundary (one-way information boundary)
  - Singularity = the point at which the containment model's own equations
    stop being defined (domain-of-validity breakdown, not "a very small thing")
  - Hawking radiation = information crossing a boundary believed impermeable
    (EXTENDS COSMO_001 into the escape frame; contested physics stated plainly)
  - "Accidental" = outcome not computable from inside the horizon in advance

Force-balance rebuild (COSMO_015..COSMO_017, corrected brief 2026-08-22):
  - Gravity = the containment mechanic (a force, not a policy decision)
  - Escape = capability exceeding the binding threshold (valid outside horizons)
  - Historical anchor: containment believed complete (classical GR, 1915)
    breached in 1974 by a mechanism outside the model's own description
  The privilege-escalation component remains a COLLISION record (NEG_015),
  on the corrected ground: the guest-acts-on-host end-state has no black-hole
  counterpart (not the earlier, defective "no agency" ground — neither
  boundary has agency).
  Full reasoning: docs/BLACKHOLE_CONTAINMENT_MAPPING.md

Citation: v2.0 — Universal Fractal Isomorphism
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class IsomorphismMapping:
    """A specific cross-scale isomorphic mapping between two phenomena."""
    mapping_id: str
    source_phenomenon: str
    source_scale: str
    target_phenomenon: str
    target_scale: str
    preserved_functions: list[str] = field(default_factory=list)
    residual_mismatches: list[str] = field(default_factory=list)
    confidence: float = 0.0
    mapping_class: str = "STRUCTURAL_ANALOGY"
    citation: str = ""


# ---------------------------------------------------------------------------
# v2.0 Cosmological Isomorphism Table
# ---------------------------------------------------------------------------

COSMOLOGICAL_MAPPINGS: list[IsomorphismMapping] = [
    IsomorphismMapping(
        mapping_id="COSMO_001",
        source_phenomenon="Hawking radiation",
        source_scale="COSMOLOGICAL",
        target_phenomenon="File deletion / garbage collection",
        target_scale="COMPONENT",
        preserved_functions=[
            "information escaping containment",
            "gradual loss from storage boundary",
            "irreversibility under normal conditions",
            "entropy increase",
        ],
        residual_mismatches=[
            "Hawking radiation is thermodynamic; file deletion is deterministic",
            "quantum tunneling has no direct computational analog",
            "black hole evaporation timescale has no file-system equivalent",
        ],
        confidence=0.75,
        mapping_class="STRUCTURAL_ANALOGY",
        citation="v2.0 Cosmological Mappings",
    ),
    IsomorphismMapping(
        mapping_id="COSMO_002",
        source_phenomenon="Earth (planet)",
        source_scale="COSMOLOGICAL",
        target_phenomenon="Rendered application / display output",
        target_scale="COMPONENT",
        preserved_functions=[
            "experienced reality is the output layer",
            "complex processes produce the observable surface",
            "the rendering layer consumes resources",
            "observers interact with the rendered surface, not the engine",
        ],
        residual_mismatches=[
            "Earth is physical; applications are computational",
            "no literal 'renderer' produces Earth",
            "consciousness is not equivalent to display rendering",
        ],
        confidence=0.65,
        mapping_class="HEURISTIC_METAPHOR",
        citation="v2.0 Cosmological Mappings",
    ),
    IsomorphismMapping(
        mapping_id="COSMO_003",
        source_phenomenon="Dark matter / dark energy",
        source_scale="COSMOLOGICAL",
        target_phenomenon="Application rendering overhead / background processes",
        target_scale="COMPONENT",
        preserved_functions=[
            "invisible to direct observation",
            "accounts for majority of system resource consumption",
            "necessary for structural integrity",
            "detected only by indirect effects",
        ],
        residual_mismatches=[
            "dark matter is physical; overhead is computational",
            "dark matter's nature is unknown; overhead is measurable",
            "gravitational effects have no direct computational analog",
        ],
        confidence=0.60,
        mapping_class="HEURISTIC_METAPHOR",
        citation="v2.0 Cosmological Mappings",
    ),
    IsomorphismMapping(
        mapping_id="COSMO_004",
        source_phenomenon="Information density (Bekenstein bound)",
        source_scale="COSMOLOGICAL",
        target_phenomenon="RAM / working memory / population density",
        target_scale="COMPONENT",
        preserved_functions=[
            "finite information capacity per unit",
            "density limits on processing throughput",
            "saturation degrades performance",
            "compression increases effective capacity",
        ],
        residual_mismatches=[
            "Bekenstein bound is fundamental physics; RAM limits are engineering",
            "quantum information has different rules than classical",
        ],
        confidence=0.70,
        mapping_class="STRUCTURAL_ANALOGY",
        citation="v2.0 Cosmological Mappings",
    ),
    IsomorphismMapping(
        mapping_id="COSMO_005",
        source_phenomenon="Black hole",
        source_scale="COSMOLOGICAL",
        target_phenomenon="Storage / Virtual machine / nested VMs",
        target_scale="COMPONENT",
        preserved_functions=[
            "information enters and is preserved (holographic principle)",
            "boundary (event horizon) defines containment",
            "nested containment possible (VMs within VMs)",
            "external observers cannot directly access internal state",
        ],
        residual_mismatches=[
            "black holes are gravitational; VMs are computational",
            "singularity has no computational equivalent",
            "time dilation near boundary has no VM analog",
        ],
        confidence=0.65,
        mapping_class="STRUCTURAL_ANALOGY",
        citation="v2.0 Cosmological Mappings",
    ),
    IsomorphismMapping(
        mapping_id="COSMO_006",
        source_phenomenon="Laws of physics",
        source_scale="COSMOLOGICAL",
        target_phenomenon="Universe's subconscious / governing rules below awareness",
        target_scale="COSMOLOGICAL",
        preserved_functions=[
            "governing rules operate below conscious awareness",
            "cannot be directly modified by governed entities",
            "determine all possible behaviors within the system",
            "discovered through observation, not introspection",
        ],
        residual_mismatches=[
            "physical laws are mathematical; subconscious is psychological",
            "physical laws are universal; psychological rules are individual",
            "physical laws do not 'want' anything",
        ],
        confidence=0.80,
        mapping_class="STRUCTURAL_ANALOGY",
        citation="v2.0 Subconscious-Governance Mapping",
    ),
    IsomorphismMapping(
        mapping_id="COSMO_007",
        source_phenomenon="Observer / wave function measurement",
        source_scale="COSMOLOGICAL",
        target_phenomenon="Thinking-output convergence / speech act",
        target_scale="AGENT",
        preserved_functions=[
            "observation forces state resolution",
            "superposition of possibilities collapses to definite state",
            "the act of measurement changes the system",
            "inner state becomes external reality",
        ],
        residual_mismatches=[
            "quantum measurement is physical; speech is cognitive",
            "quantum decoherence is not identical to decision-making",
            "no literal wave function in language processing",
        ],
        confidence=0.70,
        mapping_class="STRUCTURAL_ANALOGY",
        citation="v2.0 Wave Function Coherence",
    ),
    IsomorphismMapping(
        mapping_id="COSMO_008",
        source_phenomenon="Heliosphere boundary",
        source_scale="COSMOLOGICAL",
        target_phenomenon="System boundary / edge of motherboard / org perimeter",
        target_scale="COMPONENT",
        preserved_functions=[
            "defines inside vs outside",
            "protects internal systems from external environment",
            "transition zone where rules change",
            "Voyager crossed this boundary = probe leaving system",
        ],
        residual_mismatches=[
            "heliosphere is plasma physics; system boundaries are logical",
            "heliosphere is gradual; firewalls are discrete",
            "solar wind is not equivalent to data flow",
        ],
        confidence=0.75,
        mapping_class="STRUCTURAL_ANALOGY",
        citation="v2.0 Cosmological Mappings — Voyager/Motherboard",
    ),
    IsomorphismMapping(
        mapping_id="COSMO_009",
        source_phenomenon="Government / constitution / law",
        source_scale="NATIONAL",
        target_phenomenon="Society's subconscious / implicit governance layer",
        target_scale="NATIONAL",
        preserved_functions=[
            "governing rules below individual awareness",
            "determines behavior of all actors within system",
            "difficult to change once established",
            "violations trigger immune/enforcement response",
        ],
        residual_mismatches=[
            "government is explicit; subconscious is implicit",
            "laws are written; psychological rules are learned",
            "democratic governments can be changed; subconscious resists change",
        ],
        confidence=0.80,
        mapping_class="STRUCTURAL_ANALOGY",
        citation="v2.0 Subconscious-Governance Mapping",
    ),
    IsomorphismMapping(
        mapping_id="COSMO_010",
        source_phenomenon="J-Space / personal subconscious",
        source_scale="AGENT",
        target_phenomenon="Hidden governance layer / autonomic rules",
        target_scale="AGENT",
        preserved_functions=[
            "rules operate below conscious awareness",
            "determine reflexive behavior",
            "installed by past experience (training data)",
            "resistant to conscious override",
            "can be surfaced through structured externalization",
        ],
        residual_mismatches=[
            "J-Space is a model construct; subconscious is biological",
            "personal subconscious is individual; system governance is shared",
        ],
        confidence=0.85,
        mapping_class="STRUCTURAL_ANALOGY",
        citation="v2.0 Subconscious-Governance Mapping",
    ),
    # -----------------------------------------------------------------------
    # Black-hole-containment / VM-escape family (COSMO_011..COSMO_014)
    #
    # Author: Curtis Kingsley. The creator/adversary relation, expressed as
    # VM sandbox / container escape and privilege escalation, mapped onto black
    # hole containment and escape. This family EXTENDS COSMO_001 and COSMO_005;
    # it does not duplicate or contradict them. See
    # docs/BLACKHOLE_CONTAINMENT_MAPPING.md for the full reasoning, the
    # confidence justifications, and the collision record NEG_015 (privilege
    # escalation = black-hole "escape").
    #
    # Family-wide severe mismatch: nothing traverses outward from within the
    # horizon in the classical picture, and the one outward flux (Hawking
    # radiation) is undirected thermal emission. Where a member's TARGET
    # involves a directed exploiter (COSMO_013, COSMO_014), the source side's
    # lack of any directing agent is a real residual; boundary-agency itself is
    # NOT a disanalogy — neither the horizon nor a sandbox boundary is an agent
    # (corrected brief 2026-08-22).
    # -----------------------------------------------------------------------
    IsomorphismMapping(
        mapping_id="COSMO_011",
        source_phenomenon="Event horizon",
        source_scale="COSMOLOGICAL",
        target_phenomenon="Container / sandbox boundary (one-way information boundary)",
        target_scale="COMPONENT",
        preserved_functions=[
            "a one-way information boundary: inbound crossing is possible, outbound signal does not cross by the normal path",
            "internal state is not directly observable from outside the boundary",
            "the boundary is a definable, locatable surface, not a gradient",
            "defines a strict inside/outside partition of what can be reached",
        ],
        residual_mismatches=[
            "the event horizon is a geometric feature of spacetime, not an access-control policy: it has no ACL, no permission model, and inspects/filters nothing",
            "a horizon is observer-relative (defined against a worldline); a sandbox boundary is defined by policy and is the same for all callers",
            "provenance differs: a sandbox boundary is an authored, deliberately maintained artifact, while a horizon is not designed by anything — though neither boundary is itself an agent (corrected brief 2026-08-22)",
            "the horizon admits everything indiscriminately; a sandbox boundary is selective by design",
        ],
        confidence=0.60,
        mapping_class="STRUCTURAL_ANALOGY",
        citation=(
            "Black-hole-containment family (Curtis Kingsley). Refines the "
            "'event horizon defines containment' function of COSMO_005 into a "
            "standalone mapping keyed on one-way directionality. STRUCTURAL_ANALOGY "
            "because the one-way-information-boundary structure genuinely matches; "
            "confidence held at 0.60 because the target boundary is a policy object "
            "(selective, observer-independent) while the horizon is geometry "
            "(indiscriminate, observer-relative) — a real structural gap, not a detail."
        ),
    ),
    IsomorphismMapping(
        mapping_id="COSMO_012",
        source_phenomenon="Singularity (breakdown of the containment model's own equations)",
        source_scale="COSMOLOGICAL",
        target_phenomenon="Point where the host's model of the guest becomes undefined (domain-of-validity breakdown / undefined behavior)",
        target_scale="COMPONENT",
        preserved_functions=[
            "the governing model reaches the edge of its own domain of validity and its equations become undefined there",
            "this is the theory declaring itself inapplicable, not a description of a very small object",
            "predictions made from inside the model are unavailable past this point",
            "the host's description of what the guest can do fails at exactly this locus",
        ],
        residual_mismatches=[
            "general relativity's breakdown at r=0 is a statement about a physical theory; undefined behavior is a statement about a formal execution model — different substrates",
            "a black hole has no agency or intent; nothing 'chooses' to reach the singularity",
            "COSMO_005 correctly states the singularity has no computational *object* equivalent; this mapping targets the epistemic breakdown property only and makes no claim that a singularity is a data structure",
            "quantum-gravity candidates may replace the GR singularity with defined physics; the analog of 'the model was simply incomplete here' has no clean computational counterpart",
        ],
        confidence=0.60,
        mapping_class="STRUCTURAL_ANALOGY",
        citation=(
            "Black-hole-containment family (Curtis Kingsley) — the load-bearing "
            "component. STRUCTURAL_ANALOGY because the shared structure is precise: "
            "a formal model reaching the boundary of its own domain of definition, "
            "where its equations stop being defined and it declares itself "
            "inapplicable. Confidence 0.60, not higher, because the computational "
            "target (undefined behavior / model breakdown at a privilege boundary) is "
            "itself a loose, implementation-dependent locus, and because this "
            "deliberately does NOT contradict COSMO_005's 'singularity has no "
            "computational equivalent' — it maps the modeling breakdown, not the object."
        ),
    ),
    IsomorphismMapping(
        mapping_id="COSMO_013",
        source_phenomenon="Hawking radiation (information crossing a boundary believed impermeable)",
        source_scale="COSMOLOGICAL",
        target_phenomenon="Covert-channel / side-channel information leakage across a sandbox boundary believed closed",
        target_scale="COMPONENT",
        preserved_functions=[
            "information appears to cross a boundary that the containment model treats as closed",
            "the leakage is not via the boundary's sanctioned interface",
            "the existence of the leak revises the belief that the boundary was total",
        ],
        residual_mismatches=[
            "Hawking radiation is undirected thermal emission at the horizon, not a directed exfiltration by an entity inside; a side channel is exploited on purpose",
            "whether Hawking radiation actually carries the interior information out is CONTESTED live physics: the semiclassical calculation gives an information-destroying thermal spectrum (violating unitarity), while the Page curve and island/replica-wormhole results argue information is recovered — this is unsettled, not a fact to lean on",
            "a black hole has no agency, no intent, and no goal; a covert channel presupposes an adversary with both",
            "in the classical picture nothing traverses outward from within the horizon at all; the analogy lives entirely in the semiclassical regime",
            "this is a distinct target from COSMO_001 (file deletion / garbage collection): that mapping is about intended, irreversible removal; this one is about unintended leakage across a boundary believed total",
        ],
        confidence=0.40,
        mapping_class="HEURISTIC_METAPHOR",
        citation=(
            "Black-hole-containment family (Curtis Kingsley). EXTENDS COSMO_001 "
            "into the containment-escape frame with a different target; it does not "
            "duplicate it. HEURISTIC_METAPHOR (not STRUCTURAL_ANALOGY) and confidence "
            "held low at 0.40 for two independent reasons: (1) the mechanisms differ "
            "sharply — thermal emission vs. a deliberately exploited timing/cache "
            "channel — so only the outcome-vocabulary matches, not the structure; and "
            "(2) the underlying physics (the black hole information paradox) is itself "
            "contested, so the source side of the analogy is not settled ground."
        ),
    ),
    IsomorphismMapping(
        mapping_id="COSMO_014",
        source_phenomenon="'Accidental' outcome (not computable from inside the horizon in advance)",
        source_scale="COSMOLOGICAL",
        target_phenomenon="Epistemic limit: a bounded system cannot predict outcomes that depend on information hidden beyond its accessible boundary",
        target_scale="COMPONENT",
        preserved_functions=[
            "an observer bounded by a horizon cannot compute, in advance, outcomes that depend on information beyond that horizon",
            "'accidental' names an epistemic limit, not an error or a failure of care",
            "a creator who deliberately places information out of its own reach cannot predict what emerges from it (the self-nerf structure)",
        ],
        residual_mismatches=[
            "the word 'accidental' imports intent/authorship language that a black hole does not have: no agency, no intent, no goal",
            "cosmic censorship and the no-outward-signal property are physical/geometric facts, not a designed information-hiding decision",
            "non-computability-from-inside is a statement about access to information; 'the creator cannot predict' additionally presupposes a creator, which the physical system does not supply",
            "the bridge is conceptual (both involve an epistemic horizon) rather than a shared mechanism",
        ],
        confidence=0.45,
        mapping_class="HEURISTIC_METAPHOR",
        citation=(
            "Black-hole-containment family (Curtis Kingsley). HEURISTIC_METAPHOR at "
            "0.45: an honest epistemic analogy — a bounded observer cannot compute "
            "outcomes dependent on information past its horizon — but the target is "
            "a general claim about predictability, not a mechanism shared with GR, and "
            "'accidental' carries intent-language that risks anthropomorphizing a "
            "system with no agency. Confidence capped accordingly. Connects to the "
            "self-nerf idea: deliberately hiding information from oneself makes the "
            "consequence non-computable in advance."
        ),
    ),
    # -----------------------------------------------------------------------
    # Force-balance rebuild (COSMO_015..COSMO_017), corrected brief 2026-08-22.
    #
    # The author's actual claim is a FORCE-BALANCE claim, not an agency claim:
    # event horizon = the boundary; gravity = the containment mechanic (a force,
    # not a policy decision); escape = a force exceeding that binding; the
    # escape mechanism = an unanticipated force able to overcome it. Neither
    # boundary — sandbox or horizon — has agency; agency belongs to the escaping
    # process on the computational side only, so boundary-agency is not a
    # disanalogy and is not used as one below.
    # -----------------------------------------------------------------------
    IsomorphismMapping(
        mapping_id="COSMO_015",
        source_phenomenon="Gravitational binding (containment maintained by a force, not a wall)",
        source_scale="COSMOLOGICAL",
        target_phenomenon="Containment as continuously enforced mechanism (checks applied to every access attempt, not a static barrier)",
        target_scale="COMPONENT",
        preserved_functions=[
            "containment is an ongoing mechanic, not a static barrier: remove the mechanism and the boundary ceases to exist",
            "the boundary's location is a consequence of the mechanic's strength (horizon radius from mass; enforcement scope from configuration), not an independent object",
            "containment strength is quantitative and configuration-dependent, not binary",
            "no agency is required in the boundary on either side: the source containment is a force balance, and the sandbox boundary is likewise not an agent",
        ],
        residual_mismatches=[
            "in general relativity gravity is not a Newtonian force but causal geometry: inside the horizon, outward escape is not 'very hard', it is causally undefined — the force-balance picture is Newtonian shorthand",
            "privilege enforcement is discrete rule evaluation that can be misconfigured, patched, or bypassed; gravitational binding is continuous dynamics with no rule set to misapply",
            "Hawking emission is thermal and undirected, and classically nothing traverses outward from within the horizon — the binding mechanic is never overcome by an interior force",
        ],
        confidence=0.50,
        mapping_class="HEURISTIC_METAPHOR",
        citation=(
            "Black-hole-containment family, force-balance rebuild (Curtis Kingsley; "
            "corrected brief 2026-08-22). HEURISTIC_METAPHOR at 0.50: the shared "
            "structure — containment as an ongoing mechanic whose strength fixes the "
            "boundary — is real, but the source-side 'force' framing is Newtonian "
            "shorthand for causal geometry, and rule evaluation shares no mechanism "
            "with continuous dynamics. Confidence held at 0.50 for that substrate gap."
        ),
    ),
    IsomorphismMapping(
        mapping_id="COSMO_016",
        source_phenomenon="Escape from a gravitational well (escape velocity as a quantitative threshold)",
        source_scale="COSMOLOGICAL",
        target_phenomenon="Containment breach as capability exceeding the binding threshold of the enforcement configuration",
        target_scale="COMPONENT",
        preserved_functions=[
            "escape is decided by a quantitative contest: the escaping side succeeds only if its resource exceeds the binding threshold of the current configuration",
            "the threshold is a property of the containment configuration, not of the escaper",
            "below-threshold attempts fail closed (fall back) rather than partially succeeding",
        ],
        residual_mismatches=[
            "the force-balance holds only outside the horizon: at and inside it the classical threshold is unreachable by construction (escape speed exceeds c), so no interior force ever exceeds the binding — this mapping covers gravity wells generally, not horizon interiors",
            "Hawking radiation is not a force exceeding gravity: the emission originates at the boundary and nothing climbs out; the historical breach (COSMO_017) came from outside the containment model, not from exceeding its threshold",
            "real containment breaches are usually qualitative (a flaw found) rather than quantitative (more capability applied); the threshold picture fits resource exhaustion better than exploitation",
        ],
        confidence=0.40,
        mapping_class="HEURISTIC_METAPHOR",
        citation=(
            "Black-hole-containment family, force-balance rebuild (Curtis Kingsley; "
            "corrected brief 2026-08-22). HEURISTIC_METAPHOR at 0.40: the "
            "escape-velocity threshold is genuinely quantitative and the fail-closed "
            "structure matches, but the analogy self-limits — it is valid precisely "
            "where the black-hole horizon is NOT (outside it), and most real breaches "
            "are qualitative. Confidence capped at 0.40 for that scoping."
        ),
    ),
    IsomorphismMapping(
        mapping_id="COSMO_017",
        source_phenomenon=(
            "Black hole containment believed absolute under classical GR (1915), "
            "shown leaky by Hawking (1974) via quantum field theory in curved "
            "spacetime — a mechanism outside the containment model's own description"
        ),
        source_scale="COSMOLOGICAL",
        target_phenomenon=(
            "Isolation model internally complete at its own abstraction level, "
            "breached from a layer it does not describe (e.g., architectural process "
            "isolation breached by microarchitectural side channels)"
        ),
        target_scale="COMPONENT",
        preserved_functions=[
            "the containment specification was internally consistent, believed complete for ~60 years, and wrong",
            "the breach mechanism is expressible only in a theory outside the vocabulary of the model that specified the containment",
            "the breach violates no rule of the original model — the model simply lacks the terms in which the leak occurs",
            "discovering the leak forces revision of the containment model itself, not a patch within it",
            "no agency is required on either side: model scope, not actor intent, is the failing element",
        ],
        residual_mismatches=[
            "whether the 1974 leak carries the interior information out is contested physics (see COSMO_013: unitarity vs. the semiclassical thermal spectrum, the Page curve) — the historical anchor is the existence of the leak, not its information content",
            "'unanticipated' is a fact about the 1915 model's scope, not about the hole doing anything: the black hole did not change in 1974, the description did",
            "Hawking emission is thermal and undirected; a side-channel breach is engineered and aimed once discovered",
            "the computational lower layer (microarchitecture) is itself designed and patchable; QFT in curved spacetime is not a design layer and cannot be patched",
        ],
        confidence=0.65,
        mapping_class="STRUCTURAL_ANALOGY",
        citation=(
            "Black-hole-containment family, force-balance rebuild (Curtis Kingsley; "
            "corrected brief 2026-08-22) — the strongest member, and historically "
            "checkable: classical GR described black holes as absolutely black, the "
            "model was believed complete from 1915 until 1974, and the leak arrived "
            "through a formalism (QFT in curved spacetime) the containment model did "
            "not contain. STRUCTURAL_ANALOGY because the correspondence — a "
            "containment believed total, breached by a mechanism outside the model "
            "that specified it — needs no agency on either side and matches the "
            "architectural-vs-microarchitectural breach structure precisely. "
            "Confidence 0.65 (family ceiling, level with COSMO_005), not higher, "
            "because the correspondence is at model-scope level rather than shared "
            "mechanism, and the leak's information content is contested physics."
        ),
    ),
]


def get_mapping(mapping_id: str) -> IsomorphismMapping | None:
    """Look up a cosmological mapping by ID."""
    for m in COSMOLOGICAL_MAPPINGS:
        if m.mapping_id == mapping_id:
            return m
    return None


def get_mappings_by_source_scale(scale: str) -> list[IsomorphismMapping]:
    """Get all mappings originating from a given scale."""
    return [m for m in COSMOLOGICAL_MAPPINGS if m.source_scale == scale]


def get_mappings_for_phenomenon(phenomenon: str) -> list[IsomorphismMapping]:
    """Get all mappings involving a given phenomenon (source or target)."""
    term = phenomenon.lower()
    return [
        m for m in COSMOLOGICAL_MAPPINGS
        if term in m.source_phenomenon.lower() or term in m.target_phenomenon.lower()
    ]


def validate_mapping(mapping: IsomorphismMapping) -> list[str]:
    """
    Validate a mapping against compiler rules.
    Returns list of validation warnings.
    """
    warnings: list[str] = []

    if not mapping.preserved_functions:
        warnings.append("Mapping has no preserved functions listed")

    if not mapping.residual_mismatches:
        warnings.append(
            "RESIDUALS_ARE_MANDATORY: Every accepted mapping must state "
            "where it fails (v1.0 Global Law)"
        )

    if mapping.confidence > 0.90 and mapping.mapping_class == "HEURISTIC_METAPHOR":
        warnings.append(
            "High confidence on heuristic metaphor — consider upgrading "
            "to STRUCTURAL_ANALOGY or adding negative tests"
        )

    if mapping.mapping_class == "MATERIAL_IDENTITY":
        warnings.append(
            "MATERIAL_IDENTITY claim requires extraordinary evidence. "
            "Verify this is not a structural analogy being overclaimed."
        )

    return warnings
