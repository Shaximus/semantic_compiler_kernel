"""
Evaluate ontology slot-allocation trustworthiness against the hand-adjudicated
Omni-Trigger 50-component benchmark.

Ground truth: docs/BUILD_SHEET_OMNI_TRIGGER_AURABOT.md §1.2 (2026-08-02), in
which every raw ``lookup_component()`` result was manually adjudicated. Force-
fits (a wrong entry returned with confidence) were demoted to NOVEL by hand;
this benchmark measures whether the compiler can do that adjudication itself.

Metric definitions (a wrong slot is strictly worse than no slot):
    correct_slot  — predicted canonical == expected canonical (expected non-null)
    force_fit     — predicted non-null where expected is null or a different entry
    missed_slot   — predicted null where expected is non-null
    correct_novel — both null

Acceptance gates (DECLARED 2026-08-05, BEFORE the evidence-graded matcher was
implemented — do not move them):
    force_fits == 0
    correct_slots >= 12   (of 13 mechanically-reachable slots; sheet row 48
                           requires knowledge no token of the name carries)
    total_correct >= 49   (of 50)

Usage:
    PYTHONPATH=/home/shax/Apps python3 scripts/evaluate_slot_allocation.py
    PYTHONPATH=/home/shax/Apps python3 scripts/evaluate_slot_allocation.py --negative-control

The negative control patches the matcher to always return the first ontology
entry; the gates MUST fail under it (exit 0 iff they do). A benchmark that
cannot fail proves nothing.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Optional

from semantic_compiler.expansion.gem_decode import ontology

BENCHMARK_PATH = Path(__file__).parent.parent / "benchmarks" / "slot_allocation_labeled_benchmark.jsonl"
REPORT_PATH = Path(__file__).parent.parent / "benchmarks" / "slot_allocation_evaluation_report.json"

GATE_FORCE_FITS_MAX = 0
GATE_CORRECT_SLOTS_MIN = 12
GATE_TOTAL_CORRECT_MIN = 49


def load_benchmark(path: Path) -> list[dict[str, Any]]:
    examples: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                examples.append(json.loads(line))
    return examples


def evaluate(lookup) -> dict[str, Any]:
    examples = load_benchmark(BENCHMARK_PATH)
    rows: list[dict[str, Any]] = []
    correct_slot = force_fit = missed_slot = correct_novel = 0

    for ex in examples:
        entry = lookup(ex["component"])
        predicted: Optional[str] = entry.canonical if entry is not None else None
        expected: Optional[str] = ex["expected_canonical"]

        if expected is not None and predicted == expected:
            outcome = "correct_slot"
            correct_slot += 1
        elif predicted is not None:
            outcome = "force_fit"
            force_fit += 1
        elif expected is not None:
            outcome = "missed_slot"
            missed_slot += 1
        else:
            outcome = "correct_novel"
            correct_novel += 1

        rows.append({
            "sheet_row": ex["sheet_row"],
            "component": ex["component"],
            "expected": expected,
            "predicted": predicted,
            "outcome": outcome,
        })

    total_correct = correct_slot + correct_novel
    expected_slots = sum(1 for ex in examples if ex["expected_canonical"] is not None)
    gates = {
        f"force_fits_le_{GATE_FORCE_FITS_MAX}": force_fit <= GATE_FORCE_FITS_MAX,
        f"correct_slots_ge_{GATE_CORRECT_SLOTS_MIN}": correct_slot >= GATE_CORRECT_SLOTS_MIN,
        f"total_correct_ge_{GATE_TOTAL_CORRECT_MIN}": total_correct >= GATE_TOTAL_CORRECT_MIN,
    }
    return {
        "benchmark": str(BENCHMARK_PATH.name),
        "ground_truth_source": "moe-precognition/docs/BUILD_SHEET_OMNI_TRIGGER_AURABOT.md §1.2 (2026-08-02)",
        "examples": len(examples),
        "expected_slots": expected_slots,
        "correct_slots": correct_slot,
        "force_fits": force_fit,
        "missed_slots": missed_slot,
        "correct_novel": correct_novel,
        "total_correct": total_correct,
        "gates": gates,
        "rows": rows,
    }


def print_report(report: dict[str, Any]) -> None:
    print("=" * 60)
    print("Slot-Allocation Labeled Benchmark Report")
    print("=" * 60)
    print(f"Examples evaluated:            {report['examples']}")
    print(f"Adjudicated slots available:   {report['expected_slots']}")
    print(f"Correct slots:                 {report['correct_slots']}")
    print(f"Force-fits (wrong entry):      {report['force_fits']}")
    print(f"Missed slots:                  {report['missed_slots']}")
    print(f"Correct NOVEL (None):          {report['correct_novel']}")
    print(f"Total correct:                 {report['total_correct']} / {report['examples']}")
    print("=" * 60)
    print("Acceptance gates:")
    for name, passed in report["gates"].items():
        print(f"  {name}: {'PASS' if passed else 'FAIL'}")
    print("=" * 60)
    problems = [r for r in report["rows"] if r["outcome"] in ("force_fit", "missed_slot")]
    if problems:
        print("Force-fits and missed slots:")
        for r in problems:
            print(f"  row {r['sheet_row']:>2}  {r['component']}")
            print(f"          expected={r['expected']!r}  predicted={r['predicted']!r}  [{r['outcome']}]")


def main() -> int:
    negative_control = "--negative-control" in sys.argv

    if negative_control:
        broken_entry = ontology._ENTRIES[0]

        def lookup(name):  # a matcher that force-fits everything
            return broken_entry

        report = evaluate(lookup)
        print_report(report)
        gates_failed = not all(report["gates"].values())
        print(f"NEGATIVE CONTROL: gates failed as required -> {gates_failed}")
        return 0 if gates_failed else 1

    report = evaluate(ontology.lookup_component)
    print_report(report)
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Full report written to: {REPORT_PATH}")
    return 0 if all(report["gates"].values()) else 1


if __name__ == "__main__":
    sys.exit(main())
