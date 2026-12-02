#!/usr/bin/env python3
"""Compare deterministic routing decisions against another checkout's snapshot.

The corpus is the four maintained calibration datasets plus routing/mobile
fixtures. Duplicate text is evaluated once; source locations are retained.
This measures regression on these inputs, not general semantic correctness.
Run this script in a fresh interpreter for each checkout.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

DATASETS = (
    "calibration_corpus_v2_1_3.jsonl",
    "decompression_calibration_v2_2.jsonl",
    "numerology_astrology_corpus_v3_5_0.jsonl",
    "release_candidate_corpus_v2_1_3.jsonl",
)


def prompts(root: Path) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}

    def add(text: str, source: str) -> None:
        found.setdefault(text, []).append(source)

    for name in DATASETS:
        path = root / "calibration_output" / name
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            row = json.loads(line)
            text = row.get("input_text", row.get("input"))
            if isinstance(text, dict):
                text = text.get("raw_input")
            if not isinstance(text, str):
                raise ValueError(f"No input text in {path}:{number}")
            add(text, f"calibration_output/{name}:{number}")
    fixtures = root / "tests" / "fixtures"
    for path in sorted((fixtures / "kernel_mobile_prompts").glob("*.txt")):
        add(path.read_text(encoding="utf-8"), str(path.relative_to(root)))
    path = fixtures / "routing_eval" / "out_of_domain.txt"
    for number, text in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if text.strip() and not text.startswith("#"):
            add(text, f"{path.relative_to(root)}:{number}")
    path = fixtures / "routing_eval" / "acceptance.jsonl"
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            add(json.loads(line)["text"], f"{path.relative_to(root)}:{number}")
    return found


def snapshot(root: Path) -> dict:
    if "semantic_compiler" in sys.modules:
        raise RuntimeError("Use a fresh interpreter for each checkout")
    spec = importlib.util.spec_from_file_location(
        "semantic_compiler", root / "__init__.py", submodule_search_locations=[str(root)]
    )
    if spec is None or spec.loader is None:
        raise ValueError(f"Not a compiler checkout: {root}")
    compiler = importlib.util.module_from_spec(spec)
    sys.modules["semantic_compiler"] = compiler
    spec.loader.exec_module(compiler)
    results = {}
    for text, sources in prompts(root).items():
        packet = compiler.compile_semantic_packet(text)
        key = hashlib.sha256(text.encode("utf-8")).hexdigest()
        results[key] = {
            "sources": sources,
            "decision": packet.decision.name,
            "selected_target": packet.selected_target,
            "structural_fit": packet.scores.get("structural_fit"),
            "semantic_error_class": packet.semantic_error_class,
            "dataset_tier": getattr(packet.dataset_tier, "name", packet.dataset_tier),
            "route_to": packet.route_to,
            "needs_review": packet.needs_review,
            "needs_review_entries": packet.needs_review_entries,
        }
    canonical = json.dumps(results, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return {
        "version": compiler.__version__,
        "mode": "AUTO; source text only, no historical context injection",
        "unique_prompts": len(results),
        "source_rows": sum(len(value["sources"]) for value in results.values()),
        "fingerprint_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        "results": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--json", type=Path, required=True)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    result = snapshot(args.package_root.resolve())
    differences = []
    if args.compare:
        before = json.loads(args.compare.read_text(encoding="utf-8"))
        for key in sorted(set(before["results"]) | set(result["results"])):
            old, new = before["results"].get(key), result["results"].get(key)
            if old != new:
                differences.append({"prompt_sha256": key, "before": old, "after": new})
        result["comparison"] = {
            "baseline_fingerprint_sha256": before["fingerprint_sha256"],
            "differences": differences,
            "difference_count": len(differences),
        }
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "results"}, indent=2))
    return int(bool(differences))


if __name__ == "__main__":
    raise SystemExit(main())
