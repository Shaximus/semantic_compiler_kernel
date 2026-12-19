"""Machine-checkable guardrail test: Path of Exile game numbers are never invariants.

Enforces two contracts across the Buildcraft / Gem Decode / Gem Forge / template
surfaces:

1. Every ``BuildcraftMapping`` record in ``registry/buildcraft.py`` carries the
   ``GAME_NUMBERS_ARE_NOT_INVARIANTS`` guardrail constant alongside
   ``STATIC_VS_DYNAMIC_GUARDRAIL``.
2. No invariant, compute analogue, archetype law, or converted compute wording
   contains an unmarked Path of Exile game cap, duration, cooldown, count,
   balance multiplier, or balance percentage.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

import yaml

from semantic_compiler.expansion.gem_decode import archetypes, ontology
from semantic_compiler.expansion.gem_forge import corpus as gf_corpus
from semantic_compiler.expansion.gem_forge import translator as gf_translator
from semantic_compiler.registry import buildcraft as bc_reg

REPO_ROOT = Path(__file__).resolve().parents[1]

# Detects bare game-balance numbers (caps, durations, counts, multipliers,
# percentages) when they appear without an explicit provenance or non-invariant
# marker.
BARE_GAME_NUMBER_RE = re.compile(
    r"(?i)(?:"
    r"\b(?:max(?:imum)?|up to|cap(?:ped)?(?:\s+at)?|concurrency cap:)\s*\d+"
    r"|\b\d+(?:\.\d+)?(?:\s*-\s*\d+(?:\.\d+)?)?\s*(?:seconds?|secs?|ms\b|milliseconds?|s\s+(?:duration|cooldown|window|delay|ttl|timeout|lease)s?\b)"
    r"|\b\d+(?:\.\d+)?s\b"
    r"|\b\d+\s+max(?:imum)?\b"
    r"|\b\d+\s+(?:additional\s+)?(?:projectiles?|totems?|minions?|brands?|rods?|charges?|stacks?|stages?|mines?|traps?)\b"
    r"|\b(?:limit(?:ed)?\s+(?:of|to)|cap\s+of)\s+\d+"
    r"|(?<!\w)[+-]\d+(?:\.\d+)?\s+(?:full\s+)?(?:additional\s+)?(?:speculative\s+)?(?:future\s+)?(?:token\s+positions?|trajectories|projectiles?|charges?|totems?|minions?|brands?|rods?|stacks?|stages?)"
    r"|\bpredicts\s+\S*\d\S*\s+additional\s+future\s+token\s+positions?"
    r"|\b\d+(?:\.\d+)?(?:\s*-\s*\d+(?:\.\d+)?)?%\s+(?:less|more|increased|reduced|mana|life|energy shield|reservation|resist)\b"
    r"|\b(?:removes|deals?)\s+(?:twice|triple|\d+x)\s+as\s+much\b"
    r"|\bbelow\s+half\b"
    r"|\b(?:capped\s+at|resist\s+cap(?:\s+of)?)\s+\d+%"
    r"|\b(?:cooldown|duration|reservation)\s+(?:of|is|:)\s*\d+(?:\.\d+)?%?"
    r"|→\s*[+-]\d+(?:\.\d+)?\s+modifier\s+to\b"
    r")"
)

ALLOWED_PROVENANCE_MARKER_RE = re.compile(
    r"(?i)(?:"
    r"\[(?:measured|reported|predicted|synthetic-falsifier|game-balance-not-invariant[^\]]*)\]"
    r"|GAME_NUMBERS_ARE_NOT_INVARIANTS"
    r")"
)


def find_unmarked_game_numbers(text: str) -> list[str]:
    """Return bare game-number spans unless an explicit provenance marker is present."""
    if not text or ALLOWED_PROVENANCE_MARKER_RE.search(text):
        return []
    return [m.group(0) for m in BARE_GAME_NUMBER_RE.finditer(text)]


class TestGameNumberGuard(unittest.TestCase):
    def test_buildcraft_records_carry_game_number_guardrail_constant(self) -> None:
        self.assertTrue(
            hasattr(bc_reg, "GAME_NUMBERS_ARE_NOT_INVARIANTS"),
            "registry/buildcraft.py must define GAME_NUMBERS_ARE_NOT_INVARIANTS",
        )
        guard = bc_reg.GAME_NUMBERS_ARE_NOT_INVARIANTS
        for mapping in bc_reg.BUILDCRAFT_MAPPINGS:
            fm = mapping.to_fractal_mapping()
            self.assertIn(
                guard,
                fm["guardrails"],
                f"{mapping.mapping_id} missing GAME_NUMBERS_ARE_NOT_INVARIANTS in guardrails",
            )

    def test_buildcraft_invariants_contain_no_bare_game_numbers(self) -> None:
        violations = []
        for mapping in bc_reg.BUILDCRAFT_MAPPINGS:
            for idx, text in enumerate((mapping.target, *mapping.preserved_invariants, *mapping.residuals)):
                hits = find_unmarked_game_numbers(text)
                if hits:
                    violations.append((mapping.mapping_id, idx, hits, text))
        self.assertEqual(violations, [], f"Bare game numbers in registry/buildcraft.py: {violations}")

    def test_gem_decode_ontology_contains_no_bare_game_numbers(self) -> None:
        violations = []
        for entry in ontology._ENTRIES:
            for field_name in ("compute_analogue", "note"):
                val = getattr(entry, field_name, "")
                hits = find_unmarked_game_numbers(val)
                if hits:
                    violations.append((entry.canonical, field_name, hits, val))
        self.assertEqual(violations, [], f"Bare game numbers in gem_decode/ontology.py: {violations}")

    def test_gem_decode_archetypes_contain_no_bare_game_numbers(self) -> None:
        violations = []
        for rule in archetypes._RULES:
            hits = find_unmarked_game_numbers(rule.invariant)
            if hits:
                violations.append((rule.archetype_id, "invariant", hits, rule.invariant))
        for layer in archetypes._COC_COMPLETION_LAYERS:
            for field_name in ("why", "symptom_if_missing"):
                val = getattr(layer, field_name, "")
                hits = find_unmarked_game_numbers(val)
                if hits:
                    violations.append((layer.layer_id, field_name, hits, val))
        self.assertEqual(violations, [], f"Bare game numbers in gem_decode/archetypes.py: {violations}")

    def test_gem_forge_converted_wording_leaks_no_game_numbers(self) -> None:
        gems = gf_corpus.load_pinned_corpus()
        violations = []
        for gem in gems:
            tg = gf_translator.translate_gem(gem)
            for pair in tg.line_pairs:
                hits = find_unmarked_game_numbers(pair.converted)
                if hits:
                    violations.append((gem.name, hits, pair.converted))
                    if len(violations) >= 20:
                        break
            if len(violations) >= 20:
                break
        self.assertEqual(
            violations,
            [],
            f"gem_forge converted_wording leaked raw PoE numbers (first {len(violations)}): {violations[:5]}",
        )

    def test_yaml_templates_contain_no_unmarked_game_numbers(self) -> None:
        for rel in (
            "expansion/templates/poe_chaos_inoculation.yaml",
            "expansion/templates/ci_build_invariants.yaml",
        ):
            data = yaml.safe_load((REPO_ROOT / rel).read_text(encoding="utf-8"))
            violations = []
            for idx, inv in enumerate(data.get("invariants", [])):
                hits = find_unmarked_game_numbers(str(inv))
                if hits:
                    violations.append((rel, idx, hits, str(inv)[:120]))
            self.assertEqual(violations, [], f"Unmarked game numbers in {rel}: {violations}")

    def test_positive_falsifier_rejects_poisoned_record(self) -> None:
        poisoned_invariants = (
            "maximum 10 co-resident Lightning Rod sequences",
            "20 s duration for speculative burst window",
            "50% mana reservation ceiling on VRAM",
            "auxiliary compute fan-out: +2 full speculative trajectories",
            # The owner's own example phrasings (2026-12-19 brief).
            "10 max Lightning Rods",
            "20 s durations",
            "fires 4 projectiles",
            "limited to 10 Lightning Rods",
            # A bare word such as "measured" elsewhere in the text is not a
            # provenance label and must not exempt the whole string.
            "maximum 10 rods (to be measured later)",
        )
        for inv in poisoned_invariants:
            self.assertTrue(
                find_unmarked_game_numbers(inv),
                f"Guard failed to catch poisoned invariant: {inv!r}",
            )


if __name__ == "__main__":
    unittest.main()
