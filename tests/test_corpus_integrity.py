"""Compiled-corpus verification and fail-closed (strict) Domain Elevator loading."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest import mock

from semantic_compiler.expansion import elevator as elevator_module
from semantic_compiler.expansion.corpus_integrity import (
    STRICT_CORPUS_ENV,
    CorpusIntegrityError,
    recompute_entry_confidence,
    recompute_manifest_confidences,
    verify_compiled_corpus,
)
from semantic_compiler.expansion.elevator import DEFAULT_COMPILED_ENTRIES_DIR, DomainElevator


class CorpusIntegrityTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.corpus = Path(self._tmp.name) / "compiled_entries"
        shutil.copytree(DEFAULT_COMPILED_ENTRIES_DIR, self.corpus)
        self.manifest = json.loads((self.corpus / "manifest.json").read_text(encoding="utf-8"))
        self.first = self.manifest["entries"][0]["file"]
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop(STRICT_CORPUS_ENV, None)

    def _strict(self) -> DomainElevator:
        return DomainElevator(compiled_entries_dir=self.corpus, auto_refresh=False, strict_corpus=True)

    def test_the_shipped_corpus_matches_its_manifest(self) -> None:
        report = verify_compiled_corpus(DEFAULT_COMPILED_ENTRIES_DIR)
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["expected"], len(self.manifest["entries"]))
        self.assertEqual(len(report["verified"]), report["expected"])
        self.assertEqual(len(report["manifest_sha256"]), 64)
        slots = self._strict().stats["compiled_entry_slots"]
        self.assertEqual(slots, report["expected"])

    def test_one_changed_byte_is_reported_and_refused(self) -> None:
        path = self.corpus / self.first
        data = bytearray(path.read_bytes())
        data[len(data) // 2] ^= 0x01
        path.write_bytes(bytes(data))
        report = verify_compiled_corpus(self.corpus)
        self.assertFalse(report["ok"])
        self.assertEqual(report["hash_mismatch"], [self.first])
        with self.assertRaises(CorpusIntegrityError) as caught:
            self._strict().stats
        self.assertIn(self.first, str(caught.exception))

    def test_an_unlisted_entry_is_reported_and_refused(self) -> None:
        shutil.copy(self.corpus / self.first, self.corpus / "zz_unlisted_extra.jsonl")
        report = verify_compiled_corpus(self.corpus)
        self.assertEqual(report["unlisted"], ["zz_unlisted_extra.jsonl"])
        self.assertFalse(report["ok"])
        with self.assertRaises(CorpusIntegrityError):
            self._strict().stats

    def test_a_missing_listed_entry_is_reported_and_refused(self) -> None:
        (self.corpus / self.first).unlink()
        report = verify_compiled_corpus(self.corpus)
        self.assertEqual(report["missing"], [self.first])
        with self.assertRaises(CorpusIntegrityError):
            self._strict().stats

    def test_a_manifest_that_points_outside_the_directory_is_invalid(self) -> None:
        self.manifest["entries"][0]["file"] = "../" + self.first
        (self.corpus / "manifest.json").write_text(json.dumps(self.manifest), encoding="utf-8")
        report = verify_compiled_corpus(self.corpus)
        self.assertFalse(report["ok"])
        self.assertTrue(report["invalid_manifest"])

    def test_missing_directory_or_manifest_is_never_ok(self) -> None:
        absent = verify_compiled_corpus(Path(self._tmp.name) / "nowhere")
        self.assertFalse(absent["directory_present"])
        self.assertFalse(absent["ok"])
        (self.corpus / "manifest.json").unlink()
        self.assertFalse(verify_compiled_corpus(self.corpus)["ok"])
        with self.assertRaises(CorpusIntegrityError):
            DomainElevator(
                compiled_entries_dir=Path(self._tmp.name) / "nowhere", auto_refresh=False, strict_corpus=True
            ).stats

    def test_default_loading_is_unchanged_and_permissive(self) -> None:
        shutil.copy(self.corpus / self.first, self.corpus / "zz_unlisted_extra.jsonl")
        loose = DomainElevator(compiled_entries_dir=self.corpus, auto_refresh=False)
        self.assertGreaterEqual(loose.stats["compiled_entry_slots"], len(self.manifest["entries"]))

    def test_environment_variable_turns_strict_mode_on(self) -> None:
        (self.corpus / self.first).unlink()
        os.environ[STRICT_CORPUS_ENV] = "1"
        with self.assertRaises(CorpusIntegrityError):
            DomainElevator(compiled_entries_dir=self.corpus, auto_refresh=False).stats
        # An explicit argument still wins over the environment.
        DomainElevator(compiled_entries_dir=self.corpus, auto_refresh=False, strict_corpus=False).stats

    def test_missing_default_corpus_warns_instead_of_passing_silently(self) -> None:
        nowhere = Path(self._tmp.name) / "not_installed"
        with mock.patch.object(elevator_module, "DEFAULT_COMPILED_ENTRIES_DIR", nowhere):
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                stats = DomainElevator(auto_refresh=False).stats
        self.assertEqual(stats["compiled_entry_slots"], 0)
        self.assertTrue(
            any(issubclass(w.category, RuntimeWarning) and "compiled-entry corpus" in str(w.message) for w in caught)
        )
        # A directory the caller chose explicitly is the caller's business: no warning.
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            DomainElevator(compiled_entries_dir=nowhere, auto_refresh=False).stats
        self.assertFalse([w for w in caught if "compiled-entry corpus" in str(w.message)])


class ManifestConfidenceCoherenceTests(unittest.TestCase):
    """Manifest confidence must be recomputable from entry scores (K-12).

    The frozen manifest (2026-12-02) carries 41 stale confidence values that
    contradict the entry files and the manifest's own notes. Republishing a
    synced manifest is a release decision, so these tests pin the recompute
    rule against the real corpus, prove applying the tool converges to zero
    residual divergence without mutating anything, and pin the known-stale
    count — any new drift fails the suite.
    """

    ENTRIES_DIR = Path(__file__).resolve().parent.parent / "calibration_output" / "compiled_entries"
    KNOWN_STALE_COUNT = 41

    def _reference_rule(self, entry: dict) -> tuple[float, str]:
        """Independently extracted source score: iq score, else declared confidence."""
        path = self.ENTRIES_DIR / entry["file"]
        fallback = None
        with path.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                quality = rec.get("isomorphism_quality")
                if isinstance(quality, dict):
                    score = quality.get("score")
                    if isinstance(score, (int, float)) and not isinstance(score, bool):
                        return float(score), "isomorphism_quality"
                if fallback is None:
                    conf = rec.get("confidence")
                    if isinstance(conf, (int, float)) and not isinstance(conf, bool):
                        fallback = float(conf)
        return fallback, "declared_confidence"

    def test_recompute_rule_equals_entry_scores_for_every_entry(self):
        manifest = json.loads((self.ENTRIES_DIR / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["entries"]), 69)
        branches = {"isomorphism_quality": 0, "declared_confidence": 0}
        for entry in manifest["entries"]:
            expected, branch = self._reference_rule(entry)
            self.assertIsNotNone(expected, entry["entry_id"])
            branches[branch] += 1
            self.assertEqual(
                recompute_entry_confidence(self.ENTRIES_DIR / entry["file"]),
                expected,
                entry["entry_id"],
            )
        # The two pre-gate modules (SC-TIG-001, SC-CT-001) resolve through the
        # declared-confidence fallback; every other entry through its score.
        self.assertEqual(branches, {"isomorphism_quality": 67, "declared_confidence": 2})

    def test_frozen_manifest_stale_count_is_pinned_and_tool_converges(self):
        raw = (self.ENTRIES_DIR / "manifest.json").read_text(encoding="utf-8")
        manifest = json.loads(raw)
        result = recompute_manifest_confidences(manifest, self.ENTRIES_DIR)
        self.assertEqual(result["unscored"], [])
        self.assertEqual(len(result["divergences"]), self.KNOWN_STALE_COUNT)
        # The tool never mutates its input or writes the manifest.
        self.assertEqual(json.dumps(manifest, sort_keys=True), json.dumps(json.loads(raw), sort_keys=True))
        # The synced manifest has zero residual divergence.
        again = recompute_manifest_confidences(result["manifest"], self.ENTRIES_DIR)
        self.assertEqual(again["divergences"], [])
        self.assertEqual(again["unscored"], [])


if __name__ == "__main__":
    unittest.main()
