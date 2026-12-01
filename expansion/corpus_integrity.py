"""Integrity check for a compiled-entry directory against its ``manifest.json``.

The manifest records a SHA-256 digest and a byte count for every compiled entry.
Nothing verified them at load time: the Domain Elevator loaded every ``*.jsonl``
file it found, listed or not, and returned an empty corpus when the directory was
absent. ``verify_compiled_corpus`` reports the difference between what the manifest
promises and what is on disk. ``DomainElevator(strict_corpus=True)``, or the
environment variable ``SEMANTIC_COMPILER_STRICT_CORPUS=1``, refuses to build on any
difference.

Limits. The manifest is not signed: this detects accidental damage, a partial
install and stray files, and it detects tampering only if the manifest itself is
trusted (pin its digest in the host). Verification and loading are two separate
reads of the directory, so directory permissions still matter.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

STRICT_CORPUS_ENV = "SEMANTIC_COMPILER_STRICT_CORPUS"
_TRUE = {"1", "true", "yes", "on"}
_PROBLEM_KEYS = ("missing", "size_mismatch", "hash_mismatch", "unlisted", "invalid_manifest")


def strict_corpus_from_environment() -> bool:
    """True when SEMANTIC_COMPILER_STRICT_CORPUS asks for fail-closed corpus loading."""
    return os.environ.get(STRICT_CORPUS_ENV, "").strip().lower() in _TRUE


def verify_compiled_corpus(directory: Path | str) -> dict[str, Any]:
    """Compare ``directory`` with its manifest. Reads files; never modifies anything.

    Returns a report. ``ok`` is True only if the directory and manifest exist, the
    manifest lists at least one entry, every listed file is present with the
    recorded size and SHA-256 digest, and no unlisted ``*.jsonl`` file is present.
    """
    directory = Path(directory)
    report: dict[str, Any] = {
        "directory": str(directory),
        "directory_present": directory.is_dir(),
        "manifest_present": False,
        "manifest_sha256": None,
        "expected": 0,
        "verified": [],
        "missing": [],
        "size_mismatch": [],
        "hash_mismatch": [],
        "unlisted": [],
        "invalid_manifest": [],
        "ok": False,
    }
    if not report["directory_present"]:
        return report
    on_disk = sorted(p.name for p in directory.glob("*.jsonl"))
    manifest_path = directory / "manifest.json"
    if not manifest_path.is_file():
        report["unlisted"] = on_disk
        return report
    report["manifest_present"] = True
    raw = manifest_path.read_bytes()
    report["manifest_sha256"] = hashlib.sha256(raw).hexdigest()
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except ValueError:
        report["invalid_manifest"].append("manifest.json is not valid UTF-8 JSON")
        report["unlisted"] = on_disk
        return report
    entries = manifest.get("entries") if isinstance(manifest, dict) else None
    if not isinstance(entries, list):
        report["invalid_manifest"].append("manifest.json has no 'entries' list")
        report["unlisted"] = on_disk
        return report

    listed: set[str] = set()
    for index, item in enumerate(entries):
        name = item.get("file") if isinstance(item, dict) else None
        digest = item.get("sha256") if isinstance(item, dict) else None
        if not isinstance(name, str) or not name or Path(name).name != name or not name.endswith(".jsonl"):
            report["invalid_manifest"].append(f"entry {index}: unusable file name {name!r}")
            continue
        if name in listed:
            report["invalid_manifest"].append(f"entry {index}: {name} listed twice")
            continue
        listed.add(name)
        if not isinstance(digest, str) or len(digest) != 64:
            report["invalid_manifest"].append(f"entry {index}: {name} has no SHA-256 digest")
            continue
        path = directory / name
        if not path.is_file() or path.is_symlink():
            report["missing"].append(name)
            continue
        data = path.read_bytes()
        declared = item.get("bytes")
        if declared is not None and str(declared).strip() != str(len(data)):
            report["size_mismatch"].append(name)
        if hashlib.sha256(data).hexdigest() != digest.lower():
            report["hash_mismatch"].append(name)
            continue
        if name not in report["size_mismatch"]:
            report["verified"].append(name)

    report["expected"] = len(listed)
    report["unlisted"] = [name for name in on_disk if name not in listed]
    report["ok"] = bool(listed) and not any(report[key] for key in _PROBLEM_KEYS)
    return report


class CorpusIntegrityError(ValueError):
    """The compiled corpus does not match its manifest (or is absent) in strict mode."""

    def __init__(self, report: dict[str, Any]) -> None:
        self.report = report
        if not report.get("directory_present"):
            detail = "directory not found"
        elif not report.get("manifest_present"):
            detail = "manifest.json not found"
        else:
            parts = [f"{key}={report[key]}" for key in _PROBLEM_KEYS if report.get(key)]
            detail = "; ".join(parts) or "manifest lists no entries"
        super().__init__(f"compiled corpus failed verification at {report.get('directory')}: {detail}")
