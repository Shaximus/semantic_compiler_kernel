# Founder Reference Gem — GMP / Speculative-Width Marginal-Yield Law

Status: PROPOSED FOUNDER-REFERENCE CANON — measured boundary cases on both sides, two scales
Compiler target: Semantic Compiler V3 / gem_decode (`throughput_law.py`, `checks.py`)
Source class: practice-derived (K-sweep, 2026-08-02); REFUTES and replaces the
omni-trigger playbook's flat "acceptance collapse below ~80%" condition (§2, 2026-07-25).

## Canonical identity

**PoE-side mechanic:** Greater Multiple Projectiles — more projectiles per attack at
reduced per-projectile effectiveness. More projectiles is NOT more DPS; past a
breakpoint each extra projectile costs more than it lands.

**Compute-side mechanic:** speculative width K — more drafted tokens per verifier
round at decaying per-position acceptance. More width is NOT more throughput; past
the marginal-yield boundary each extra draft position costs more round time than
its expected accepted yield.

## The law (executable)

```
T_round(K) = t_fixed + t_step * K          [ms]   (linear, measured r^2 0.996)
lambda(K)  = 1 + K * a(K)                  [emitted tokens/round]
tok/s(K)   = 1000 * lambda(K) / T_round(K)

Fire the (K+1)-th projectile only while:
    d(lambda)/dK * T_round(K)  >  lambda(K) * t_step        (marginal yield > marginal cost)

Optimum K* = argmax tok/s(K)   —  computable: throughput_law.marginal_yield_boundary
```

## Measured boundary cases (receipts)

| Case | Scale | K | tok/s | acceptance | Side | Receipt |
|---|---|---|---|---|---|---|
| optimum | 4B-INT8, 3080 Ti | 4 | 207.13 | 0.639 | inside | `experiments/li02_probe/k_sweep_results/qwen4b_int8_k4_3080ti.json` |
| over-inverted | 4B-INT8, 3080 Ti | 5 | 196.71 | 0.549 | past | `.../qwen4b_int8_k5_3080ti.json` |
| over-inverted | 4B-INT8, 3080 Ti | 7 | 173.67 | 0.438 | far past | `.../qwen4b_int8_k7_3080ti.json` |
| optimum | 27B fp8, PRO 6000 | 6 | 131.14 | 0.561 | inside | `benchmarks/qwen27_mtp_production_k6_triton_fp8_per_channel_single_final_20260731.json` |
| over-inverted | 27B fp8, PRO 6000 | 7 | 123.72 | 0.510 | past | `benchmarks/qwen27_mtp_fp8_per_channel_k7_single_20260730.json` |

Model fit: 4B OLS over K=1..7 (5 repeats/point): `T_round = 9.66 + 1.92K ms`.
27B: `20.44 + 2.14K ms` MEASURED within-config (plain-config K5/6/7 OLS slope
2.15, r^2 0.99999; dual-config K4→K6 slope 2.12 — independent agreement;
t_fixed anchored on the production K6 receipt). CORRECTION NOTE (2026-08-03):
an earlier derivation on this branch used the 3.67 ms "two-point slope"
corrected by an acceptance-contamination ratio; the 3.67 was actually CONFIG
MIXING (a 07-31 K6 receipt against a 07-30 K7 receipt from a config measuring
7% slower at equal K). Within-config receipts refuted it; two additional K
points (K4 dual: 127.13 tok/s, K5 plain: 122.51) entered the boundary table
above by implication — K6 remains the measured 27B optimum in both configs.

## The refutation this law carries

The playbook asserted collapse "below ~80% acceptance." **Production runs AT ITS
MEASURED OPTIMUM with 51-56% acceptance** (per-position tail 0.32-0.39). A flat
acceptance threshold misreads the mechanism: acceptance decay is the *input* to
the yield calculation, not the failure condition. The failure condition is the
marginal-yield crossing. Under the flat rule, the production optimum is "collapsed"
and K=1 (86% acceptance, 161.6 tok/s on the 4B) is "healthy" — while measuring
22% slower than the true optimum. The rule would have tuned the rig backwards.

## Consequences already banked

- Optimum K tracks the acceptance curve and MUST be re-swept per drafter/model:
  4B optimum K=4, NOT the inherited K=6 (207.13 vs 194.40 — 6.5% left on the table).
- Two-point K-slopes overestimate the true step cost by ~24% (measured) — never
  present a two-point marginal cost without the contamination correction.
- The serial-MTP perfect-acceptance ceiling at the 27B optimum is 210.4 tok/s
  (7 emitted / 33.27 ms) — no acceptance improvement can pass it; only a parallel
  drafter or wider verified emission can.

## Falsification

- If a rig's measured argmax K disagrees with `marginal_yield_boundary` computed
  from its fitted round model and measured acceptance curve, the law (or the fit)
  is wrong — re-fit, and if disagreement persists, this canon is refuted.
- Negative control in the suite: a fabricated FLAT acceptance curve must push the
  boundary to max K (`test_negative_control_flat_acceptance_moves_the_boundary`).
  If it does not, the boundary function is insensitive to its input and proves nothing.

## Executable schema

```yaml
founder_reference_id: FRG_GMP_WIDTH_MARGINAL_YIELD_001
source_gem: Greater Multiple Projectiles
layer: Support gem
compute_component: speculative width controller
mechanic_family: fanout_breakpoint_law
invariant: fire the next projectile only while marginal accepted yield exceeds marginal round cost
refutes: omni-trigger-aurabot.md §2 acceptance-collapse-at-80pct
measured_boundary_cases: 5   # two scales, both sides of the boundary
model_4b: {t_fixed_ms: 9.66, t_step_ms: 1.92, evidence: MEASURED, r2: 0.996}
model_27b: {t_fixed_ms: 20.44, t_step_ms: 2.14, evidence: MEASURED, method: within_config_slopes_prod_anchor}
enforcement_point: gem_decode.checks.speculative_width_vs_marginal_yield
status_of_claims: measured_with_receipts
```
