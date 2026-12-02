# Public coherence candidates

Revision **0.2.2rc1** contains eight independently specified public candidates, `PC-20261202-ICI-C01` through `PC-20261202-ICI-C08`. Every entry remains **PROPOSED_UNGRADED**, with no canonical promotion, runtime loading, training readiness or compiler gate result. Entry schema version `3.5.0` is separate from the package and project versions.

The generator uses the concise technical definitions in `build/definitions.py`, the declared numerical inputs in `build/fixtures.py`, and the existing public repository's schema key order, department/gate names and canonical reference IDs. It does not require an attachment or a historical review seed.

## Scope

| Candidate | Principle and numerical illustration |
|---|---|
| C01 | Keep agreement, dependence and task performance distinct; antiphase harmonics and an idealized covariance boundary. |
| C02 | An effective count is a variance equivalence under a specified estimator/covariance model. |
| C03 | Keep the Psi-defined and Delta-defined dependency directions separate; self-checks do not validate external predictions. |
| C04 | Delay stability depends on the declared dynamics; the fixture is a scalar fixed-point recurrence. |
| C05 | Costs retain physical types, units and assumptions; the Landauer example is arithmetic for a standard reset setting. |
| C06 | Noise and schedule comparisons retain the estimator, objective and alternatives. |
| C07 | An optimum follows from supplied dependencies and constraints; the interval arithmetic is illustrative. |
| C08 | Scalar summaries retain their components and scale; scores do not grant permission. |

There are **35 ungraded claims**, **24 DV records** and **23 review cases**. Fifteen records and fifteen case evidence projections are numerical illustrations; eight separately authored semantic case specifications remain `NOT_RUN`. One DV record reports a published simulation and is also `NOT_RUN`. **No full semantic/compiler case expectation or real-agent experiment has been executed.**

The numerical status `REPRODUCED_OUTSIDE_COMPILER` applies only to the explicitly stored fixture projection. Per-case scope flags keep semantic execution, empirical validation and external-artifact validation false. The validator recomputes the projection and compares the full generated entry with its public technical definition; it does not prove that every future interpretation of the numbers is justified.

## Mathematical boundaries

For equal finite nonzero error variances and common admissible correlation, `Var(mean)/sigma² = rho + (1-rho)/N`. The finite variance-equivalent count `N/[1+(N-1)rho]` requires positive mean variance. At `rho=-1/(N-1)` the mean variance is zero and no finite count exists. This is not a measurement of independent information, corroboration or accuracy; common bias can remain.

The delayed recurrence tests zero-equilibrium stability, not synchronized oscillators. The objective examples contain two interior grid maxima and one boundary maximum. The graph example covers uniform positive weight rescaling on one connected graph. The noise examples use different estimators and declared Gaussian/uniform distributions; they do not test pink noise. Schedule rankings cover only the three supplied constructions and finite metrics.

The physical scale uses the [BIPM Boltzmann constant](https://www.bipm.org/en/si-base-units/kelvin) and the conventional reset assumptions described in [Finite-time Landauer principle](https://arxiv.org/html/2006.03242v1). Public source reports on [tetrahedral packing](https://arxiv.org/abs/1012.5138) and [invariant-circle robustness](https://arxiv.org/abs/1304.7537) remain attributed reports; their simulations are not reproduced here.

## Rebuild and verify

From this directory, with NumPy installed:

```bash
python -B -I build/generate.py --repo /path/to/public/checkout --out proposed_entries
python -B -I build/validate.py proposed_entries --repo /path/to/public/checkout
SC_REPO=/path/to/public/checkout python -B -I -m unittest discover -s build -p 'test_*.py' -v
```

`--output` is an alias for `--out`. Repository discovery defaults to `SC_REPO` or a containing checkout. The deterministic builder writes eight entry JSONL files, `ALL_COHERENCE_CANDIDATES.jsonl` and `INDEX.json`. Its timestamp is the release date, not a measured execution time.

The ten fixture methods verify the finite examples. The two validator test methods check the baseline and **25 deliberate corruption probes**, including numeric/boolean confusion, invalid JSON, altered projections, scope promotion, source-report promotion and unexpected payloads.
