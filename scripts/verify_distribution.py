#!/usr/bin/env python3
"""Build, install and check the distribution the way a consumer receives it.

Source-tree CI imports the repository directory itself. This script checks what
``pip install`` delivers instead:

  1. copy the working tree (tracked files plus untracked files that are not ignored)
     to a scratch directory;
  2. build the sdist and the wheel there with the project's own build backend;
  3. build a second wheel from the unpacked sdist and compare the two file lists;
  4. install the wheel into a fresh virtual environment;
  5. from a directory outside the source tree: import every module, verify the
     compiled corpus against its manifest, and compile a few fixed inputs;
  6. compile the same inputs from the source tree and require identical decisions.

Usage:
    python scripts/verify_distribution.py [--offline] [--work DIR] [--json FILE]

``--offline`` installs with ``--no-index --no-deps`` into an environment that can see
the current interpreter's site-packages, for machines without network access. Without
it the environment is isolated and pip resolves dependencies from the package index.

Both probes run with the virtual environment's interpreter, so the interpreter that
runs this script needs only the build backend (setuptools), not the runtime
dependencies. The source-tree probe puts the exported tree first on ``sys.path``.

Exit status is 0 only if every check passes. Nothing outside ``--work`` is written.
This is a packaging check. It is not a security audit or a production certification.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKER = "VERIFY_DISTRIBUTION_JSON:"
SKIP_DIRS = {".git", "build", "dist", "__pycache__", ".venv", "venv", ".pytest_cache"}

BUILD_SNIPPET = r"""
import importlib, re, sys
text = open("pyproject.toml", encoding="utf-8").read()
match = re.search(r'^build-backend\s*=\s*"([^"]+)"', text, re.M)
backend = importlib.import_module(match.group(1) if match else "setuptools.build_meta")
out = sys.argv[1]
if sys.argv[2] == "both":
    backend.build_sdist(out)
backend.build_wheel(out)
"""

PROBE = r"""
import importlib, json, os, pkgutil, sys, warnings
if len(sys.argv) > 1:
    sys.path.insert(0, sys.argv[1])
MARKER = %(marker)r
INPUTS = [
    "PagedAttention uses a block table.",
    "Apply SC-OMNI-001 to this reflected payload and report the dose threshold.",
    "Under SC-HS-001 the Hubble radius equals the Schwarzschild radius in flat FLRW.",
    "SC-SOV-TRADE-001: verify the bilateral receipt and the delegation chain.",
    "The meeting moved to Thursday.",
]
out = {"python": sys.version.split()[0]}
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    import semantic_compiler
    out["location"] = os.path.dirname(os.path.abspath(semantic_compiler.__file__))
    out["version"] = semantic_compiler.__version__
    failed, count = [], 0
    for mod in pkgutil.walk_packages(semantic_compiler.__path__, "semantic_compiler."):
        try:
            importlib.import_module(mod.name)
            count += 1
        except Exception as exc:  # report every failure, do not stop at the first
            failed.append([mod.name, type(exc).__name__, str(exc)[:200]])
    out["modules_imported"], out["modules_failed"] = count, failed
    from semantic_compiler.api import compile_json
    from semantic_compiler.expansion.elevator import DEFAULT_COMPILED_ENTRIES_DIR, DomainElevator
    try:
        from semantic_compiler.expansion.corpus_integrity import verify_compiled_corpus
        report = verify_compiled_corpus(DEFAULT_COMPILED_ENTRIES_DIR)
        out["corpus"] = {k: report[k] for k in report if k not in ("verified", "directory")}
        out["corpus"]["verified"] = len(report["verified"])
    except ImportError:
        out["corpus"] = None
    stats = DomainElevator(auto_refresh=False).stats
    out["slots"] = {k: stats[k] for k in ("domain_slots", "compiled_entry_slots", "invariant_class_slots")}
    out["decisions"] = {}
    for text in INPUTS:
        summary = compile_json(text)
        out["decisions"][text] = [summary.get("decision"), summary.get("dataset_tier"), summary.get("selected_target")]
out["corpus_warnings"] = sum("compiled-entry corpus" in str(w.message) for w in caught)
print(MARKER + json.dumps(out, sort_keys=True, default=str))
"""


def run(cmd, cwd, env=None):
    proc = subprocess.run(cmd, cwd=str(cwd), env=env, text=True, capture_output=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout[-4000:] + proc.stderr[-4000:])
        raise SystemExit(f"command failed ({proc.returncode}): {' '.join(map(str, cmd))}")
    return proc.stdout


def export_tree(dst: Path) -> int:
    """Copy the working tree without build products. Prefers git's view of the tree."""
    try:
        listing = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-co", "--exclude-standard", "-z"],
            capture_output=True, check=True,
        ).stdout.decode("utf-8")
        names = [n for n in listing.split("\0") if n]
    except (OSError, subprocess.CalledProcessError):
        names = []
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.endswith(".egg-info")]
            names += [os.path.relpath(os.path.join(base, f), ROOT) for f in files]
    copied = 0
    for name in names:
        source = ROOT / name
        if source.is_file():
            target = dst / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            copied += 1
    return copied


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def probe(python: Path, probe_path: Path, cwd: Path, extra_path: Path | None = None) -> dict:
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    cmd = [str(python), "-I", str(probe_path)] + ([str(extra_path)] if extra_path else [])
    for line in run(cmd, cwd, env).splitlines():
        if line.startswith(MARKER):
            return json.loads(line[len(MARKER):])
    raise SystemExit("probe produced no result")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--offline", action="store_true", help="no package index: --no-index --no-deps")
    parser.add_argument("--work", type=Path, help="scratch directory (default: a new temporary directory)")
    parser.add_argument("--json", type=Path, dest="json_out", help="write the full report here")
    args = parser.parse_args()

    work = (args.work or Path(tempfile.mkdtemp(prefix="sck_dist_"))).resolve()
    if ROOT == work or ROOT in work.parents:
        raise SystemExit("--work must be outside the source tree")
    for name in ("export", "dist", "dist_from_sdist", "sdist_unpacked", "venv", "outside", "source_pkg"):
        shutil.rmtree(work / name, ignore_errors=True)
    for name in ("export", "dist", "dist_from_sdist", "sdist_unpacked", "outside", "source_pkg"):
        (work / name).mkdir(parents=True)

    files = export_tree(work / "export")
    run([sys.executable, "-c", BUILD_SNIPPET, str(work / "dist"), "both"], work / "export")
    sdist = next((work / "dist").glob("*.tar.gz"))
    wheel = next((work / "dist").glob("*.whl"))

    with tarfile.open(sdist) as archive:
        extra = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}
        archive.extractall(work / "sdist_unpacked", **extra)
    (sdist_root,) = [p for p in (work / "sdist_unpacked").iterdir() if p.is_dir()]
    run([sys.executable, "-c", BUILD_SNIPPET, str(work / "dist_from_sdist"), "wheel"], sdist_root)
    wheel_from_sdist = next((work / "dist_from_sdist").glob("*.whl"))
    names_tree = set(zipfile.ZipFile(wheel).namelist())
    names_sdist = set(zipfile.ZipFile(wheel_from_sdist).namelist())

    venv_cmd = [sys.executable, "-m", "venv", str(work / "venv")]
    if args.offline:
        venv_cmd.insert(3, "--system-site-packages")
    run(venv_cmd, work)
    venv_python = work / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    pip = [str(venv_python), "-m", "pip", "install", "--quiet", "--disable-pip-version-check"]
    run(pip + (["--no-index", "--no-deps"] if args.offline else []) + [str(wheel)], work)

    probe_path = work / "probe.py"
    probe_path.write_text(PROBE % {"marker": MARKER}, encoding="utf-8")
    installed = probe(venv_python, probe_path, work / "outside")
    link = work / "source_pkg" / "semantic_compiler"
    try:
        os.symlink(work / "export", link, target_is_directory=True)
    except OSError:
        shutil.copytree(work / "export", link)
    # Same interpreter and dependencies as the installed probe; only the import path differs.
    source = probe(venv_python, probe_path, work / "outside", work / "source_pkg")

    declared = re.search(
        r'^version\s*=\s*"([^"]+)"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"), re.M
    ).group(1)
    source_manifest = json.loads(
        (ROOT / "calibration_output/compiled_entries/manifest.json").read_text(encoding="utf-8")
    )
    expected_entries = len(source_manifest["entries"])
    corpus = installed.get("corpus") or {}
    differing = sorted(t for t in source["decisions"] if source["decisions"][t] != installed["decisions"].get(t))

    checks = [
        ("wheel built from the sdist has the same files as the wheel built from the tree",
         names_tree == names_sdist,
         f"{len(names_tree)} files; only in tree build: {sorted(names_tree - names_sdist)[:5]}; "
         f"only in sdist build: {sorted(names_sdist - names_tree)[:5]}"),
        ("installed package is imported from the virtual environment, not the source tree",
         str(work / "venv") in installed["location"] and str(work / "source_pkg") in source["location"],
         "installed probe: " + installed["location"].replace(str(work), "<work>")
         + "; source probe: " + source["location"].replace(str(work), "<work>")),
        ("installed version matches pyproject.toml",
         installed["version"] == declared, f"installed {installed['version']}, declared {declared}"),
        ("every module in the wheel imports",
         not installed["modules_failed"],
         f"{installed['modules_imported']} imported; failed: {installed['modules_failed'][:5]}"),
        ("installed compiled corpus matches its manifest",
         bool(corpus.get("ok")) and corpus.get("expected") == expected_entries,
         f"expected {expected_entries}; installed report: "
         + json.dumps({k: corpus.get(k) for k in ("directory_present", "manifest_present", "expected",
                                                    "verified", "missing", "hash_mismatch", "unlisted")})),
        ("installed Domain Elevator has the same slots as the source tree",
         installed["slots"] == source["slots"], f"installed {installed['slots']}; source {source['slots']}"),
        ("installed package compiles the probe inputs to the same decisions as the source tree",
         not differing,
         "identical for all %d inputs" % len(source["decisions"]) if not differing else
         "; ".join(f"{t[:40]!r}: source {source['decisions'][t]} vs installed {installed['decisions'][t]}"
                   for t in differing)),
    ]
    ok = all(passed for _, passed, _ in checks)
    print(f"source files exported: {files}; python {installed['python']}; offline: {args.offline}")
    for name in (sdist, wheel):
        print(f"  {name.name}  sha256 {sha256(name)}  {name.stat().st_size} bytes")
    for title, passed, detail in checks:
        print(("PASS  " if passed else "FAIL  ") + title + "\n        " + detail)
    print("RESULT: " + ("all checks passed" if ok else "DISTRIBUTION CHECK FAILED"))
    if args.json_out:
        args.json_out.write_text(json.dumps({
            "ok": ok, "offline": args.offline, "declared_version": declared,
            "artifacts": {p.name: {"sha256": sha256(p), "bytes": p.stat().st_size} for p in (sdist, wheel)},
            "checks": [{"check": t, "passed": p, "detail": d} for t, p, d in checks],
            "installed": installed, "source": source,
        }, indent=2, sort_keys=True), encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
