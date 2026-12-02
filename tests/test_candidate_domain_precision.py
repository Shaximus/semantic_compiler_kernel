"""Subject anchors keep two broad structural templates out of unrelated prose.

The negative examples were captured in the 5.1.0 comparison against repository
documentation. They are not assigned new expected homes: this policy only
prevents the two new domains from competing without subject evidence.
"""

from __future__ import annotations

import unittest
from unittest import mock

from semantic_compiler.core.packet import SemanticPacket
from semantic_compiler.expansion import _infer_domain
from semantic_compiler.expansion.elevator import DomainElevator
from semantic_compiler.expansion.router import DomainRouter, ROUTED


NEW_DOMAINS = frozenset({"symbolic_correspondence", "coordination_coherence"})


class CandidateDomainPrecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.elevator = DomainElevator(auto_refresh=False)
        cls.router = DomainRouter(cls.elevator)

    def assertNoNewDomain(self, text: str) -> None:
        self.assertNotIn(_infer_domain(SemanticPacket(raw_input=text)), NEW_DOMAINS)
        result = self.router.route(text, top_k=100)
        self.assertNotIn(result.domain, NEW_DOMAINS, result.to_dict())
        self.assertTrue(NEW_DOMAINS.isdisjoint(c.domain for c in result.candidates))
        bay = self.elevator.summon(text, top_k=100)
        self.assertNotIn(bay.primary_domain, NEW_DOMAINS)
        self.assertTrue(NEW_DOMAINS.isdisjoint(d.domain for d in bay.matched_domains))

    def test_repository_status_and_security_paragraphs_are_not_captured(self) -> None:
        cases = (
            # SC-SOV-TRADE-001_SOVEREIGN_BILATERAL_AUTH_EXCHANGE.md
            "These decide the shape of the build. Several assumptions in this draft "
            "change depending on the answers.",
            "No requirement counts as met without an executable test and recorded "
            "result. Status stays `not implemented` until the test runs against a real build.",
            # SCC-001-AC_ANTI_CAPTURE.md
            "The oracle therefore still does not fully pass, Phase 4 ML stays gated, "
            "and GOLD stays withheld.",
            "### Strict Role-Edge Constraints\nOnly typed edges permitted by the "
            r"table below may exist in $\mathcal{G}_A$:",
            # SC-DV-001_PURPOSE_PRESERVATION.md
            "**Implementation revision:** 0.1.0rc2; source catalogue remains 0.1.0rc1. "
            "**Status:** proposed, explicit-only, non-executing; no GOLD or empirical certification.",
            # SC-MAFUBA-001_v1.1.0-rc2.md: previously captured on all three surfaces.
            r"**Three-term counters (F9).** $\mathcal{R}_{\mathrm{execution}}$, "
            r"$\mathcal{R}_{\mathrm{enforcement}}$, and $\mathcal{R}_{\mathrm{reserve}}$ "
            r"are accounted as separate counters. Enforcement cost is billed to "
            r"$\mathcal{R}_{\mathrm{enforcement}}$, not hidden inside a single "
            r"undifferentiated used-total. The derived quantity "
            r"$\mathcal{R}_{\mathrm{used}} = \mathcal{R}_{\mathrm{execution}} + "
            r"\mathcal{R}_{\mathrm{enforcement}}$ is a convenience sum only. "
            "The reserve counter is untouchable by admission; shutdown may debit "
            "only against the reserved envelope.",
            # A status sentence must not outrank this entry's existing home.
            "`SC-WOW-RES-001` carries no provisional default.",
        )
        for text in cases:
            with self.subTest(text=text):
                self.assertNoNewDomain(text)

    def test_generic_phrases_are_not_subject_anchors(self) -> None:
        for text in (
            "The derived quantity is a convenience sum of execution and enforcement cost.",
            "The sampling assumption states that every household has equal probability.",
            "The operating timescale of the pump is ten seconds.",
            "The claimed optimum is the lowest travel cost.",
            "The scalar summary of today's expenses is a total of twenty dollars.",
            "The administrator restored access to the shared folder.",
            "The interface binding connects the button to a callback.",
            "A revisable response can be edited until the form is submitted.",
            "The duplicate control was removed from the toolbar.",
        ):
            with self.subTest(text=text):
                self.assertNoNewDomain(text)

    def test_subject_paraphrases_still_reach_both_domains(self) -> None:
        cases = (
            ("symbolic_correspondence", "Match the correspondence chart to its source; "
             "a shared label does not establish an identical role."),
            ("symbolic_correspondence", "Capture deduplication should prevent two "
             "screenshots of the same card from counting as independent evidence."),
            ("symbolic_correspondence", "A typed relation records whether a symbol "
             "creates or controls another instead of merging those edges."),
            ("coordination_coherence", "Several correlated agents can repeat a shared "
             "error, so a unanimous answer does not establish independent corroboration."),
            ("coordination_coherence", "Measure phase synchrony separately from correct "
             "answers when an ensemble copies its initial guesses."),
            ("coordination_coherence", "A stale feedback loop can correct yesterday's "
             "state after the situation has changed."),
        )
        for expected, text in cases:
            with self.subTest(domain=expected, text=text):
                self.assertEqual(_infer_domain(SemanticPacket(raw_input=text)), expected)
                result = self.router.route(text)
                self.assertEqual((result.outcome, result.domain), (ROUTED, expected))
                self.assertEqual(self.elevator.summon(text).primary_domain, expected)

    def test_explicit_domain_requests_and_subject_separators_remain_supported(self) -> None:
        for domain in sorted(NEW_DOMAINS):
            for text in (domain, domain.replace("_", " ").upper(), domain.replace("_", "-")):
                with self.subTest(domain=domain, text=text):
                    result = self.router.route(text)
                    self.assertEqual((result.outcome, result.domain), (ROUTED, domain))
                    self.assertEqual(self.elevator.summon(text).primary_domain, domain)
        text = "A stale-feedback loop corrects an earlier state using delayed observations."
        self.assertEqual(self.router.route(text).domain, "coordination_coherence")
        self.assertEqual(self.elevator.summon(text).primary_domain, "coordination_coherence")

    def test_anchor_fragments_do_not_count_as_whole_subject_phrases(self) -> None:
        for text in (
            "A nonsymbolic correspondencesuffix catalogue keeps each chart statement, tally and mapping apart.",
            "Oversynchronizationsuffix keeps agreement, phase alignment, delay and independent answers in a scalar summary.",
        ):
            with self.subTest(text=text):
                self.assertNoNewDomain(text)

    def test_existing_domains_keep_unanchored_narrow_term_routing(self) -> None:
        for text, expected in (
            ("PagedAttention", "kv_cache_inference"),
            ("Android Verified Boot Knox StrongBox KeyMint", "mobile_security"),
            ("The AI is fully autonomous. Actually, it needs human approval for every action.",
             "reward_hijacking"),
        ):
            with self.subTest(text=text):
                result = self.router.route(text)
                self.assertEqual((result.outcome, result.domain), (ROUTED, expected))

    def test_entry_lift_cannot_reintroduce_an_ineligible_domain(self) -> None:
        # Simulate a future entry linked to a new domain. Generic entry text or
        # the entry ID alone must not bypass the same gate on either surface.
        self.elevator._ensure_ready()
        with mock.patch.dict(self.elevator._entry_to_domain_hint,
                             {"SC-IT-OCTO-RNA-EDIT-001": "coordination_coherence"}):
            self.assertNoNewDomain("SC-IT-OCTO-RNA-EDIT-001")


if __name__ == "__main__":
    unittest.main()
