# Founder Reference Gem — Spell Echo × GMP / Stale CUDA-Graph Width

Status: PROPOSED FOUNDER-REFERENCE CANON — executable check landed 2026-08-19
Compiler target: `gem_decode.checks._spell_echo_stale_graph_check`
Sources: omni-trigger-aurabot.md §3 (Spell Echo → CUDA-graph replay),
`hannah/cuda_graphs/test_graphs.py` (replay MUST be bit-identical to eager),
FRG_GMP_WIDTH_MARGINAL_YIELD (K is a shape).

## Spec card

| Field | Value |
|---|---|
| mechanic | Spell Echo = capture/replay of the decode microstep |
| invariant | captured speculative width equals executed width |
| systems-target | vLLM cudagraph capture keyed on (batch, K, shape) |
| multiplier class | launch-overhead elimination (not a damage multiplier) |
| breakpoint | `graph_captured_k != graph_executed_k` (or `speculative_k`) |
| falsifier | captured K=6, executed K=10 → `spell_echo_stale_graph_k` FAIL |

## Pair with GMP / MTP

Changing speculative width changes execution tensor shape (`K=6` `[measured]` 27B production width vs `K=10` `[synthetic-falsifier]` — hardware speculative widths, NOT PoE GMP projectile counts). CUDA graphs do not resize. Replaying a K=6
graph at K=10 is Spell Echo of the wrong skill — the extra candidate slots never
entered the capture. Recapture is the legal compose.

## Residual

Production is already `FULL_AND_PIECEWISE` (triage row 8 ACTIVE). This card
does **not** justify a house-instrument graph-mode sweep; it forbids claiming
a K change on a graph captured at a different K. tok/s: NOT TESTED.
