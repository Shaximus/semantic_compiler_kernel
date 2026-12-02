# V5.1.0 — source-minimized pattern, coherence and domain integration

**Date:** 2026-12-02. **Base:**
[`750a6aafa6ad464641d6c534d606032f735acd8e`](https://github.com/Shaximus/semantic_compiler_kernel/commit/750a6aafa6ad464641d6c534d606032f735acd8e).
This release integrates the implementation and the independent review findings,
with a public derivative of the candidate material. The public branch starts
from this public base; the private review bundle is not part of its ancestry.

## Release contents and boundaries

The source, package, kernel and current compiled-manifest version are **5.1.0**.
The training-sample schema remains **3.5.0**. All **69 canonical entry payloads
and manifest entry records** retain their base contents and classifications:
**12 GOLD, 57 SILVER**. Only the manifest's compiler version and update date change.
The **18 new candidates remain PROPOSED_UNGRADED**, with no canonical admission,
runtime entry loading, training readiness or automatic authorization.

The expansion inventory is **48 templates**: 47 concrete domains plus the generic
fallback. `symbolic_correspondence` and `coordination_coherence` are active domain
templates. Their component descriptions are structural representations; they do
not implement every modeled operation or establish empirical validity.

The [public candidate bundle](../calibration_output/candidate_bundles/2026-12-02/README.md)
is revision **0.2.2rc1**, independently of package version 5.1.0. It contains ten
pattern candidates, eight coherence candidates, deterministic generators,
mathematical fixtures, strict validators, corruption probes and a component map.
It is a newly generated public derivative, not an unchanged archive of the
private submission or its review cases.

## Source minimization

The release follows the repository's existing personal-content exclusion rule.
The private submission, private review correspondence, source screenshot/PDF
inventories, personal feed/activity records, original source-case payloads and
private reference copies are excluded. Existing public repository history is not
rewritten by this integration.

Public generators start from explicit technical definitions and the repository's
already-public schema shape and manifest IDs. They do not read a private seed or
recover the omitted source records. Generic chart tables are retained as declared
mathematical inputs, with their inferential limits. The capture-deduplication
example uses a new, small synthetic dataset. Percentage categories and the worked
arithmetic date are explicitly synthetic. No synthetic example is presented as an
observation of a person, an ad, an account or a historical capture.

The public technical decisions are recorded here instead of publishing the full
independent-review document. Release checks include a disposable regeneration
using only public inputs, full payload comparison and inspection of parsed nested
records as well as source text. A pattern scan is supporting evidence, not proof
that arbitrary future data is safe to publish.

## Independent technical review and integration decisions

The independent review reproduced the prior implementation checkpoint at **1,547
pytest passes and six expected failures**, and agreed with the repaired router's
fixed maximum. The correct public base has **1,499 passes and six expected
failures**; the earlier 1,408-pass figure came from an older archive. These are
historical checkpoint counts. Fresh results for this public derivative appear in
[validation.json](evidence/release-5.1.0/validation.json).

Three review findings are handled explicitly:

| Finding | Integration decision |
|---|---|
| A fixed cutoff of 11 changes behavior in smaller custom inventories | Preserve the old quarter-share cutoff below the cap and add reduced-inventory regressions. |
| Subject anchors reduce recall on source-derived candidate wording | Retain the precision gate and record the measured tradeoff. Do not retune against the small source set. |
| A rejected physical claim obtains a positive utility label | Preserve semantic rejection and blocked training admission; add an admission-boundary regression. |

### Router cutoff

The old eligibility rule was `max(1, int(template_count * 0.25))`. At 46 templates
it admitted terms appearing in at most 11 domains; at 48 it admitted terms
appearing in 12. Adding two unrelated domains therefore re-enabled a background
term and changed three pinned tests. A `0.24` share only moved the discontinuity
to 50 templates.

The release rule is:

```python
min(MAX_DOMAIN_DOCUMENT_FREQUENCY, max(1, int(template_count * 0.25)))
# MAX_DOMAIN_DOCUMENT_FREQUENCY = 11
```

At small inventory sizes it matches the earlier policy. Once the cap is reached,
unrelated template additions cannot re-enable a previously excluded background
term. The constant is a versioned engineering choice, not a semantic law. A term
that spreads into more templates can still become ineligible. Below the cap,
the inherited quarter-share boundary can still change as the inventory grows.

The reduced-inventory probe reproduced **53, 37, 24 and 4** changed routes out of
477 maintained prompts at 12, 20, 30 and 40 templates under the uncapped-fixed-11
proposal. Of these, **40, 19, 14 and 2** were newly routed. The capped rule restores
legacy token eligibility for these reduced inventories. All 31 existing
out-of-domain prompts abstained in the independent probe. Regression tests cover
real indexes, not just a mocked integer formula.

The three original routing assertions are retained. Growth tests cover inventories
of 48, 50, 64, 96 and 148 templates. This repair constrains token eligibility; it
does not freeze document frequencies, IDF weights, margins or every ranking.
Smooth IDF changes can still make an input ambiguous at larger inventories.

### Precision and recall

A shared subject-anchor policy requires a curated topic phrase or explicit domain
name before either new domain can compete in statistical routing or Elevator
delivery. Generic phrases such as `derived quantity`, `claimed optimum`,
`interface binding` and `restored access` are insufficient by themselves.
The policy also applies after compiled-entry lifts so they cannot bypass it.
Existing domains retain their selection policy.

The independent review of the preceding private candidate checkpoint found that
the new domains reached **2 of 8 coherence entry texts** and **4 of 9 pattern
entry texts** intended for these domains. The procedural pattern candidate was
outside that nine-entry denominator. These figures describe that earlier input
set, not an accuracy score for the public rewrites or for user traffic. The gate
reduces accidental routing of generic prose and also misses some relevant
unanchored wording. Broader labeled evaluation is still needed. Explicit domain
names and all ten new calibration examples remain reachable.

### Rejection and dataset utility

The maintained Moon-orbit/magnetism example remains `REJECT` with
`PHYSICAL_CATEGORY_ERROR`. Its positive dataset tier follows the existing
repair-example utility rule. It does not mean the claim was accepted: semantic
quality is `REJECTED`, training admission and mapping readiness are false, and SFT
is a non-ready draft even with public export permission. The generated repair
wording is not validated by its utility label. The regression checks this
boundary without pinning a general router threshold to one prompt.

## Candidate validation and mathematical limits

The validators recompute every stored fixture result and projection, compare
aggregate records against individual records in full, and recompute index counts.
JSON comparison preserves Boolean/integer/float distinctions and array order.
Strict parsing rejects duplicate keys, NaN, infinity, overflowing numeric syntax
and unsupported fixture objects. Deliberate corruptions exercise these boundaries.

The coherence definitions retain the corrected scope of the effective-count
formula: variance equivalence for an arithmetic mean under explicit equal-variance
and common-correlation assumptions. A finite count needs a positive denominator;
the admissible zero-variance boundary is separate. Error correlation requires
independently established reference outcomes rather than disagreement alone.
Delay, noise, scheduling, graph scaling and cost examples state their model and
units; no numerical fixture validates a universal coherence invariant.

A scalar delayed-feedback fixture does not execute a synchronized-oscillator or
real-agent experiment. Numerical fixture execution is separate from semantic
acceptance cases marked `NOT_RUN`. Component-to-fixture links identify an
illustrated aspect, not a complete implementation. The P02 procedure remains a
standalone candidate rather than a symbolic typing-rule component.

## Calibration and release verification

The decompression corpus contains **235 rows**, including five samples for each
new domain. Regeneration updates five stale existing `domain_expansion` system
models (rows 216–220), retaining their input texts and domains. Intended sample
labels do not establish detector accuracy.

The public evidence reports retain aggregate results and input identifiers rather
than republishing source paragraphs. The broad baseline probe covers **4,444
inputs deduplicated within each source group**. It compares ordered inference,
statistical routing and Elevator delivery separately. Documentation paragraphs are
a drift probe, not a labeled accuracy benchmark. Maintained-corpus comparisons
retain all 467 existing prompts and add ten. Differences and fresh run results
are recorded in [the evidence directory](evidence/release-5.1.0/).

Fresh local verification of the public derivative passed:

| Check | Result |
|---|---:|
| Pytest | 1,552 passed; six expected failures; 2,313 passing subtests |
| Unittest | 1,070 tests; OK with six expected failures |
| Pattern validator | 793 checks; 37/37 corruptions refused |
| Coherence validator | 784 checks; 25/25 corruptions refused |
| Candidate numerical fixture methods | 24 passed |
| Candidate-to-template consistency | 117 checks |
| Isolated public rebuild | All 22 generated files byte-identical |
| Installed distribution | 7/7 checks; version 5.1.0; 132 modules imported |

The local pytest environment emitted one third-party AnyIO plugin deprecation
warning. Exact durations, scope and counts are in the validation receipt.

Reproduce from a checkout:

```bash
python -m pip install -e '.[test]'
python scripts/verify_candidate_bundles.py
python -m pytest tests -q
python -m unittest discover
python scripts/verify_distribution.py
```

NumPy is a test dependency for mathematical illustrations, not a runtime
dependency. The installed-distribution check builds both wheel paths, verifies the
corpus and compares installed/source decisions. GitHub checks must be inspected
at the actual pull-request head before merge. This source-version integration
does not create a GitHub Release or publish a registry package.
