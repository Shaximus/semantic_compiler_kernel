#!/usr/bin/env python3
"""Verify the public December 2 candidate derivatives against this checkout.

Runs stored-result recomputation, numerical fixture tests and corruption probes.
This verifies public artifacts; it does not admit candidates to the canonical
corpus or execute the semantic scenarios explicitly marked NOT_RUN.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
BUNDLE_RELATIVE = Path("calibration_output/candidate_bundles/2026-12-02")


def verify(repo: Path) -> None:
    repo = repo.resolve()
    bundle = repo / BUNDLE_RELATIVE
    env = dict(os.environ, SC_REPO=str(repo), PYTHONDONTWRITEBYTECODE="1")
    for name in ("patterns", "coherence"):
        build = bundle / name / "build"
        for script in ("validate.py", "test_fixtures.py", "test_validator.py"):
            command = [sys.executable, "-B", str(build / script)]
            if script == "validate.py":
                command += ["--repo", str(repo)]
            print(f"Checking {name}/{script}", flush=True)
            subprocess.run(command, cwd=repo, env=env, check=True)
    print("Checking candidate-to-template traceability", flush=True)
    subprocess.run(
        [sys.executable, "-B", str(bundle / "domains/check_coverage.py"), str(repo)],
        cwd=repo, env=env, check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    args = parser.parse_args()
    verify(args.repo)


if __name__ == "__main__":
    main()
