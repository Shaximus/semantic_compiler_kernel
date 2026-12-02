"""Tests for the two candidate domain templates dated 2026-12-02.

symbolic_correspondence and coordination_coherence are reviewed structural templates;
their source entries remain proposed, ungraded and outside the canonical corpus.
These tests check that they are well formed, reachable and bounded. They do not establish
empirical validity or implement every modeled check.
"""
import dataclasses
import re

import pytest

from scripts.build_decompression_calibration import SAMPLES
from semantic_compiler.core.packet import SemanticPacket
from semantic_compiler.expansion import _DOMAIN_KEYWORDS, _DOMAIN_PATTERNS, _infer_domain, decompress
from semantic_compiler.expansion.domain_catalog import DOMAIN_FAMILIES
from semantic_compiler.expansion.elevator import summon
from semantic_compiler.expansion.ontology.medical_ontology import MEDICAL_ONTOLOGY
from semantic_compiler.expansion.registry import get_template, list_domains
from semantic_compiler.expansion.router import ROUTED, route_domains
from semantic_compiler.expansion.schema import validate_domain_template

SYMBOLIC = "symbolic_correspondence"
COORDINATION = "coordination_coherence"
CANDIDATES = (SYMBOLIC, COORDINATION)
ORDER = [domain for domain, _ in _DOMAIN_KEYWORDS]
KEYWORDS = dict(_DOMAIN_KEYWORDS)

# Single-word keywords are allowed only when the word has no ordinary second meaning.
ALLOWED_SINGLE_WORD_KEYWORDS = {"kuramoto", "antiphase", "aperiodicity", "oversynchronization"}
# Words that describe the template's review status, not its subject. Template text is indexed
# for routing, so these belong in YAML comments only.
# "merged" is not listed: merging two captures of one card is part of the subject.
STATUS_WORDS = {"candidate", "candidates", "reviewed", "unreviewed", "ungraded",
                "kessa", "hannah", "shax", "reflexion", "2026"}


def _packet(text: str) -> SemanticPacket:
    return SemanticPacket(raw_input=text)


def _indexed_text(template) -> list[tuple[str, str]]:
    out = [("description", template.description)]
    out += [(f"component {c['name']}", f"{c['name'].replace('_', ' ')} {c['function']}") for c in template.components]
    out += [(f"invariant {i}", inv) for i, inv in enumerate(template.invariants)]
    for fm in template.failure_modes:
        indicators = " ".join(str(x).replace("_", " ") for x in fm.get("indicators", ()))
        out.append((f"failure mode {fm['name']}", f"{fm['name'].replace('_', ' ')} {fm['description']} {indicators}"))
    out += [(f"pattern {p['name']}", f"{p['name'].replace('_', ' ')} {p['description']}") for p in template.architecture_patterns]
    return out


@pytest.mark.parametrize("domain", CANDIDATES)
def test_template_is_registered_and_schema_valid(domain):
    assert domain in set(list_domains())
    template = get_template(domain)
    assert template.domain == domain
    assert validate_domain_template(dataclasses.asdict(template)) == []
    assert len(template.components) >= 5
    assert len(template.relationships) >= 5
    assert len(template.invariants) >= 5
    assert len(template.failure_modes) >= 3
    assert len(template.architecture_patterns) >= 3


@pytest.mark.parametrize("domain", CANDIDATES)
def test_template_graph_and_medical_maps_are_consistent(domain):
    template = get_template(domain)
    names = [c["name"] for c in template.components]
    assert len(names) == len(set(names))
    for edge in template.relationships:
        assert edge["from"] in names and edge["to"] in names, edge
        assert edge["from"] != edge["to"], edge
    connected = {e["from"] for e in template.relationships} | {e["to"] for e in template.relationships}
    assert set(names) == connected, f"components with no relationship: {sorted(set(names) - connected)}"
    component_maps = {c["medical_map"] for c in template.components}
    failure_maps = {f["medical_map"] for f in template.failure_modes}
    pattern_maps = {p["medical_map"] for p in template.architecture_patterns}
    assert component_maps | failure_maps | pattern_maps <= set(MEDICAL_ONTOLOGY)
    assert component_maps.isdisjoint(failure_maps)
    assert len({f["name"] for f in template.failure_modes}) == len(template.failure_modes)


@pytest.mark.parametrize("domain", CANDIDATES)
def test_template_carries_both_cross_reference_links(domain):
    invariants = get_template(domain).invariants
    assert sum(1 for inv in invariants if inv.lstrip().startswith("CONSCIOUSNESS_COGNITION_LINK:")) == 1
    assert sum(1 for inv in invariants if inv.lstrip().startswith("CLIENT_SERVER_LINK:")) == 1


@pytest.mark.parametrize("domain", CANDIDATES)
def test_review_status_words_are_not_in_indexed_template_text(domain):
    """Status prose in an indexed field pulled unrelated documentation into the first draft."""
    for label, text in _indexed_text(get_template(domain)):
        found = STATUS_WORDS & set(re.findall(r"[a-z0-9]+", text.lower()))
        assert not found, f"{domain} {label}: {sorted(found)}"


@pytest.mark.parametrize("domain", CANDIDATES)
def test_no_template_name_or_function_trips_an_earlier_domain_keyword(domain):
    """A sentence that names a component must not route to another domain.

    The first draft called a component "..._ledger"; "ledger" is a keyword of
    epistemic_ledger_verification, which routes earlier.
    """
    template = get_template(domain)
    earlier = _DOMAIN_PATTERNS[:ORDER.index(domain)]
    texts = [template.description]
    texts += [c["name"].replace("_", " ") for c in template.components]
    texts += [c["function"] for c in template.components]
    texts += [f["name"].replace("_", " ") for f in template.failure_modes]
    texts += [p["name"].replace("_", " ") for p in template.architecture_patterns]
    for text in texts:
        for other, pattern in earlier:
            match = pattern.search(text)
            assert match is None, f"{text!r} contains {match.group(0)!r}, a keyword of {other}"


def test_keywords_sit_between_astrology_and_domain_expansion():
    assert ORDER.index("astrology") < ORDER.index(SYMBOLIC) < ORDER.index(COORDINATION) < ORDER.index("domain_expansion")


def test_keywords_are_specific_and_unshared():
    for domain in CANDIDATES:
        for keyword in KEYWORDS[domain]:
            words = re.findall(r"[a-z0-9]+", keyword.lower())
            assert len(words) >= 2 or keyword.replace("-", "") in ALLOWED_SINGLE_WORD_KEYWORDS, keyword
    assert not set(KEYWORDS[SYMBOLIC]) & set(KEYWORDS[COORDINATION])
    # Both candidate subjects use this phrase, so it cannot tell them apart.
    assert "source lineage" not in KEYWORDS[SYMBOLIC] + KEYWORDS[COORDINATION]
    for domain in CANDIDATES:
        for other, keywords in _DOMAIN_KEYWORDS:
            if other not in CANDIDATES:
                assert not set(KEYWORDS[domain]) & set(keywords), (domain, other)


def test_family_membership():
    assert SYMBOLIC in DOMAIN_FAMILIES["symbolic_and_game_systems"]
    assert COORDINATION in DOMAIN_FAMILIES["ai_and_computation"]
    for domain in CANDIDATES:
        assert sum(domain in members for members in DOMAIN_FAMILIES.values()) == 1


@pytest.mark.parametrize("text, expected", [
    ("Two catalogues assign functions to named figures; the symbolic correspondence keeps each chart's own wording.", SYMBOLIC),
    ("Creates and controls are different edges, so the typed relation is stored with its kind.", SYMBOLIC),
    ("A felt signal is recorded apart from any assertion about the other person.", SYMBOLIC),
    ("Capture deduplication merges two screenshots of one card.", SYMBOLIC),
    ("Thirty-three correlated agents do not give thirty-three independent answers.", COORDINATION),
    ("Over-synchronization is reported apart from task performance.", COORDINATION),
    ("Stale feedback is acted on as if it were current.", COORDINATION),
    ("Two locked antiphase clusters give an order parameter of zero.", COORDINATION),
])
def test_ordered_router_reaches_the_candidate_domains(text, expected):
    assert _infer_domain(_packet(text)) == expected
    assert decompress(_packet(text))["domain"] == expected


@pytest.mark.parametrize("text, expected", [
    # Earlier domains keep precedence, including when a candidate keyword is also present.
    ("Calculating the life path number using Pythagorean reduction and master numbers.", "numerology"),
    ("Analyzing natal chart aspects including grand trine and grand cross configurations.", "astrology"),
    ("The zodiac wheel pairs signs by metal, and each typed relation is kept separate.", "astrology"),
    ("Prediction error and stale feedback are different costs.", "reward_hijacking"),
    ("The external bank ledger is checked ahead of any symbolic correspondence.", "epistemic_ledger_verification"),
    # Ordinary sentences without candidate vocabulary are not captured.
    ("The team agreed on the summary and counted the evidence.", "universal_generic"),
    ("Please label the chart and capture a screenshot.", "universal_generic"),
])
def test_ordered_router_precedence_and_restraint(text, expected):
    assert _infer_domain(_packet(text)) == expected


@pytest.mark.parametrize("domain", CANDIDATES)
def test_decompression_uses_the_template_components(domain):
    text = next(text for text, intended, _ in SAMPLES if intended == domain)
    model = decompress(_packet(text))
    assert model["domain"] == domain
    declared = {c["name"]: c["medical_map"] for c in get_template(domain).components}
    assert {c["name"]: c["medical_map"] for c in model["components"]} == declared


@pytest.mark.parametrize("domain", CANDIDATES)
def test_five_calibration_samples_reach_the_domain_on_every_routing_surface(domain):
    rows = [(text, category) for text, intended, category in SAMPLES if intended == domain]
    assert sorted(category for _, category in rows) == [
        "adversarial", "architecture_improvement", "fragmentary", "pathology_positive", "strong_whole_system",
    ]
    for text, _category in rows:
        assert _infer_domain(_packet(text)) == domain, text
        result = route_domains(text)
        assert (result.outcome, result.domain) == (ROUTED, domain), text
        delivery = summon(text, include_compiled_entries=False, include_invariants=False)
        assert delivery.primary_domain == domain, text
