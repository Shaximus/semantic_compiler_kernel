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

import copy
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


def recompute_entry_confidence(entry_path: Path | str) -> float | None:
    """The entry file's source-of-truth confidence for manifest sync.

    Build-time rule (coherence audit K-12): the entry's
    ``isomorphism_quality.score``; when the entry file carries none (the
    pre-gate modules SC-TIG-001 and SC-CT-001), the first declared numeric
    ``confidence`` in the file. Returns None when the file yields neither.
    """
    path = Path(entry_path)
    fallback: float | None = None
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if not isinstance(record, dict):
                continue
            quality = record.get("isomorphism_quality")
            if isinstance(quality, dict):
                score = quality.get("score")
                if isinstance(score, (int, float)) and not isinstance(score, bool):
                    return float(score)
            if fallback is None:
                confidence = record.get("confidence")
                if isinstance(confidence, (int, float)) and not isinstance(confidence, bool):
                    fallback = float(confidence)
    return fallback


def recompute_manifest_confidences(
    manifest: dict[str, Any], entries_dir: Path | str
) -> dict[str, Any]:
    """Recompute every listed entry's ``confidence`` from its entry file.

    Returns ``{"manifest": synced_deep_copy, "divergences": [...],
    "unscored": [...]}``. Each divergence row carries entry_id, recorded and
    recomputed values; entries whose file yields no score keep their recorded
    value and are reported separately under ``unscored``. Never writes
    anything: republishing the manifest with synced confidences is a release
    decision, not a side effect of this tool.
    """
    entries_dir = Path(entries_dir)
    synced = copy.deepcopy(manifest)
    divergences: list[dict[str, Any]] = []
    unscored: list[dict[str, Any]] = []
    entries = synced.get("entries") if isinstance(synced, dict) else None
    if not isinstance(entries, list):
        return {"manifest": synced, "divergences": divergences, "unscored": unscored}
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        name = entry.get("file")
        recomputed = recompute_entry_confidence(entries_dir / name) if isinstance(name, str) and name else None
        recorded = entry.get("confidence")
        if recomputed is None:
            unscored.append({"entry_id": entry.get("entry_id"), "recorded": recorded})
            continue
        entry["confidence"] = recomputed
        if recorded != recomputed:
            divergences.append({
                "entry_id": entry.get("entry_id"),
                "recorded": recorded,
                "recomputed": recomputed,
            })
    return {"manifest": synced, "divergences": divergences, "unscored": unscored}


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
