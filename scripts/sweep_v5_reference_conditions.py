"""Reference-only condition-neutralization sweep in an isolated scratch copy.

Comparable method to RC2 reviewer sweep: disable branch/OR terms, waive AND
terms. No production action, no source-tree mutation, no correctness claim.
Usage: python scripts/sweep_v5_reference_conditions.py [output.json]
Requires pytest and the compiler's normal test dependencies.
"""
import ast
from collections import Counter
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MODULES = ("moral_measurement.py", "purpose_preservation.py", "residual_equilibrium.py",
           "_reference_validation.py")
TESTS = ("tests/test_sc_mmp_001.py", "tests/test_sc_re_001.py")


def targets(raw):
    lines = raw.splitlines(keepends=True)
    def offset(line, col):
        return sum(map(len, lines[:line-1])) + col
    found = set()
    def add(node, replacement, kind):
        start = offset(node.lineno, node.col_offset)
        end = offset(node.end_lineno, node.end_col_offset)
        found.add((node.lineno, start, end, replacement, kind))
    for node in ast.walk(ast.parse(raw)):
        if isinstance(node, (ast.If, ast.IfExp)) and not isinstance(node.test, ast.Constant):
            add(node.test, b"False", "branch off")
        elif isinstance(node, ast.BoolOp):
            for term in node.values:
                if isinstance(node.op, ast.Or):
                    add(term, b"False", "or-term off")
                else:
                    add(term, b"True", "and-term waived")
    return sorted(found)


def run():
    output = Path(sys.argv[1] if len(sys.argv)>1 else "v5_condition_sweep.json").resolve()
    results = []
    with tempfile.TemporaryDirectory(prefix="sc-v5-review-") as directory:
        scratch = Path(directory)
        repo = scratch / "semantic_compiler"
        shutil.copytree(ROOT, repo, ignore=shutil.ignore_patterns(
            ".git", "__pycache__", ".pytest_cache", ".venv", "venv"))
        env = dict(os.environ, PYTHONPATH=str(scratch), PYTHONDONTWRITEBYTECODE="1")
        cmd = [sys.executable, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", *TESTS]
        baseline = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True, timeout=120)
        if baseline.returncode:
            raise RuntimeError("baseline tests failed: "+baseline.stdout[-1000:]+baseline.stderr[-1000:])
        for module in MODULES:
            path = repo / "expansion" / "consciousness" / module
            raw = path.read_bytes()
            for line,start,end,replacement,kind in targets(raw):
                path.write_bytes(raw[:start]+b"("+replacement+b")"+raw[end:])
                try:
                    proc = subprocess.run(cmd,cwd=repo,env=env,capture_output=True,text=True,timeout=120)
                    status = {0:"SURVIVED",1:"KILLED"}.get(proc.returncode,"BROKEN")
                    by = next((l for l in proc.stdout.splitlines() if l.startswith(("FAILED","ERROR"))),"")
                except subprocess.TimeoutExpired:
                    status,by="TIMEOUT",""
                finally:
                    path.write_bytes(raw)
                results.append(dict(module=module,line=line,kind=kind,
                    condition=raw[start:end].decode(),status=status,killed_by=by))
    counts = Counter(r["status"] for r in results)
    output.write_text(json.dumps(dict(method="condition-neutralization", counts=dict(counts),
                                    results=results),indent=2)+"\n",encoding="utf8")
    print(len(results),dict(counts),output)


if __name__ == "__main__":
    run()
