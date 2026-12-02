# Production integration and readiness

**Review date: 2026-12-02.** This is deployment guidance, not production certification. Source version 5.1.0 and schema 3.5.0 are distinct from published GitHub Releases; see [release status](RELEASE_STATUS.md).

| Component | Verified implementation scope | Production boundary |
|---|---|---|
| Compiler | Python packet/IR, semantic decisions, audit and dataset row ([pipeline](../core/pipeline.py)) | Host authentication, authorization, execution and exception handling remain external. |
| Compact API | [api.py](../api.py): compile_json returns a summary_v1 dictionary | Raw-input fields omitted by default, but unknowns, questions and warnings can carry excerpts. Not anonymization. |
| Dataset | [dataset.py](../core/dataset.py): schema checks and training-readiness dispositions | Provenance, permission, privacy, review and task-specific quality are separate; no automatic training permission. |
| Domain expansion | 48 YAML templates, including two reviewed structural additions; 235 calibration rows and 26 catalog classes (14 seeds) | Structural representations, not implementations of every modeled protocol, medical diagnosis or empirical proof. The 18 new source entries remain proposed and ungraded. |
| Elevator | [elevator.py](../expansion/elevator.py): indexed lookup, matching, park/retrieve and rotation; 69 manifest-listed entries | Warm direct lookup is average-case O(1); tokenization, postings, scoring, refresh and I/O incur additional costs. Verify actual deployed inventory. |
| Bilateral authentication | [SC-SOV-TRADE-001](SC-SOV-TRADE-001_SOVEREIGN_BILATERAL_AUTH_EXCHANGE.md): reference package and tests | Production HSM custody, root ceremonies, RFC 3161 timestamps, mTLS, hybrid ML-DSA and independent assurance R-16 remain unmet by the reference. |
| Test-only references | [Harness inventory](../tests/reference/README.md) | No deployed containment, consent or authority service. Proposed GOLD is not awarded GOLD. |
| V5 | [PR #108](https://github.com/Shaximus/semantic_compiler_kernel/pull/108): explicit reference evaluators | Packaged explicit reference evaluators; proposed entry admission, broader independent review, mutation testing and actual enforcement remain separate. |

## Installation and artifact verification

Use a pinned, reviewed commit and audited dependencies in an isolated environment. Metadata declares Python >=3.10; CI covers Python 3.10–3.13 on Linux, with a separate distribution job. Other environments require compatibility testing.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python scripts/repository_status.py
python -m pytest tests -q
python -m unittest discover
```

[pyproject.toml](../pyproject.toml) and [MANIFEST.in](../MANIFEST.in) package the schemas, templates, Gem Forge data, selected license/provenance assets and the compiled-entry directory with its manifest. Before the corpus was packaged, a built wheel carried no compiled entries and compiled some inputs to different decisions than the source tree (an explicit `SC-HS-001` reference: `COMPILED` from the tree, `PASS_THROUGH` from the wheel). [verify_distribution.py](../scripts/verify_distribution.py) builds the sdist and wheel, installs the wheel in a clean environment and checks imports, corpus hashes and decision parity with the source tree. Run it against the exact artifact you deploy; a passing run is a packaging check, not a certification. When the default corpus directory is absent the Elevator emits a `RuntimeWarning` instead of silently building an empty corpus.

For separately provisioned artifacts, verify hashes against a trusted pinned manifest and reject unauthorized extra files before loading. By default the loader still loads additional JSONL files beyond those named in the manifest. `DomainElevator(strict_corpus=True)`, or `SEMANTIC_COMPILER_STRICT_CORPUS=1`, refuses to build unless every listed file is present with the recorded size and SHA-256 digest and no unlisted JSONL file is present ([corpus_integrity.py](../expansion/corpus_integrity.py)). The manifest is not signed, so pin its digest in the host; verification and loading are separate reads, so directory permissions still matter.

```python
from pathlib import Path
from semantic_compiler.expansion.elevator import DomainElevator

# From the full reviewed checkout:
directory = Path("calibration_output/compiled_entries").resolve()
elevator = DomainElevator(compiled_entries_dir=directory, auto_refresh=False, strict_corpus=True)
print(elevator.stats)
```

Check actual loaded entry IDs, expected slot counts and file integrity. Control corpus and cache paths and permissions; fail closed on unexpected changes. Exercise the exact distribution/container, not only an editable source installation.

The template cache is loaded without schema validation, so it is trusted like code. It lives in a per-user directory (mode 0700) under the system temp directory, or in `SEMANTIC_COMPILER_CACHE_DIR`. A cache file is accepted only if it is a regular file, owned by the current user or root, and not writable by group or others; anything else is ignored and the templates are parsed from YAML. A cache baked into an image must therefore be root-owned and not group- or world-writable.

## Host policy and data handling

The [score-provenance and gate-wiring contract](SCORE_PROVENANCE_AND_GATE_WIRING.md)
describes per-score origins, an additive compact API field and actual gate
execution records. Numeric fallbacks remain for compatibility but are explicitly
unassessed; no current numeric score is an empirically calibrated probability.
Gate results take precedence over supplied passing scores. Structured context
can request approval restrictions or reference probes; it cannot grant authority.
Dataset and SFT readiness must agree with applicable gate results, privacy and
schema checks. These changes do not authenticate externally supplied evidence.

```python
from semantic_compiler.api import compile_json

summary = compile_json("PagedAttention uses a block table.")
print(summary["decision"], summary["dataset_tier"])
```

Handle all [Decision](../core/types.py) values, including constrained compiled variants, PASS_THROUGH, AMBIGUOUS, revision, review, quarantine and rejection. PASS_THROUGH does not authorize forwarding private text or bypassing host policy. Exceptions, unknown decisions and missing evidence must not create permission. Enforce access control, tenant isolation, budgets, approvals and auditing separately. Restrict raw packets and compact summaries; review rights and data-subject obligations before training or disclosure. V5 memory references do not perform deletion or verify unlearning.

Research models, including cosmological, theological, consciousness, symbolic, medical and game analogies, remain scoped models or hypotheses. A structural match does not establish literal identity, consciousness, supernatural causation, clinical efficacy or real-world enforcement. Consult the source-specific residuals and evidence grades.

## Release acceptance checklist

- [ ] Pin reviewed source, dependencies, trusted artifact hashes and expected inventory.
- [ ] Build/install the actual distribution in a clean environment; check API and corpus loading.
- [ ] Run regression, adversarial, schema and privacy tests; explicitly review expected failures.
- [ ] Benchmark target workloads, latency, RSS and recovery; [bench_baseline.py](../scripts/bench_baseline.py) is a measurement utility, not an SLA.
- [ ] Complete independent security, privacy and domain-specific assurance appropriate to the deployment.
- [ ] Verify licensing, executed agreements, live service availability and support commitments separately.
- [ ] Assign monitoring, incident response, rollback and recovery ownership.
- [ ] Publish an immutable tag/release matching reviewed artifacts only after acceptance.

Unchecked items are not completed by documentation review or source-tree CI.

## Review coverage

Reviewed the public README sections against repository source, metadata, manifests, reference specifications and CI configuration: release/candidate distinctions, capability descriptions, architecture, domain coverage, research models, PoE representation, installation, host decisions, layout, artifacts, development, licensing and support. The earlier PR checkpoint matched 46 template names, 66 compiled entries (11 GOLD + 55 SILVER), 15 local Markdown links and 105 concrete backtick path references. New documentation smoke tests check inventory, local paths, core API calls, corpus and explicit Elevator loading. The required CI job runs Python 3.12 source-tree pytest/unittest; separate jobs build and verify the distribution and run the suite on Python 3.10, 3.11 and 3.13. The earlier documentation review could not clone (DNS failure). The external Fable review subsequently built and installed both patched trees and reported seven of seven distribution checks. See [production pass integration](PRODUCTION_PASS_2026-12-01.md) for the measured results, exact source checkpoints and limitations. Fresh CI on the integrated commits is separate. Historical traffic figures and commercial offers are maintainer-supplied, not verified customer attribution or live service commitments. The included LICENSE controls; its Section 13 summary was corrected without rewriting commercial agreements. Full scientific revalidation, independent implementation audit, production deployment, payment verification and commercial legal review are outside this documentation review.

## Consent/domain integration (2026-12-01)

The current corpus adds two author-graded entries and preserves the six affected entries' score fields. [Domain organization](DOMAIN_ORGANIZATION.md) distinguishes automatically executed pipeline gates, caller-supplied reference evidence, and non-scoring symbols. Consent/acquisition checks are non-authorizing reference evaluators; hosts still enforce actual permissions. The earlier checkpoint above remains historical. See [integration evidence and remaining source gap](INTEGRATION_2026-12-01_CONSENT_DOMAINS.md).

RADPATH is an explicit-ID-only prevention study. Its symbolic equations remain non-scoring and uncalibrated; no individual risk calculator is provided. See [the source and interpretation review](RADPATH_PREVENTION_REVIEW.md).
