"""
Reflexion Semantic Compiler — Geophysics <-> Political-Structure Mapping Family
(POLI_001..POLI_005).

TRANSLATOR'S CLAIM (Curtis Kingsley)
------------------------------------
"Tectonic plate separation and political secession are the same mechanism.
Build enough pressure and it happens." Named political instances in the brief:
Alberta's grievance, Quebec's sovereignty movement; named geophysical
instances: divergent margins and locked faults.

Those contemporary movements appear ONLY here, as attribution of the brief.
No mapping below names a live movement, endorses or condemns any secession
movement, or predicts any outcome for any real polity. See the
POLITICAL_NEUTRALITY_STATEMENT and docs/POLITICAL_SEPARATION_MAPPING.md.

WHAT THE SOURCE DOMAIN ACTUALLY SUPPORTS
----------------------------------------
Source research: research/nature_ontology/03_fault_mechanics.md. Its verdict
splits the translated thesis into two claims with opposite fates:

  * BUDGET claim — locked interfaces under continuous forcing accumulate a
    slip deficit linearly, and eventual release is bounded by that deficit —
    ESTABLISHED (elastic rebound, Reid 1910; Carrizo ~5.7 m banked since 1857).
  * SCHEDULE claim — "therefore the longer the quiet, the more imminent the
    event" — REFUTED in the source domain itself (seismic gap hypothesis
    failed prospective tests: Kagan & Jackson 1991; Rong et al. 2003;
    Parkfield missed its window by eleven years: Bakun et al. 2005).

So "build enough pressure and it happens" is NOT what seismology supports:
the accumulation part has a quantitative basis; the "and it happens" part —
occurrence and timing — is the refuted half. The family therefore carries the
budget structure only, and the refutation travels as a MANDATORY COMPANION
mapping (POLI_005), the way SEIS_006 does in the source research: POLI_001 and
POLI_003 cannot be retrieved through the family accessor without it.

Also corrected from the folk version (source research §0, §6): creeping faults
are not safe because they "vent often" — small events are energetically
irrelevant. They are safe because aseismic creep accommodates the motion so
strain is never stored. The transferable insight is "stay in motion so there
is nothing to vent," and POLI_002 carries exactly that form.

METHOD NOTES
------------
* Every residual mismatch that functions as a disanalogy was checked through
  the correspondence gate (registry/correspondence.py, validate_disanalogy)
  between NAMED corresponding elements — the NEG_015 lesson: a rejection that
  rests on a defective premise (non-corresponding elements) is itself a
  defect. The gated records are POLITICAL_SEPARATION_DISANALOGIES below.
* Components that do not hold are recorded as COLLISIONS (COL_006..COL_008)
  for the translator to repair, and the political-forecast form is recorded
  as negative sample NEG_016 — never silently rejected.
* Additive only: nothing pre-existing (COSMO_*, COL_001..005, NEG_015) is
  modified.
"""

from __future__ import annotations

import re

from semantic_compiler.registry.correspondence import (
    Collision,
    CollisionRegistry,
    Disanalogy,
    default_collision_registry,
)
from semantic_compiler.registry.isomorphism_table import (
    IsomorphismMapping,
    validate_mapping,
)


POLITICAL_NEUTRALITY_STATEMENT = (
    "This family maps STRUCTURE ONLY. No mapping endorses or condemns any "
    "secession movement, past or present, and no mapping predicts any outcome "
    "for any real polity. Contemporary movements named in the translator's "
    "brief are recorded as attribution in module documentation and appear in "
    "no mapping field. The single named polity (Czechoslovakia, 1993) is a "
    "completed historical event used as an anchor, in the house style of "
    "COSMO_017's 1915/1974 anchor — an anchor is not a forecast. A mapping "
    "that reads as a political forecast fails validate_political_mapping() "
    "and is recorded as a negative sample (NEG_016)."
)


# ---------------------------------------------------------------------------
# The family
# ---------------------------------------------------------------------------

POLITICAL_SEPARATION_MAPPINGS: list[IsomorphismMapping] = [
    IsomorphismMapping(
        mapping_id="POLI_001",
        source_phenomenon=(
            "Locked fault interface (velocity-weakening friction, coupling ~1): "
            "slip deficit accumulates linearly under continuous plate loading "
            "with no aseismic release path"
        ),
        source_scale="GEOPHYSICAL",
        target_phenomenon=(
            "Federation with no autonomy mechanism: differential grievance "
            "accumulates under continued structural forcing with no "
            "institutional release path"
        ),
        target_scale="NATIONAL",
        preserved_functions=[
            "external forcing continues regardless of how the interface responds",
            "an interface with no release path stores what it refuses to accommodate",
            "silence at a loaded interface is storage, not resolution — quiet is only "
            "safe where the loading itself is absent",
            "distinguishing quiet-because-accommodating from quiet-because-locked "
            "requires measuring the forcing, not counting visible events",
            "what accumulates is a budget claim only: it concerns scale of eventual "
            "expression, never occurrence or date (mandatory companion POLI_005)",
        ],
        residual_mismatches=[
            "plates have no preferences, elites, media, or identity entrepreneurs; "
            "political grievance is constructed, amplified, and contested by "
            "interested actors — strain is not",
            "political stress is not measured in MPa: there is no instrument, no "
            "unit, and no approximately constant forcing rate analogous to "
            "34 mm/yr plate motion",
            "no conservation law: stored grievance is not a conserved quantity, and "
            "actors can DEMOBILISE — the store can be dismantled from inside "
            "without any release event, which rock cannot do",
            "whether a fault locks or creeps is constitutive (imposed mineralogy — "
            "talc-bearing serpentinite creeps, velocity-weakening gouge locks); a "
            "federation's accommodation regime is chosen, contested, and reversible",
            "any timing inference from accumulation imports the seismic gap "
            "hypothesis, which the source domain itself refuted — see POLI_005",
        ],
        confidence=0.45,
        mapping_class="HEURISTIC_METAPHOR",
        citation=(
            "Geophysics<->political-structure family (translator: Curtis Kingsley); "
            "source research research/nature_ontology/03_fault_mechanics.md §1-§4 "
            "(Reid 1910; Zielke et al. 2010 doi:10.1126/science.1182781; Kagan & "
            "Jackson 1991 doi:10.1029/91JB02210). HEURISTIC_METAPHOR, not "
            "STRUCTURAL_ANALOGY, and confidence 0.45: the accumulation-under-"
            "forcing-with-no-release-path structure is the ESTABLISHED half of the "
            "source domain, but the target-side quantity is unmeasurable, "
            "non-conserved, and actor-constructed, so the shared structure cannot "
            "be load-bearing — it survives only as a prompt to check whether a "
            "quiet system is quiet because unloaded or quiet because locked. "
            "Compare SEIS_001 (AGENT target) at 0.6: the NATIONAL target adds "
            "constructed stress and organised demobilisation, which cut deeper. "
            "The occurrence half of the translated sentence is COL_006, OPEN."
        ),
    ),
    IsomorphismMapping(
        mapping_id="POLI_002",
        source_phenomenon=(
            "Aseismic creep (velocity-strengthening friction): continuous "
            "accommodation of plate motion so elastic strain is never stored"
        ),
        source_scale="GEOPHYSICAL",
        target_phenomenon=(
            "Devolution / asymmetric federalism: continuous small institutional "
            "accommodation instead of a single rupture event"
        ),
        target_scale="NATIONAL",
        preserved_functions=[
            "same external drive, different constitutive response: accommodation "
            "prevents accumulation rather than releasing it",
            "the safe regime is 'stay in motion so there is nothing to vent', NOT "
            "'vent often' — small visible adjustments are tracers of the "
            "accommodating regime, not its mechanism",
            "accommodation is conditional, not immunity: partially locked patches "
            "persist inside accommodating systems and keep accumulating",
        ],
        residual_mismatches=[
            "creep is imposed mineralogy (talc-bearing serpentinite at SAFOD depth) "
            "— constitutive, not adoptable; devolution is a deliberate, revocable, "
            "politically contested choice, so the MECHANISM of accommodation does "
            "not transfer, only its budget consequence",
            "asymmetric federalism is itself contested by the actors it "
            "accommodates and by those it excludes; creep is not contested by rock, "
            "and accommodation that is resented may generate new grievance — a "
            "feedback the source domain lacks entirely",
            "no coupling coefficient exists for polities: how much forcing a given "
            "devolution actually accommodates is not measurable, so the "
            "locked-fraction arithmetic (mm/yr accounting) has no target-side analog",
            "creeping fault segments can still host destructive rupture under "
            "dynamic weakening (Noda & Lapusta 2013); the political analog of that "
            "mechanism is unknown, so 'devolution prevents rupture' may not be "
            "asserted even as tendency without this caveat",
        ],
        confidence=0.45,
        mapping_class="HEURISTIC_METAPHOR",
        citation=(
            "Geophysics<->political-structure family (translator: Curtis Kingsley); "
            "source research 03_fault_mechanics.md §0, §2, §6 (Titus et al. 2006; "
            "Moore & Rymer 2007 doi:10.1038/nature06064; Noda & Lapusta 2013 "
            "doi:10.1038/nature11703). HEURISTIC_METAPHOR at 0.45: this member "
            "carries the corrected folk lesson — accommodation prevents storage; "
            "venting is not the mechanism — which is the most transfer-worthy "
            "content in the family, but the accommodation mechanisms are disjoint "
            "(mineralogy vs negotiated institutional design) and the target adds a "
            "grievance-about-the-accommodation feedback loop with no source "
            "counterpart, so structural fit cannot be claimed. Confidence level "
            "with POLI_001: better-preserved insight, equally severe mechanism gap."
        ),
    ),
    IsomorphismMapping(
        mapping_id="POLI_003",
        source_phenomenon=(
            "Coseismic rupture: stored slip deficit expressed in one event; "
            "release bounded by the accumulated deficit, minus aseismic and "
            "dissipative terms (afterslip, frictional heat)"
        ),
        source_scale="GEOPHYSICAL",
        target_phenomenon=(
            "Secession event: accumulated structural differential expressed in a "
            "discontinuous constitutional rupture"
        ),
        target_scale="NATIONAL",
        preserved_functions=[
            "release, where it occurs, is discontinuous relative to the "
            "accumulation timescale — decades of accumulation, days-to-months of "
            "rupture",
            "the scale of what CAN be expressed at rupture reflects what "
            "accumulated — an upper-bound accounting claim only, conditional on "
            "the store still existing at rupture time",
            "release is partial in BOTH domains: afterslip and postseismic "
            "relaxation on the source side, post-separation settlements and "
            "negotiation tails on the target side — 'pays it all out in one "
            "event' is an overstatement even of earthquakes",
        ],
        residual_mismatches=[
            "'magnitude as a function of accumulated unreleased differential' "
            "requires a conservation law the target does not have: grievance can "
            "be annihilated by demobilisation, redirected by realignment, or "
            "manufactured without any forcing — the store is not conserved, so "
            "magnitude does not follow from accounting (COL_007, OPEN)",
            "rupture nucleates frictionally; secession nucleates strategically — "
            "campaigns, coalitions, referenda, negotiation — and most separations "
            "are negotiated processes, where rupture cannot be negotiated with",
            "elastic rebound recovers a measurable geodetic offset; there is no "
            "target-side measurement of what a secession event 'released', so the "
            "budget cross-check that validates the source claim (Carrizo: 5.7 m "
            "banked vs 5.3 +/- 1.4 m released in 1857) has no political analog",
            "no timing content whatsoever: when rupture occurs is unpredictable in "
            "the source domain and undefined here — see POLI_005",
        ],
        confidence=0.35,
        mapping_class="HEURISTIC_METAPHOR",
        citation=(
            "Geophysics<->political-structure family (translator: Curtis Kingsley); "
            "source research 03_fault_mechanics.md §1, §3 (Hanks & Kanamori 1979 "
            "doi:10.1029/JB084iB05p02348; Murray & Segall 2002 "
            "doi:10.1038/nature00984). HEURISTIC_METAPHOR at 0.35 — the weakest "
            "member, deliberately: only the discontinuity-of-expression and "
            "partial-release structures survive. The magnitude half of the "
            "specified component fails on the missing conservation law and is "
            "held as OPEN collision COL_007 rather than encoded; the timing half "
            "is refuted in the source domain (POLI_005). What remains is a shape "
            "observation, not a mechanism, and the confidence says so."
        ),
    ),
    IsomorphismMapping(
        mapping_id="POLI_004",
        source_phenomenon=(
            "Divergent margin: new oceanic crust forms at the separation "
            "boundary; the ridge is the site of construction while the dominant "
            "driving forces (slab pull) lie elsewhere"
        ),
        source_scale="GEOPHYSICAL",
        target_phenomenon=(
            "State separation as a site of institutional construction: successor "
            "polities build functioning institutions at the separation boundary "
            "(completed historical anchor: Czechoslovakia, 1993, produced two "
            "functioning states)"
        ),
        target_scale="NATIONAL",
        preserved_functions=[
            "separation is a locus of construction, not only loss: new structure "
            "forms at the boundary in both domains",
            "the site/engine distinction holds in both domains: construction is "
            "visible at the margin while the force budget that drives separation "
            "lies elsewhere (COL_001's finding, inherited here as COL_008)",
            "what forms at the margin is functioning structure, not debris — the "
            "boundary is generative as a PHASE of a larger circulation, not as "
            "the driver of it",
        ],
        residual_mismatches=[
            "new crust is created from mantle upwelling — genuinely new material; "
            "successor-state institutions are largely partitioned and inherited "
            "from the predecessor (the 1993 successor states already possessed "
            "functioning republic-level institutions), so 'construction' at the "
            "political margin is mostly reassembly, not creation",
            "one completed historical anchor is not a scaling law: the 1993 "
            "separation's conditions (negotiated, parliamentary, largely "
            "consensual elite bargain) do not generalise, and this mapping may "
            "not be quoted as evidence about any other separation",
            "crustal accounting balances creation against destruction globally "
            "(area created ~ area subducted); no such conservation or balance "
            "sheet exists for institutions, so the circulation is an image here, "
            "not an accounting identity",
            "ridge construction is continuous and mechanical; institutional "
            "construction at a political margin is negotiated by elites, framed "
            "by media, and contingent on choices — the actor layer has no source "
            "counterpart",
        ],
        confidence=0.45,
        mapping_class="HEURISTIC_METAPHOR",
        citation=(
            "Geophysics<->political-structure family (translator: Curtis Kingsley); "
            "source-side finding held to COL_001's correction (ridges are largely "
            "passive sites — slab pull dominates the driving-force budget ~10x; "
            "research/nature_ontology/01_divergent_boundaries.md via COL_001). "
            "HEURISTIC_METAPHOR, confidence 0.45: the separation-as-construction-site "
            "structure is real in both domains and the 1993 anchor is checkable "
            "history (house style: COSMO_017's 1915/1974 anchor), but the "
            "construction mechanisms are disjoint (mantle upwelling vs negotiated "
            "partition of inherited institutions) and the site-vs-engine collision "
            "already recorded against the source-side claim (COL_001) transfers "
            "in full (COL_008, OPEN). Anchor is not forecast: neutrality holds."
        ),
    ),
    IsomorphismMapping(
        mapping_id="POLI_005",
        source_phenomenon=(
            "Seismic gap fallacy, refuted in the source domain: storage "
            "accounting does not license timing prediction — gap models failed "
            "prospective statistical tests, recently-active zones out-forecast "
            "'overdue' gaps, and the flagship Parkfield window missed by eleven "
            "years"
        ),
        source_scale="GEOPHYSICAL",
        target_phenomenon=(
            "'Overdue rupture' fallacy for polities: accumulated grievance does "
            "not date any secession — the family may carry 'pressure "
            "accumulates' and may NOT carry 'therefore rupture is imminent' or "
            "any timing prediction for any polity"
        ),
        target_scale="NATIONAL",
        preserved_functions=[
            "budget and schedule are separate claims with separate evidence "
            "standards, and only the budget claim survived testing in the "
            "source domain",
            "the schedule claim failed WHERE STATISTICAL POWER WAS GREATEST "
            "(40+ M>=7 events per decade against a well-defined Poisson null); "
            "importing it into a domain with weaker statistics is strictly "
            "less defensible, never more",
            "a mapping family must travel with its own refutation, or it will "
            "be cherry-picked down to the half that flatters the argument — "
            "this member is the mandatory companion of POLI_001 and POLI_003",
        ],
        residual_mismatches=[
            "earthquake catalogs supply statistical power (global instrumental "
            "coverage, thousands of events) that records of political rupture "
            "never approach — the refutation is imported by analogy, not "
            "re-derived on target-side data",
            "a Poisson null hypothesis is well-defined for earthquakes and "
            "ill-defined for secessions, so the target-side version of the "
            "fallacy cannot be given the same statistical form that killed the "
            "source-side version",
            "the protective inversion also overclaims: 'no rupture is ever "
            "foreseeable' is itself a schedule claim, and refusing to predict "
            "is not a prediction of absence",
        ],
        confidence=0.60,
        mapping_class="STRUCTURAL_ANALOGY",
        citation=(
            "Geophysics<->political-structure family (translator: Curtis Kingsley); "
            "source research 03_fault_mechanics.md §0, §4 (Kagan & Jackson 1991 "
            "doi:10.1029/91JB02210; Rong et al. 2003 doi:10.1029/2002JB002334; "
            "Bakun et al. 2005 doi:10.1038/nature04067; Murray & Segall 2002 "
            "doi:10.1038/nature00984). STRUCTURAL_ANALOGY, confidence 0.60 — the family's "
            "one structural member, because what transfers is epistemic "
            "structure, not physical mechanism: the separation of a budget claim "
            "from a schedule claim, and the empirical failure of the schedule "
            "half, is exactly the same argument shape in both domains. Mirrors "
            "SEIS_006 (0.65) shaved to 0.60 because the target-side statistics "
            "cannot even state the null the source-side refutation used. This is "
            "the MANDATORY COMPANION: POLI_001 and POLI_003 are not retrievable "
            "through the family accessor without it."
        ),
    ),
]


# ---------------------------------------------------------------------------
# Mandatory companions — the anti-cherry-picking mechanism
# ---------------------------------------------------------------------------

# The refutation travels with the claim or neither ships (source research §11,
# SEIS_006 precedent). Any member whose content is accumulation or rupture
# must be accompanied by the schedule refutation.
MANDATORY_COMPANIONS: dict[str, str] = {
    "POLI_001": "POLI_005",
    "POLI_003": "POLI_005",
}


def get_political_mapping(mapping_id: str) -> IsomorphismMapping | None:
    """Look up a single family member by id (no companion expansion)."""
    for m in POLITICAL_SEPARATION_MAPPINGS:
        if m.mapping_id == mapping_id:
            return m
    return None


def get_political_mapping_with_companions(
    mapping_id: str,
) -> list[IsomorphismMapping]:
    """
    Retrieve a family member TOGETHER with its mandatory companion(s).

    This is the sanctioned retrieval path: quoting POLI_001's accumulation
    claim without POLI_005's refutation of the schedule claim reproduces the
    seismic gap fallacy, so the accessor refuses to hand one out without the
    other. An unknown id returns an empty list.
    """
    primary = get_political_mapping(mapping_id)
    if primary is None:
        return []
    result = [primary]
    companion_id = MANDATORY_COMPANIONS.get(mapping_id)
    if companion_id is not None and companion_id != mapping_id:
        companion = get_political_mapping(companion_id)
        if companion is not None:
            result.append(companion)
    return result


# ---------------------------------------------------------------------------
# Timing-claim and neutrality scanners
# ---------------------------------------------------------------------------

_TIMING_TERMS = re.compile(
    r"\b(imminent|overdue|inevitable|any day now|about to (?:rupture|secede|"
    r"blow)|will (?:secede|rupture|erupt)|due date|on schedule)\b",
    re.IGNORECASE,
)

# Markers that the timing term appears inside a negation/refutation, which is
# the only way it may appear in this family. Deliberately does NOT treat a
# stray quote character as negation: "the federation's rupture is imminent"
# must still be caught.
_NEGATION_MARKERS = re.compile(
    r"\b(not|never|no|refuted|refute|fallacy|fails?|failed|cannot|nor)\b",
    re.IGNORECASE,
)

_ENDORSEMENT_TERMS = re.compile(
    r"\b(justified|unjustified|legitimate|illegitimate|deserv\w*|"
    r"should (?:secede|remain|separate|succeed|fail)|right to secede|"
    r"rightful|righteous|oppressor|liberation)\b",
    re.IGNORECASE,
)


def contains_unnegated_timing_claim(text: str) -> bool:
    """
    True when `text` asserts a timing/occurrence claim ('imminent', 'overdue',
    'inevitable', 'will secede', ...) without a negation or refutation marker.
    The refuted schedule claim may be MENTIONED (to refute it); it may never
    be USED.
    """
    if not _TIMING_TERMS.search(text):
        return False
    return not _NEGATION_MARKERS.search(text)


def contains_endorsement(text: str) -> bool:
    """True when `text` carries endorsement/condemnation vocabulary."""
    return bool(_ENDORSEMENT_TERMS.search(text))


def validate_political_mapping(mapping: IsomorphismMapping) -> list[str]:
    """
    Family validator: everything validate_mapping() checks, plus the two hard
    requirements specific to this family — no timing claims, and political
    neutrality. Returns a list of warnings; empty means the mapping stands.
    """
    warnings = list(validate_mapping(mapping))

    fields = (
        [mapping.source_phenomenon, mapping.target_phenomenon]
        + mapping.preserved_functions
        + mapping.residual_mismatches
    )
    for text in fields:
        if contains_unnegated_timing_claim(text):
            warnings.append(
                f"TIMING_CLAIM_FORBIDDEN: {mapping.mapping_id} asserts a "
                f"schedule claim the source domain refuted: {text!r}. The "
                "family carries 'pressure accumulates' only; timing claims "
                "were falsified by prospective tests (POLI_005)."
            )
        if contains_endorsement(text):
            warnings.append(
                f"NEUTRALITY_VIOLATION: {mapping.mapping_id} carries "
                f"endorsement/condemnation language: {text!r}. This family "
                "maps structure only."
            )

    if mapping.mapping_id in MANDATORY_COMPANIONS:
        companion_id = MANDATORY_COMPANIONS[mapping.mapping_id]
        if get_political_mapping(companion_id) is None:
            warnings.append(
                f"MANDATORY_COMPANION_MISSING: {mapping.mapping_id} requires "
                f"{companion_id} in the registry — the refutation travels "
                "with the claim or neither ships."
            )

    return warnings


# ---------------------------------------------------------------------------
# Gated disanalogies — every severe residual, checked between NAMED
# corresponding elements (correspondence_before_disanalogy; NEG_015 lesson).
# Each record backs the residual_mismatches text above. All must pass
# validate_disanalogy() with zero warnings; tests enforce this.
# ---------------------------------------------------------------------------

POLITICAL_SEPARATION_DISANALOGIES: list[Disanalogy] = [
    Disanalogy(
        mapping_id="POLI_001",
        property_name="conservation of the stored quantity (no internal annihilation)",
        source_element="elastic strain energy stored in the crustal volume around the locked interface",
        target_element="accumulated political grievance in the federation's population",
        source_has=True,
        target_lacks=True,
        corresponding=True,
        note=(
            "The paired elements are the two STORES. The source store is "
            "conserved until slip releases it; the target store can be "
            "demobilised — dismantled from inside with no release event. The "
            "sharpest mismatch in the family. NOT the NEG_015 error: this "
            "compares store to store, not container to actor."
        ),
    ),
    Disanalogy(
        mapping_id="POLI_001",
        property_name="externally imposed, approximately constant, instrumentally measurable loading rate",
        source_element="relative plate motion loading the interface (~34 mm/yr, measured geodetically)",
        target_element="structural forcing on the federation (demographic, economic, cultural divergence)",
        source_has=True,
        target_lacks=True,
        corresponding=True,
        note=(
            "The paired elements are the two FORCING TERMS. The source forcing "
            "is constant and measured in mm/yr; the target forcing has no "
            "instrument, no unit, and is partly constructed by the actors it "
            "acts on. Backs the 'not measured in MPa' residual."
        ),
    ),
    Disanalogy(
        mapping_id="POLI_002",
        property_name="response regime fixed by material constitution, independent of any actor's preference",
        source_element="fault-zone frictional constitution (velocity-strengthening serpentinite vs velocity-weakening gouge)",
        target_element="the federation's accommodation regime (devolution / autonomy arrangements)",
        source_has=True,
        target_lacks=True,
        corresponding=True,
        note=(
            "The paired elements are the two REGIME-SETTERS. Whether a fault "
            "creeps is mineralogy; whether a federation accommodates is chosen "
            "and contested by elites, media, and identity entrepreneurs — "
            "'plates have no preferences' stated between corresponding "
            "elements, not as a floating objection."
        ),
    ),
    Disanalogy(
        mapping_id="POLI_003",
        property_name="release magnitude determined by the accumulated deficit (budget cross-check available)",
        source_element="coseismic slip (geodetically checkable against the banked deficit: Carrizo 5.7 m banked vs 5.3 +/- 1.4 m released in 1857)",
        target_element="scale of the secession event's constitutional change",
        source_has=True,
        target_lacks=True,
        corresponding=True,
        note=(
            "The paired elements are the two RELEASES. The source release is "
            "quantized at the deficit and the books balance; the target has no "
            "measurement of what was 'released', and the store feeding it is "
            "not conserved. Grounds collision COL_007."
        ),
    ),
    Disanalogy(
        mapping_id="POLI_004",
        property_name="creation of genuinely new material at the separation boundary",
        source_element="new oceanic crust formed from mantle upwelling at the divergent margin",
        target_element="successor-state institutions formed at the political separation boundary",
        source_has=True,
        target_lacks=True,
        corresponding=True,
        note=(
            "The paired elements are the two CONSTRUCTED PRODUCTS. Ridge crust "
            "is new material; successor institutions are predominantly "
            "partitioned inheritance (the 1993 successor states already ran "
            "republic-level institutions). Construction at the political "
            "margin is reassembly."
        ),
    ),
]


# ---------------------------------------------------------------------------
# Collisions — components of the translated claim that do not hold, surfaced
# for the translator to repair. OPEN, never silently rejected. Ids continue
# from DEFAULT_COLLISIONS (COL_001..005).
# ---------------------------------------------------------------------------

POLITICAL_SEPARATION_COLLISIONS: list[Collision] = [
    Collision(
        collision_id="COL_006",
        mapping_id="POLI_001",
        translation_claim="Build enough pressure and it happens.",
        domain_finding=(
            "The source domain supports only the accounting half. Accumulation "
            "under forcing is ESTABLISHED (elastic rebound; Carrizo ~5.7 m "
            "banked since 1857), but 'and it happens' is an occurrence/schedule "
            "claim, and that half was refuted in the source domain itself: gap "
            "models failed prospective tests (Kagan & Jackson 1991; Rong et al. "
            "2003), Parkfield missed its 95% window by eleven years (Bakun et "
            "al. 2005). On the target side the store is not even conserved — "
            "demobilisation can empty it without any event."
        ),
        contact_point=(
            "'and it happens' — occurrence is not entailed by accumulation in "
            "either domain"
        ),
        repair_route=(
            "Re-scope the sentence to: build enough pressure and the SCALE of "
            "any eventual rupture grows — while whether and when remain "
            "unentailed, and the store may be dismantled before any rupture. "
            "The family encodes this as POLI_001 + mandatory companion "
            "POLI_005; the translator may accept that scoping or restate the "
            "occurrence claim with target-side evidence the mapping cannot "
            "supply."
        ),
        evidence=[
            "research/nature_ontology/03_fault_mechanics.md §0, §4",
            "registry/correspondence.py COL_003 (same split, SEIS_001)",
        ],
    ),
    Collision(
        collision_id="COL_007",
        mapping_id="POLI_003",
        translation_claim=(
            "Rupture magnitude is a function of accumulated unreleased "
            "differential."
        ),
        domain_finding=(
            "In the source domain this is the ESTABLISHED budget claim — "
            "release is quantized at the deficit, and even there it is partial "
            "(seismic efficiency well under ~10%; afterslip recovers deficit "
            "aseismically). On the target side the function does not exist: "
            "grievance is not conserved, can be demobilised to zero without "
            "release, can be manufactured without forcing, and no measurement "
            "of 'released differential' is available to check any proposed "
            "magnitude relation."
        ),
        contact_point=(
            "the stored quantity is conserved in rock but annihilable and "
            "manufacturable in polities — magnitude-from-accounting needs a "
            "conservation law the target lacks"
        ),
        repair_route=(
            "Re-scope to an upper-bound, conditional claim: accumulated "
            "differential bounds what CAN be expressed IF rupture occurs while "
            "the store persists; it neither guarantees rupture nor fixes its "
            "size. POLI_003 encodes only that scoped form; the stronger "
            "functional claim stays out of the registry unless the translator "
            "supplies a target-side conservation argument."
        ),
        evidence=[
            "research/nature_ontology/03_fault_mechanics.md §1 (caveat), §3",
            "POLITICAL_SEPARATION_DISANALOGIES: POLI_003 release-magnitude record",
        ],
    ),
    Collision(
        collision_id="COL_008",
        mapping_id="POLI_004",
        translation_claim=(
            "Divergent margins show separation itself is the generative force — "
            "new institutions form because separation drives them."
        ),
        domain_finding=(
            "Inherited from COL_001 (NAT_DIV_001): divergent boundaries do "
            "create new crust, but ridges are largely passive — slab pull "
            "dominates the plate-driving force budget by roughly 10x, and area "
            "created is balanced by area destroyed. The generative SITE is not "
            "the generative ENGINE. Politically the same split holds: "
            "institution-building is visible at the separation boundary while "
            "the forces driving separation lie elsewhere, and the successor "
            "institutions are largely partitioned inheritance rather than new "
            "creation."
        ),
        contact_point=(
            "the separation boundary is the construction SITE, not the "
            "construction ENGINE — in both domains the driver lies elsewhere"
        ),
        repair_route=(
            "Carry COL_001's repair across: separation is the generative PHASE "
            "of a larger circulation, not the engine. POLI_004 already encodes "
            "the site/engine distinction as a preserved function; the "
            "translator may accept that scoping or argue a target-side case "
            "that separation drives construction, which the source domain does "
            "not support."
        ),
        evidence=[
            "registry/correspondence.py COL_001 (NAT_DIV_001, site vs engine)",
            "research/nature_ontology/01_divergent_boundaries.md via COL_001",
        ],
    ),
]


def political_collision_registry() -> CollisionRegistry:
    """
    The default collision registry (COL_001..005, untouched) plus this
    family's collisions (COL_006..008), assembled additively through the
    registry's own add() path.
    """
    reg = default_collision_registry()
    for c in POLITICAL_SEPARATION_COLLISIONS:
        reg.add(c)
    return reg
