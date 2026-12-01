"""Print local checkout version/corpus facts without importing the compiler.

Usage: python scripts/repository_status.py
This is a local inventory, not verification of GitHub Releases or deployment.
"""
import json
from collections import Counter
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def inventory(root=ROOT):
    package = (root / "pyproject.toml").read_text(encoding="utf-8")
    packet = (root / "core" / "packet.py").read_text(encoding="utf-8")
    project = package.split("[project]", 1)[1].split("\n[", 1)[0]
    package_version = re.search(r'^version\s*=\s*"([^"]+)"', project, re.M).group(1)
    kernel_version = re.search(r'^COMPILER_VERSION\s*=\s*"([^"]+)"', packet, re.M).group(1)
    manifest = json.loads((root / "calibration_output/compiled_entries/manifest.json").read_text(encoding="utf-8"))
    entries = manifest["entries"]
    templates = root / "expansion/templates"
    schemas = sorted(p.name for p in (root / "schemas").glob("*.schema.json"))
    return {
        "package_version": package_version,
        "kernel_version": kernel_version,
        "versions_match": package_version == kernel_version,
        "canonical_manifest_compiler_version": manifest["compiler_version"],
        "canonical_entries": len(entries),
        "canonical_classifications": dict(sorted(Counter(e["classification"] for e in entries).items())),
        "domain_templates": sum(p.is_file() and p.suffix in (".yaml", ".yml") for p in templates.iterdir()),
        "schema_files": schemas,
        "proposed_entries": sorted(p.stem for p in (root / "calibration_output/proposed_entries").glob("*.jsonl")),
        "published_release": "CHECK_GITHUB_RELEASES_SEPARATELY",
    }


if __name__ == "__main__":
    result = inventory()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["versions_match"] else 1)
