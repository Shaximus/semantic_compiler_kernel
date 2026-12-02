"""Background-token eligibility is capped as the full inventory grows.

The 5.1.0 inventory contains 48 domains. Its predecessor's proportional cutoff
reactivated ``human`` at 48, and the proposed 0.24 workaround did so at 50.
These tests exercise real rebuilt indexes, including growth well beyond both
boundaries. They intentionally do not pin every IDF-dependent score or ranking.
Reduced inventories retain the legacy quarter-share policy and are tested below.
"""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts.routing_regression_snapshot import prompts as maintained_prompts
from semantic_compiler.expansion.elevator import DomainElevator
from semantic_compiler.expansion.registry.loader import TEMPLATE_DIR
from semantic_compiler.expansion.router import (
    ABSTAIN,
    MAX_DOMAIN_DOCUMENT_FREQUENCY,
    ROUTED,
    DomainRouter,
)


AUTONOMY_PROMPT = (
    "The AI is fully autonomous. Actually, it needs human approval for every action."
)


def _add_template(directory: Path, index: int, *, vocabulary: str = "") -> None:
    """A valid domain whose only words are new, unless overlap is requested."""
    name = f"zxqprobe{index}"
    template = {
        "domain": name,
        "version": 1.0,
        "description": vocabulary or name,
        "components": [],
        "relationships": [],
        "invariants": [],
        "failure_modes": [],
        "architecture_patterns": [],
    }
    # JSON is valid YAML and avoids introducing descriptive boilerplate into the
    # very index whose independence from unrelated content we are testing.
    (directory / f"{name}.yaml").write_text(json.dumps(template), encoding="utf-8")


class RouterInventoryGrowthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="router-inventory-")
        cls.addClassCleanup(cls.temp.cleanup)
        root = Path(cls.temp.name)
        templates = root / "templates"
        shutil.copytree(TEMPLATE_DIR, templates)
        cls.base_count = len(list(templates.glob("*.yaml")))
        cls.snapshots = []
        previously_added = 0
        with mock.patch.dict("os.environ", {"SEMANTIC_COMPILER_CACHE_DIR": str(root / "cache")}):
            for added in (0, 2, 16, 48, 100):
                for index in range(previously_added, added):
                    _add_template(templates, index)
                previously_added = added
                elevator = DomainElevator(template_dir=templates, auto_refresh=False)
                router = DomainRouter(elevator)
                router.route("human")  # Build this snapshot before the next addition.
                cls.snapshots.append((added, elevator, router))

    def test_background_evidence_does_not_return_when_inventory_grows(self) -> None:
        for added, elevator, router in self.snapshots:
            with self.subTest(domain_count=self.base_count + added):
                self.assertEqual(elevator.stats["domain_slots"], self.base_count + added)
                # The extra templates contain none of this word. Its support is
                # unchanged even as the catalog doubles or triples in size.
                self.assertEqual(router._domain_df["human"], 12)
                result = router.route("human")
                self.assertEqual(result.outcome, ABSTAIN, result.to_dict())
                self.assertEqual(result.candidates, (), result.to_dict())
                combined = router.route(AUTONOMY_PROMPT)
                self.assertTrue(all("human" not in c.matched_terms for c in combined.candidates))

    def test_pinned_autonomy_route_survives_both_former_cutoffs(self) -> None:
        # With 48 shipped templates these are 48, 50 and 64. Far larger growth
        # can still alter margins through the existing IDF weighting; the
        # eligibility invariant above is tested independently at those sizes.
        for added, _elevator, router in self.snapshots[:3]:
            with self.subTest(domain_count=self.base_count + added):
                result = router.route(AUTONOMY_PROMPT)
                self.assertEqual((result.outcome, result.domain), (ROUTED, "reward_hijacking"), result.to_dict())

    def test_narrow_topics_remain_reachable_after_unrelated_additions(self) -> None:
        cases = (
            ("PagedAttention", "kv_cache_inference"),
            ("Android Verified Boot Knox StrongBox KeyMint", "mobile_security"),
        )
        for added, _elevator, router in self.snapshots:
            for text, expected in cases:
                with self.subTest(domain_count=self.base_count + added, text=text):
                    result = router.route(text)
                    self.assertEqual((result.outcome, result.domain), (ROUTED, expected), result.to_dict())

    def test_unrelated_requests_still_abstain_after_inventory_growth(self) -> None:
        cases = (
            "Is my phone battery dying faster because of the new update?",
            "Summarize my last 3 emails and draft a reply to the one from my landlord.",
        )
        for added, elevator, router in self.snapshots:
            for text in cases:
                with self.subTest(domain_count=self.base_count + added, text=text):
                    result = router.route(text)
                    self.assertEqual(result.outcome, ABSTAIN, result.to_dict())
                    delivery = elevator.summon(text)
                    self.assertEqual(delivery.primary_domain, "universal_generic")

    def test_actual_vocabulary_spread_can_remove_standalone_evidence(self) -> None:
        # The policy does not freeze the accepted vocabulary: sharing a term
        # across additional domains can legitimately make it background.
        with tempfile.TemporaryDirectory(prefix="router-overlap-") as tmp:
            root = Path(tmp)
            templates = root / "templates"
            shutil.copytree(TEMPLATE_DIR, templates)
            with mock.patch.dict("os.environ", {"SEMANTIC_COMPILER_CACHE_DIR": str(root / "cache")}):
                elevator = DomainElevator(template_dir=templates, auto_refresh=False)
                router = DomainRouter(elevator)
                before = router.route("PagedAttention")
                self.assertEqual((before.outcome, before.domain), (ROUTED, "kv_cache_inference"))
                added = MAX_DOMAIN_DOCUMENT_FREQUENCY + 1 - router._domain_df["pagedattention"]
                self.assertGreater(added, 0)
                for index in range(added):
                    _add_template(templates, index, vocabulary="PagedAttention")
                self.assertTrue(elevator.refresh_if_stale())
                after = router.route("PagedAttention")
                self.assertEqual(after.outcome, ABSTAIN, after.to_dict())
                self.assertEqual(after.candidates, (), after.to_dict())


class _LegacyShareRouter(DomainRouter):
    """5.0 eligibility rule, holding the template index and other policies fixed."""

    def _discriminative(self, tok: str) -> bool:
        return 0 < self._domain_df.get(tok, 0) <= max(1, int(self._n_domains * 0.25))


class RouterReducedInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="router-reduced-")
        cls.addClassCleanup(cls.temp.cleanup)
        root = Path(cls.temp.name)
        names = sorted(p.stem for p in TEMPLATE_DIR.glob("*.yaml")
                       if p.stem != "universal_generic")
        cls.snapshots = []
        with mock.patch.dict("os.environ", {"SEMANTIC_COMPILER_CACHE_DIR": str(root / "cache")}):
            for size, expected_cutoff in ((12, 3), (20, 5), (30, 7), (40, 10)):
                templates = root / f"templates-{size}"
                templates.mkdir()
                for name in names[:size - 1] + ["universal_generic"]:
                    shutil.copy2(TEMPLATE_DIR / f"{name}.yaml", templates / f"{name}.yaml")
                # Exercise the supported reduced-inventory interface with real
                # public templates and the normal compiled-entry corpus.
                elevator = DomainElevator(template_dir=templates, auto_refresh=False)
                router = DomainRouter(elevator)
                router.route("")  # Build this index and its document frequencies.
                legacy = _LegacyShareRouter(elevator)
                cls.snapshots.append((size, expected_cutoff, elevator, router, legacy))
        repo = Path(__file__).resolve().parents[1]
        cls.prompts = tuple(maintained_prompts(repo))
        cls.ood = tuple(
            line for line in (repo / "tests/fixtures/routing_eval/out_of_domain.txt")
            .read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        )

    def test_real_index_eligibility_matches_legacy_policy_below_44_domains(self) -> None:
        for size, cutoff, elevator, router, _legacy in self.snapshots:
            with self.subTest(domain_count=size):
                self.assertEqual(elevator.stats["domain_slots"], size)
                expected = {token for token, df in router._domain_df.items() if 0 < df <= cutoff}
                actual = {token for token in router._domain_df if router._discriminative(token)}
                self.assertEqual(actual, expected)
                # Ensure these real subsets expose the fixed-11 regression:
                # each has words above the old limit but below that ceiling.
                self.assertTrue(any(cutoff < df <= MAX_DOMAIN_DOCUMENT_FREQUENCY
                                    for df in router._domain_df.values()))
                self.assertFalse(router._discriminative("zxqunindexedreducedprobe"))

    def test_maintained_inputs_keep_legacy_cutoff_routes_on_the_same_index(self) -> None:
        self.assertTrue(self.prompts)
        for size, _cutoff, _elevator, router, legacy in self.snapshots:
            with self.subTest(domain_count=size):
                changed = []
                for text in self.prompts:
                    actual, before = router.route(text), legacy.route(text)
                    if (actual.outcome, actual.domain) != (before.outcome, before.domain):
                        changed.append((text, before.outcome, before.domain,
                                        actual.outcome, actual.domain))
                self.assertEqual(changed, [])

    def test_out_of_domain_requests_still_abstain_in_reduced_inventories(self) -> None:
        self.assertTrue(self.ood)
        for size, _cutoff, elevator, router, _legacy in self.snapshots:
            with self.subTest(domain_count=size):
                for text in self.ood:
                    self.assertEqual(router.route(text).outcome, ABSTAIN, text)
                    self.assertEqual(elevator.summon(text).primary_domain, "universal_generic", text)


if __name__ == "__main__":
    unittest.main()
