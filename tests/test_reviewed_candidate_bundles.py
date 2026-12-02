"""Public release boundaries for source-minimized candidate bundles."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
BUNDLE_RELATIVE = Path("calibration_output/candidate_bundles/2026-12-02")
BUNDLE = ROOT / BUNDLE_RELATIVE
PUBLIC_SCOPE = "SOURCE_MINIMIZED_PUBLIC_DERIVATIVE"


class ReviewedCandidateBundleTests(unittest.TestCase):
    def test_public_bundle_checksums_cover_exactly_its_source_files(self):
        declared = {}
        for line in (BUNDLE / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, relative = line.split(maxsplit=1)
            relative = relative.lstrip("*")
            path = (BUNDLE / relative).resolve()
            self.assertTrue(path.is_relative_to(BUNDLE.resolve()), relative)
            self.assertNotIn(relative, declared)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest, relative)
            declared[relative] = digest
        actual = {
            str(path.relative_to(BUNDLE)) for path in BUNDLE.rglob("*")
            if path.is_file() and path.name != "SHA256SUMS.txt"
            and "__pycache__" not in path.parts and path.suffix != ".pyc"
        }
        self.assertEqual(set(declared), actual)

    def test_candidates_are_ungraded_public_derivatives_outside_canonical_corpus(self):
        manifest = json.loads((ROOT / "calibration_output/compiled_entries/manifest.json").read_text(encoding="utf-8"))
        canonical = {entry["entry_id"] for entry in manifest["entries"]}
        candidates = []
        for module, count in (("patterns", 10), ("coherence", 8)):
            paths = sorted((BUNDLE / module / "proposed_entries").glob("PC-*.jsonl"))
            self.assertEqual(len(paths), count)
            for path in paths:
                row = json.loads(path.read_text(encoding="utf-8"))
                md = row["metadata"]
                candidates.append(md["entry_id"])
                self.assertEqual(md["entry_revision"], "0.2.2rc1")
                self.assertEqual(md["publication_scope"], PUBLIC_SCOPE)
                self.assertEqual(md["status"], "PROPOSED_UNGRADED")
                self.assertIs(md["runtime_loaded"], False)
                self.assertIs(md["gold_awarded"], False)
                self.assertIs(row["training_ready"], False)
                self.assertEqual(row["training_payloads"], {})
                self.assertNotIn(md["entry_id"], canonical)
        self.assertEqual(len(candidates), 18)
        self.assertEqual(len(set(candidates)), 18)

    def test_private_archive_roots_are_absent(self):
        self.assertFalse((ROOT / "patches/incoming-20261202").exists())
        forbidden = {"input", "original", "rev1", "review", "reference"}
        for path in BUNDLE.rglob("*"):
            relative = path.relative_to(BUNDLE)
            self.assertTrue(forbidden.isdisjoint(relative.parts), str(relative))
            self.assertNotIn(path.suffix.lower(), {".zip", ".pdf", ".png", ".jpg", ".jpeg"})

    def test_rebuild_requires_only_public_definitions_and_public_schema_shape(self):
        # Give builders only their public source and three public schema/ID inputs.
        # Neither the private archive nor the checked-in generated output is present.
        with tempfile.TemporaryDirectory(prefix="candidate_public_rebuild_") as td:
            clean = Path(td)
            clean_bundle = clean / BUNDLE_RELATIVE
            shutil.copytree(BUNDLE / "common", clean_bundle / "common",
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            for relative in (
                "calibration_output/compiled_entries/SC-WW-RETAIN-001.jsonl",
                "calibration_output/proposed_entries/SC-EXIT-001.jsonl",
                "calibration_output/compiled_entries/manifest.json",
            ):
                target = clean / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / relative, target)
            for module in ("patterns", "coherence"):
                shutil.copytree(BUNDLE / module / "build", clean_bundle / module / "build",
                                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
                out = clean_bundle / module / "proposed_entries"
                result = subprocess.run(
                    [sys.executable, "-B", str(clean_bundle / module / "build/generate.py"),
                     "--repo", str(clean), "--out", str(out)],
                    cwd=clean, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
                    text=True, capture_output=True, timeout=120,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                expected = BUNDLE / module / "proposed_entries"
                old = {p.name: p.read_bytes() for p in expected.iterdir() if p.is_file()}
                new = {p.name: p.read_bytes() for p in out.iterdir() if p.is_file()}
                self.assertEqual(set(new), set(old), module)
                for name in old:
                    self.assertEqual(new[name], old[name], f"{module}/{name}")

    def test_recomputation_fixtures_corruptions_and_template_traceability(self):
        result = subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts/verify_candidate_bundles.py"), "--repo", str(ROOT)],
            cwd=ROOT,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
            text=True, capture_output=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
