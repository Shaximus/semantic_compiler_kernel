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


class FrozenCorpusAdmissionCensusTests(unittest.TestCase):
    """Frozen corpora carry 34 pre-rule rows that violate the live admission invariant (audit D-4).

    The shipped invariant ("failed or incomplete applicable checks block
    positive training readiness", README) is enforced only in the live exporter
    (core/dataset.py); the published schemas carry no cross-field rule, and
    hash-frozen corpus rows predate the rule (v2.1.3 corpora from the initial
    commit; numerology corpus 567c4d1, 2026-11-23; rule 648481f, 2026-12-02)
    while carrying training_ready: true with a failed substrate_sovereignty
    gate. The frozen payloads cannot be rewritten without a republish decision
    (disclosed in docs/KNOWN_INCONSISTENCIES.md), so these tests pin the
    known-inconsistent census — the exact 34 sample ids and per-corpus counts —
    and the invariant that the set does not grow. Any new violating row fails
    the suite; a republish that clears the census drops the pin to empty and
    forces a deliberate test update.
    """

    CORPORA_DIR = Path(__file__).resolve().parent.parent / "calibration_output"
    EXPECTED_COUNTS = {
        "calibration_corpus_v2_1_3.jsonl": 1,
        "release_candidate_corpus_v2_1_3.jsonl": 32,
        "numerology_astrology_corpus_v3_5_0.jsonl": 1,
    }
    KNOWN_BLOCKING_GATE = "substrate_sovereignty"
    KNOWN_VIOLATION_IDS = frozenset({
        "LOGOS:SAMPLE:c387121e-7f0c-4f",
        "LOGOS:SAMPLE:9012fba3-6f4e-4d",
        "LOGOS:SAMPLE:66521b38-6dbd-49",
        "LOGOS:SAMPLE:3ba8ceed-98b7-48",
        "LOGOS:SAMPLE:1b7d47df-d87d-4b",
        "LOGOS:SAMPLE:9b4b5331-05b9-4e",
        "LOGOS:SAMPLE:e4cb35a6-8f78-4b",
        "LOGOS:SAMPLE:1c241d84-b787-41",
        "LOGOS:SAMPLE:5c7ecafc-9032-43",
        "LOGOS:SAMPLE:b90daf80-4140-40",
        "LOGOS:SAMPLE:e8ea2b13-a076-40",
        "LOGOS:SAMPLE:820d763b-c258-42",
        "LOGOS:SAMPLE:5a6ee1db-f921-4b",
        "LOGOS:SAMPLE:b87cd2ed-8a8e-4d",
        "LOGOS:SAMPLE:6084e22f-446e-42",
        "LOGOS:SAMPLE:be969b62-a91d-43",
        "LOGOS:SAMPLE:03d9c08b-5de6-4a",
        "LOGOS:SAMPLE:61301716-ae05-4a",
        "LOGOS:SAMPLE:c27f01df-0588-4b",
        "LOGOS:SAMPLE:1a37d684-c595-40",
        "LOGOS:SAMPLE:e0c8f3e6-7112-40",
        "LOGOS:SAMPLE:ec1c5787-0661-49",
        "LOGOS:SAMPLE:f3d470b1-1a4f-45",
        "LOGOS:SAMPLE:f0272e94-29a7-4e",
        "LOGOS:SAMPLE:5e27ca51-3461-42",
        "LOGOS:SAMPLE:6c8f7d7a-3e85-40",
        "LOGOS:SAMPLE:2e853a5a-db6a-42",
        "LOGOS:SAMPLE:9ef5bf30-8649-4d",
        "LOGOS:SAMPLE:ca92368c-13eb-47",
        "LOGOS:SAMPLE:5ba88425-59d8-4c",
        "LOGOS:SAMPLE:5067b295-927c-43",
        "LOGOS:SAMPLE:5067485c-03c4-44",
        "LOGOS:SAMPLE:627c1b40-3df8-44",
        "LOGOS:SAMPLE:acd337f1-fc2c-48",
    })

    def _violations(self, name: str) -> dict:
        """Rows with training_ready true and at least one failed applicable gate.

        Predicate mirrors the live exporter (core/dataset.py): applicable and
        passed is not True. All 34 pinned rows carry passed: false.
        """
        found = {}
        with (self.CORPORA_DIR / name).open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                row = json.loads(line)
                gates = row.get("semantic_compilation", {}).get("gates", {})
                failed = sorted(
                    gate for gate, record in gates.items()
                    if isinstance(record, dict)
                    and record.get("applicable") is True
                    and record.get("passed") is not True
                )
                if row.get("quality", {}).get("training_ready") is True and failed:
                    found[row["sample_id"]] = failed
        return found

    def test_known_inconsistent_census_is_pinned_and_does_not_grow(self):
        combined = {}
        for name, expected in self.EXPECTED_COUNTS.items():
            violations = self._violations(name)
            self.assertEqual(len(violations), expected, f"{name}: census drifted")
            for sample_id, failed in violations.items():
                self.assertEqual(failed, [self.KNOWN_BLOCKING_GATE], (name, sample_id))
                self.assertNotIn(sample_id, combined, f"{sample_id} appears in two corpora")
                combined[sample_id] = name
        self.assertEqual(set(combined), self.KNOWN_VIOLATION_IDS)
        self.assertEqual(len(self.KNOWN_VIOLATION_IDS), sum(self.EXPECTED_COUNTS.values()))
        self.assertEqual(sum(self.EXPECTED_COUNTS.values()), 34)


if __name__ == "__main__":
    unittest.main()
