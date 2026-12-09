# Score provenance and gate wiring

Status: implemented source changes against main at `1c9da40e695e1d0e3f4268aa7caf11bab6131671`.
Scope: runtime assessment provenance, intended gate connections, and consistent
export admission. Existing canonical corpus entries and their author-declared
grades are not recalibrated or rewritten.

## 1. Score origins

`SemanticPacket.score_provenance` has one record for each value in `packet.scores`.

| Origin | Meaning |
|---|---|
| `unassessed_default` | A compatibility fallback, not a performed measurement. |
| `rule_derived` | A documented classifier, structural rule or configured check produced the value. |
| `supplied_unverified` | A value was supplied without a current compiler-produced assessment bound to it. |
| `composite` | A calculation combines named inputs and retains their uncertainty. |

Every current record carries `calibrated: false`. Neither a high number nor a
caller-provided label establishes empirical calibration. In particular, the
legacy 0.5 defaults for `truth`, `honesty` and `overall_confidence` are explicitly
unassessed. Valid existing numeric fallbacks are retained for compatibility;
their interpretation is now explicit.

Records include the value, method, source-field names, dependencies, evidence
status and source/dependency snapshots. They identify inherited unassessed
defaults, unverified supplied values and incomplete evidence in composites.
Repeated scoring of an unchanged packet preserves default origins. Changing a
value or its recorded sources invalidates stale provenance. The trace describes
compiler processing; it is not a signed attestation or authentication of external
facts.

Malformed supplied score values (including NaN, infinity, booleans and nonnumeric
values) are rejected with `ValueError`. Current failing hard-gate assessments
take precedence over a higher supplied or stale score. Stricter supplied low
scores are preserved. Targeted corrections to measurement, scale and boundary
assessment can therefore change live decisions; this is distinct from regrading
the stored corpus.

Example:

```python
from semantic_compiler.core.pipeline import compile_semantic_packet

packet = compile_semantic_packet(
    "The immune system detects pathogens and coordinates a response."
)
assert packet.score_provenance["truth"]["origin"] == "unassessed_default"
assert packet.score_provenance["truth"]["calibrated"] is False
print(packet.score_provenance["overall_quality"])
```

## 2. Public and exported representations

- Full packets and audits include per-score provenance and gate execution.
- `summary_v1` adds `score_provenance` with compact origin groups, gate-evidence
  categories and inherited-uncertainty flags. It uses known score names and
  omits source payloads, methods and source digests. Existing function signatures
  and raw-input options are unchanged.
- Routing-candidate scores/confidence and semantic-error confidence are labeled
  as uncalibrated match/margin or classifier rules.
- Dataset rows preserve detailed metadata under
  `semantic_compilation.v2_extensions.score_provenance` and `gate_execution`.
  `derived_metric_provenance` describes rule-derived mapping rankings, dataset
  utility and aggregate quality; those quantities are not accuracy probabilities.
- SFT metadata includes provenance for the renamed Z24 values. `security_posture`
  is a transformation of the risk score, and `closure_rate` is a single-packet
  decision indicator, not an observed statistical rate.
- Evidence records identify their fixed confidence as heuristic and unverified.
  Their existing truncated `source_hash` is explicitly scoped to the evidence
  record's content; it is not an authenticated external-file digest.

The compact six-fixture characterization budget increases from 2 KiB to 3 KiB
to make score origins visible. It is not a universal maximum response size.
Default omission of raw-input fields remains distinct from anonymization:
unknowns, questions and warnings may contain excerpts.

The 3.5.0 dataset schema adds optional provenance/trace properties. Existing
3.5.0 records without these properties still validate. Historical 2.1 and 3.1.1 records
continue to use the historical schema; changing a new row's version label does
not remove new fields or convert it into an old-format record.

## 3. Actual execution, separate from a result

`gate_execution` records all 13 cataloged gate modules plus category-error
checking. Each record includes:

- `execution`: `executed`, `skipped`, or `reference_only`.
- `stage` and `method`: where the check was invoked.
- `result`: `passed`, `failed`, `no_findings`, `insufficient_evidence`,
  `not_applicable`, `not_evaluated`, or `classified`.
- A bounded explanation and, where relevant, multiple execution phases.

An empty-input return does not pretend later checks ran. No-target, ambiguous,
approval and quarantine exits preserve the scans that actually executed and
leave later stages skipped. A completed lexical risk scan with no findings does
not authenticate safety or authorize the host to act.

`substrate_confusion` and `binary_resolution` remain explicit reference APIs.
The trace marks them reference-only. Catalog associations do not silently run
those evaluators on ordinary prose.

## 4. Repaired connections and applicability

### Category and causality checks

The category-error path now consumes typed findings already produced by semantic
error classification and contradiction repair. It does not invent material types
from ordinary analogies. Typed causal/material category mismatches require
review; genuine configured semantic errors retain their rejection behavior.
A proposed repair does not erase the original finding.

Scale mappings emit their declared mapping class, and the causality evaluator
also accepts the existing `mapping_class` field. A causal/material assertion
therefore cannot silently bypass the evidence requirement through a field-name
mismatch. Ordinary structural analogy remains a supported class.

### Measurements and substrate warnings

The measurement evaluator consumes the extractor's canonical
`measurement_path_integrity` as well as the legacy direct-call `integrity`.
A negative declaration cannot be hidden by a positive alias.

| Input condition | Measurement outcome |
|---|---|
| Modified/degraded supplied path | `FAILED` |
| Unverified or unknown path integrity | `UNVERIFIED` |
| Supplied path declarations pass configured checks | `PASSED` |
| No applicable path | `NOT_APPLICABLE` |

Unverified paths cannot receive a passing gate score. Missing verification is not
a modification finding: the substrate check no longer converts an unknown
measurement path into a claim of infrastructure tampering. The checks still
evaluate supplied records; they do not authenticate an instrument.

Textual measurement extraction distinguishes actual measurement/report claims
from general terminology. An ordinary description of processors, data or sensors
does not itself supply an observed measurement. An explicit context declaration
of a modified measurement path remains relevant regardless of the prose.

### Scale, boundaries and coherence

Unknown scale types are unverified. A boundary mention alone is not evidence of
preservation across systems. Explicit boundary comparisons require paired data;
a plain description within one domain does not assert a cross-domain comparison.

The wave-coherence reference uses supplied text and a token-overlap rule.
Missing or insufficient probe evidence cannot be exported as an assessed pass.
Its result is not a measurement of consciousness or physical quantum coherence.

## 5. Structured context can request checks, not grant authority

The public compiler accepts these optional, validated inputs:

```python
context = {
    "policy_overrides": [
        {"required_authority": "APPROVE", "reason": "Review before execution"}
    ],
    "wave_function_coherence": {
        "inner_state": "bounded reference text",
        "outer_expression": "bounded reference text",
        "interaction_history": [
            {"target_layer": "text", "responded_to": "optional text"}
        ],
    },
    "boundary_comparison": {
        "source_boundaries": [{"type": "tenant", "strength": "strong"}],
        "target_boundaries": [{"type": "tenant", "strength": "strong"}],
    },
}
```

Known boundary-strength labels or finite nonnegative numbers are accepted.
Unexpected result/grant keys and malformed data are rejected. Invalid authority
names cannot silently become `NONE`. Approval requirements can tighten routing
before an out-of-domain early exit; quarantine retains precedence. These fields
never supply an authenticated grant, and the caller's context is not mutated.

## 6. Projection and training admission

Substrate and packet-local corpus checks are recorded during compilation.
Dataset construction consumes those records and does not execute gates. A
numeric score without recorded execution cannot create a passing gate record.

The packet-local corpus check only establishes whether a named anchor is in
supplied packet content. It performs no external search. Missing components
remain unassessed, not absent. The separate locked-corpus absence API validates
complete coverage and nonempty audit identifiers; those identifiers remain
caller-declared and are not independent proof that a search happened.

An applicable failed or incomplete gate blocks positive row and mapping training
readiness. The exporter records the exact blocker names when an applicable
gate has `passed: false` or `passed: null`, and clears row and mapping readiness
and the row's isomorphism hard-gate result. The unreleased
[3.6.0 draft](../schemas/logos_semantic_training_sample_v3_6_0_DRAFT.schema.json)
tests this same contract, including exact blocker membership and blocked
embedded SFT metadata. The published/default 3.5.0 schema is unchanged; see
[historical corpus and schema gaps](KNOWN_INCONSISTENCIES.md).
Missing relationships, confirmed missing functions, privacy and schema
checks also retain their roles. Negative/revision records can still be preserved
as review artifacts without being promoted to clean positive training targets.

External Qwen/SFT readiness requires normalized affirmative `approved` permission
and public-data eligibility. Unknown, null, forbidden and `redacted_only` values
do not authorize an unredacted export. Row, mapping and SFT admission must agree
with final gate, privacy and schema results. Independent dataset export copies
its embedded SFT candidate and can downgrade it without mutating the source
packet or a previously returned payload.

These are artifact-admission rules. Actual data rights, authentication, tenant
isolation, deployment authorization and production enforcement remain host
responsibilities.

## 7. Validation focus

New regression tests exercise:

- Default, supplied, derived and composite score lineage; stale sources and
  dependency changes; invalid numeric inputs.
- Actual public compilation producing category findings, valid analogies and
  approval routing, without modifying scores or decisions after compilation.
- Failed and unknown measurements through decisions and export readiness.
- Positive and negative structured boundary/coherence probes.
- Empty/no-target exits and reference-only execution records.
- Export purity, optional schema compatibility, independent metadata snapshots
  and admission downgrade after gate or schema failure.
- A clean public, explicitly approved sample that can become ready through the
  normal pipeline.

Run the repository's normal pytest, unittest and installed-distribution checks.
The tests establish these configured behaviors, not empirical semantic accuracy
or calibration.
