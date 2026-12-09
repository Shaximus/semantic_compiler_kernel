"""pyproject.toml must ship every package and data file the code loads at import/run time.

The V3.0.0 wheel omitted ``expansion.gem_decode`` and ``expansion.gem_forge`` (imported
unconditionally by ``expansion/__init__``), the 19 domain templates and the gem corpus
snapshot, so ``import semantic_compiler.expansion`` raised ModuleNotFoundError after install.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    tomllib = None


@unittest.skipIf(tomllib is None, "tomllib requires Python 3.11+")
class PackagingConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = tomllib.loads((REPO / "pyproject.toml").read_text())
        cls.setuptools = cls.config["tool"]["setuptools"]

    def test_every_package_directory_is_listed(self) -> None:
        listed = set(self.setuptools["packages"])
        found = {"semantic_compiler"}
        for init in REPO.rglob("__init__.py"):
            relative = init.parent.relative_to(REPO)
            if not relative.parts:
                continue
            # Keep the walk repository-dependent: the documented setup creates
            # an in-repo .venv (README installation section), and packaging
            # outputs land in build/ and dist/. Hidden directories are never
            # importable package components. Without these skips the gate
            # fails on the documented setup itself (coherence audit K-11).
            if relative.parts[0] in {"tests", "scripts", "build", "dist"} or any(
                part.startswith(".") for part in relative.parts
            ):
                continue
            found.add("semantic_compiler." + ".".join(relative.parts))
        self.assertEqual(found - listed, set(), "package directories missing from pyproject")
        self.assertEqual(listed - found, set(), "pyproject lists packages that do not exist")

    def test_runtime_data_files_are_covered_by_package_data(self) -> None:
        data = self.setuptools["package-data"]
        self.assertIn("templates/*.yaml", data["semantic_compiler.expansion"])
        self.assertIn("schemas/*.json", data["semantic_compiler.expansion"])
        self.assertIn("data/*.json", data["semantic_compiler.expansion.gem_forge"])
        self.assertIn("schemas/*.json", data["semantic_compiler"])
        self.assertIn("CANARY.json", data["semantic_compiler"])
        self.assertIn("COMMERCIAL_LICENSE.md", data["semantic_compiler"])
        # The globs and provenance/licensing files must exist on disk.
        self.assertTrue(list((REPO / "expansion" / "templates").glob("*.yaml")))
        self.assertTrue(list((REPO / "expansion" / "gem_forge" / "data").glob("*.json")))
        self.assertTrue(list((REPO / "expansion" / "schemas").glob("*.json")))
        self.assertTrue(list((REPO / "schemas").glob("*.json")))
        self.assertTrue((REPO / "CANARY.json").is_file())
        self.assertTrue((REPO / "COMMERCIAL_LICENSE.md").is_file())

    def test_compiled_corpus_ships_with_the_package(self) -> None:
        """The router and Domain Elevator load calibration_output/compiled_entries at run time.

        A wheel without it compiles the same input to a different decision than the
        source tree, so the corpus and its manifest are package data, not optional extras.
        """
        import fnmatch
        import json

        corpus = REPO / "calibration_output" / "compiled_entries"
        prefix = "calibration_output/compiled_entries/"
        globs = [g for g in self.setuptools["package-data"]["semantic_compiler"] if g.startswith(prefix)]
        self.assertIn(prefix + "manifest.json", globs)
        listed = [e["file"] for e in json.loads((corpus / "manifest.json").read_text())["entries"]]
        self.assertTrue(listed)
        on_disk = sorted(p.name for p in corpus.glob("*.jsonl"))
        self.assertEqual(sorted(listed), on_disk, "manifest and directory disagree")
        for name in listed:
            self.assertTrue(
                any(fnmatch.fnmatch(prefix + name, g) for g in globs),
                f"{name} is not matched by any package-data pattern",
            )
        self.assertIn("calibration_output/compiled_entries", (REPO / "MANIFEST.in").read_text())

    def test_sdist_manifest_includes_provenance_and_commercial_license(self) -> None:
        manifest_path = REPO / "MANIFEST.in"
        self.assertTrue(manifest_path.is_file(), "MANIFEST.in must exist for sdist packaging")
        manifest = manifest_path.read_text()
        self.assertIn("CANARY.json", manifest)
        self.assertIn("COMMERCIAL_LICENSE.md", manifest)
        self.assertIn("LICENSE", manifest)

    def test_project_urls_are_declared(self) -> None:
        urls = self.config["project"].get("urls", {})
        for key in ("Homepage", "Repository", "Discussions", "Commercial License", "Funding"):
            self.assertIn(key, urls, f"missing [project.urls] key: {key}")
            self.assertTrue(urls[key].startswith("https://"), f"URL for {key} must be https")

    def test_funding_yml_has_no_invalid_mailto_override(self) -> None:
        funding = REPO / ".github" / "FUNDING.yml"
        if funding.exists():
            text = funding.read_text()
            self.assertNotIn("mailto:", text, "GitHub FUNDING.yml rejects mailto: custom URIs")


class CanarySnapshotPinTests(unittest.TestCase):
    """CANARY.json is a frozen historical snapshot, not a live watermark (audit D-3).

    The canary token was minted at the 2026-11-16 AGPL-transition event while
    the package was 3.5.0, and README's version table documents it as a static
    provenance snapshot that is not kept in lockstep with releases. These pins
    keep the file's version/date fields and the package docstring token equal
    to that documented snapshot, so the token cannot drift silently; a
    deliberate re-mint must update this test.
    """

    SNAPSHOT_VERSION = "3.5.0"
    SNAPSHOT_DATE = "2026-11-16"
    SNAPSHOT_TOKEN = "CANARY-SCK-v3.5.0-20261116-REFLEXION-PROVENANCE-b891e4a830"

    def test_canary_fields_match_the_documented_snapshot(self) -> None:
        import json

        from semantic_compiler import __canary_token__

        canary = json.loads((REPO / "CANARY.json").read_text(encoding="utf-8"))
        self.assertEqual(canary["version"], self.SNAPSHOT_VERSION)
        self.assertTrue(
            canary["release_timestamp"].startswith(self.SNAPSHOT_DATE),
            canary["release_timestamp"],
        )
        self.assertEqual(canary["canary_token"], self.SNAPSHOT_TOKEN)
        self.assertEqual(__canary_token__, canary["canary_token"])
        # The token embeds its own version and date; keep all three consistent.
        self.assertIn(f"v{self.SNAPSHOT_VERSION}", canary["canary_token"])
        self.assertIn(self.SNAPSHOT_DATE.replace("-", ""), canary["canary_token"])


if __name__ == "__main__":
    unittest.main()
