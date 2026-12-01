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


if __name__ == "__main__":
    unittest.main()
