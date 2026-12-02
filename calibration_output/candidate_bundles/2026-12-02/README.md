# Public pattern and coherence candidates — 0.2.2rc1

This source-minimized derivative contains **18 PROPOSED_UNGRADED entries**:
ten patterns and eight coherence candidates. Package release 5.1.0 and candidate
revision 0.2.2rc1 are separate version tracks. The canonical corpus is unchanged.

## What this bundle contains

Each module has explicit technical definitions, a deterministic builder, numerical
fixtures, individual JSONL entries, a complete aggregate, an index and validators.
The common validator compares complete payloads, recomputes stored evidence,
checks index counts and rejects ambiguous/nonfinite JSON and scalar substitutions.
Corruption tests exercise those boundaries. The domain map links structural
components to illustrative fixtures and marks components with no numerical fixture.

The source-minimized entries are newly generated from public definitions. Private
source inventories, activity records, correspondence, archived submissions and
original review-case payloads are excluded. Builders use the existing public
schema structure and canonical IDs without copying the exemplar's source prose.
The capture example, percentage categories and worked arithmetic date are declared
synthetic. Generic chart tables are declared inputs, not claims about people.

The ten pattern entries retain P01–P10 identifiers. The eight coherence entries
retain ICI-C01–ICI-C08 identifiers. Identifiers support design traceability; matching
an earlier private ID does not make the new record an unchanged private record.
P02 is a standalone procedure and is deliberately outside the symbolic domain.

## Reproduce

From the repository root, with test dependencies installed:

```bash
python calibration_output/candidate_bundles/2026-12-02/patterns/build/generate.py --repo .
python calibration_output/candidate_bundles/2026-12-02/coherence/build/generate.py --repo .
python scripts/verify_candidate_bundles.py
```

Both generators accept `--out` for disposable output directories. The repository
integration tests also rebuild into a temporary location and compare the checked-in
outputs. [SHA256SUMS.txt](SHA256SUMS.txt) covers the public bundle files except the
checksum manifest itself; it does not cover or incorporate a private archive.

## What passing means

Computed fixture fields and projected results reproduce under their declared
assumptions. This does not establish a semantic claim, independent empirical
observation, clinical conclusion, scientific theorem, training permission or an
operational grant. Natural-language semantic specifications marked `NOT_RUN`
remain unexecuted. No entry is graded, runtime loaded or admitted to training.
A linked fixture may illustrate only one part of a template component.

See the [release integration record](../../../docs/INTEGRATION_2026-12-02_V5_1_0.md)
for the router policy, independent-review findings, recall limits and fresh release
evidence.
