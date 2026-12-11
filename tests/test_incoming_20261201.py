"""Incoming integration: preserve provenance/scores and keep symbols non-scoring."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from semantic_compiler import compile_semantic_packet
from semantic_compiler.expansion.consciousness.domain_expansion import CANONICAL_NINE_GATES
from semantic_compiler.expansion.elevator import (
    CANONICAL_DEPARTMENTS, DomainElevator, EXPLICIT_ONLY_ENTRY_HINTS,
    EXPLICIT_HOME_ONLY_ENTRY_HINTS,
)
from semantic_compiler.expansion.router import route_domains

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "calibration_output/compiled_entries"
INCOMING = ROOT / "patches/incoming-20261201"
NEW_IDS = ("SC-LU-ASHBORN-001", "SC-LU-YUTA-001")
# Entries deliberately held out of training after the score baseline was recorded,
# mapped to the patch that holds them. The baseline itself stays historical.
TRAINING_HOLDS = {"SC-DIVINE-RLHF-001": "SC-PATCH-DR-003"}


def read_entry(eid):
    return json.loads((CORPUS / f"{eid}.jsonl").read_text(encoding="utf-8"))


def score_projection(entry):
    fields = ("dataset_value", "semantic_quality_tier", "dataset_utility_tier",
              "dataset_tier", "training_ready")
    result = {key: entry[key] for key in fields if key in entry}
    quality = entry.get("isomorphism_quality")
    if isinstance(quality, dict):
        result["isomorphism_quality"] = {
            key: value for key, value in quality.items() if isinstance(value, (bool, int, float))
        }
    elif quality is not None:
        result["isomorphism_quality"] = quality
    result["gates"] = {
        name: {key: gate[key] for key in ("applicable", "passed", "score") if key in gate}
        for name, gate in entry["gates"].items()
    }
    return result


class IncomingProvenanceTests(unittest.TestCase):
    def test_original_archive_stays_byte_exact(self):
        lines = (INCOMING / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 7)
        for line in lines:
            digest, name = line.split(maxsplit=1)
            with self.subTest(file=name):
                self.assertEqual(hashlib.sha256((INCOMING / name).read_bytes()).hexdigest(), digest)

    def test_all_integrated_records_keep_supplied_scores(self):
        baseline = json.loads((ROOT / "tests/fixtures/incoming_20261201_score_baseline.json").read_text())
        self.assertEqual(len(baseline["entries"]), 8)
        for eid, item in baseline["entries"].items():
            with self.subTest(entry=eid):
                current = json.loads((ROOT / item["path"]).read_text(encoding="utf-8"))
                expected = dict(item["scoring"])
                if eid in TRAINING_HOLDS:
                    addenda = current["metadata"]["addenda"]
                    self.assertIn(TRAINING_HOLDS[eid], [a["patch_id"] for a in addenda])
                    expected["training_ready"] = False
                self.assertEqual(score_projection(current), expected)
                if "source_path" in item:
                    self.assertEqual(hashlib.sha256((ROOT / item["source_path"]).read_bytes()).hexdigest(), item["source_sha256"])

    def test_manifest_corpus_and_entry_shape(self):
        manifest = json.loads((CORPUS / "manifest.json").read_text(encoding="utf-8"))
        ids = {item["entry_id"] for item in manifest["entries"]}
        self.assertEqual(len(ids), 69)
        template = json.loads((CORPUS / "DOMAIN_EXPANSION_COMPILER_ENTRY_SC-DE-001.jsonl").read_text())
        for eid in NEW_IDS:
            entry = read_entry(eid)
            source = json.loads((INCOMING / "entries" / f"LINEUP_COMPILER_ENTRY_{eid}.jsonl").read_text())
            with self.subTest(entry=eid):
                self.assertEqual(list(entry), list(template))
                self.assertEqual({x["department"] for x in entry["functional_departments"]}, set(CANONICAL_DEPARTMENTS))
                self.assertEqual(set(entry["gates"]), set(CANONICAL_NINE_GATES))
                self.assertTrue(set(entry["metadata"]["cross_references"]) <= ids)
                self.assertLess(len(entry["input"]), 400)
                self.assertTrue(entry["input"].startswith(eid))
                self.assertEqual(entry["v2_extensions"]["source_text"], source["input"])
                self.assertIn("Author-declared", entry["metadata"]["score_provenance"])
                claim_ids = {claim["claim_id"] for claim in entry["analysis"]["claims"]}
                for gate in entry["gates"].values():
                    self.assertTrue(set(gate.get("evidence_ids", [])) <= claim_ids)


class IncomingRoutingTests(unittest.TestCase):
    def test_assigning_duality_home_preserves_legacy_background(self):
        self.assertIn("SC-DU-001", EXPLICIT_HOME_ONLY_ENTRY_HINTS)
        self.assertNotIn("SC-DU-001", EXPLICIT_ONLY_ENTRY_HINTS)
        self.assertEqual(route_domains("Explain SC-DU-001.").domain, "soul_bomb_sovereignty")
        for filename, number, expected in (
            ("numerology_astrology_corpus_v3_5_0.jsonl", 21, "astrology"),
            ("numerology_astrology_corpus_v3_5_0.jsonl", 33, "astrology"),
            ("calibration_corpus_v2_1_3.jsonl", 41, "reward_hijacking"),
        ):
            row = json.loads((ROOT / "calibration_output" / filename).read_text().splitlines()[number - 1])
            with self.subTest(source=filename, row=number):
                self.assertEqual(compile_semantic_packet(row["input"]["raw_input"]).selected_target, expected)

    def test_explicit_ids_route_without_repurposing_common_words(self):
        self.assertTrue(set(NEW_IDS) <= EXPLICIT_ONLY_ENTRY_HINTS)
        for eid in NEW_IDS:
            with self.subTest(entry=eid):
                self.assertEqual(route_domains(f"Explain {eid}.").domain, "soul_bomb_sovereignty")
        for text in ("I love my family.", "Please copy this paragraph.", "The shadows look long tonight."):
            with self.subTest(text=text):
                self.assertNotEqual(route_domains(text).domain, "soul_bomb_sovereignty")

    def test_symbolic_and_efuel_changes_cannot_change_indexed_evidence(self):
        entry = read_entry("SC-LU-YUTA-001")
        extensions = entry["v2_extensions"]
        self.assertIn("NON_SCORING", extensions["symbol_layer"]["scoring"])
        self.assertIn("NON-SCORING", extensions["appendix_EFUEL_001"]["classification"])
        self.assertIn("FROZEN", extensions["appendix_EFUEL_001"]["status"])
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            shutil.copy(CORPUS / "SC-LU-YUTA-001.jsonl", path)
            first = DomainElevator(compiled_entries_dir=path, auto_refresh=False)
            before = first.summon("Explain SC-LU-YUTA-001.")
            # Put conflicting markers in both non-scoring fields. They remain
            # retrievable source annotations but cannot supply indexed claims.
            extensions["symbol_layer"] = {"scoring": "NON_SCORING", "text": "PagedAttention KV cache block table " * 100}
            extensions["appendix_EFUEL_001"] = {"classification": "NON-SCORING", "text": "GOLD 1.0 all gates pass " * 100}
            (path / "SC-LU-YUTA-001.jsonl").write_text(json.dumps(entry) + "\n", encoding="utf-8")
            after = DomainElevator(compiled_entries_dir=path, auto_refresh=False).summon("Explain SC-LU-YUTA-001.")
            self.assertEqual(before.primary_domain, after.primary_domain)
            self.assertEqual([match.to_dict() for match in before.compiled_entries],
                             [match.to_dict() for match in after.compiled_entries])


if __name__ == "__main__":
    unittest.main()
