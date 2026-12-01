# Production pass integration — 2026-12-01

This record identifies the externally supplied Fable production-pass review and the exact patches integrated into the repository. It is not a deployment or security certification.

## Source checkpoints and patch provenance

- Main review base: `7390e72cb18b25243bf9f2200fddc7856d01e6c8`; merged into main by `a5587e035c6af90bef2219a0990202af6c9b9d53`. The merge tree matches the reviewed documentation tree.
- Main patch-only integration: [a2cb7f5](https://github.com/Shaximus/semantic_compiler_kernel/commit/a2cb7f5c891badd9f799a140a801578498600643). All eleven patched file Git blob hashes match the provided unified diff.
- V5 review base: `4d9c2ea10ba164fdcfa5bf4509a14caee0bec671`. V5 combined patch-only integration: [cbf8fb4](https://github.com/Shaximus/semantic_compiler_kernel/commit/cbf8fb44457ce46b00ed980a8d284837fe41c7f6). The sixteen patched paths match the supplied diffs, with the V5 package version preserved in pyproject.toml.
- Source bundle: `production-pass-fable.zip`, accompanying `REPORT-PRODUCTION-PASS-fable.md`, dated 2026-12-01. Every listed SHA-256 checksum matched when unpacked; the two report copies matched exactly. No raw review transcripts or local security proof-of-concept scripts are published here.
- Main all-in-one patch SHA-256: `728ca1dce88323fb16156b32f63f25b4d7712bba2e6ae46f2a2c8ccd30f1bffe`.
- V5 all-in-one patch SHA-256: `7b22c9ec33ee6cfa696155abcf0a4d590f13a4845973ae408ed95fb7b0f29796`.

## Changes and compatibility

1. Package the 66 manifest-listed compiled entries, including the manifest, in both wheel and sdist. This restores the source/distribution decision parity that was missing.
2. Trust the persistent template sidecar only within the stated owner/permission boundary; default POSIX cache directory is per-user and private. An override must be managed as a trusted path. Cache data is not independently schema-validated; this is not a guarantee against same-principal/root compromise or all platform-specific filesystem attacks.
3. Add `verify_compiled_corpus` and opt-in strict mode. The default remains permissive for backward compatibility. A missing default corpus emits a warning. Strict mode checks listed files, sizes where recorded, digests, names, missing and unlisted entries. Pin the manifest digest and protect directory writes; the manifest is unsigned and validation/loading are separate reads.
4. Add build/install/compare verification and compatibility CI for Python 3.10, 3.11 and 3.13 alongside the original Python 3.12 required test job. All jobs must be reviewed before release, even if branch protection only requires the original job.
5. V5: accept both review patches. Accountability is optional and a misbound record is reported separately; before/after are keyword-only and optional comparable observation times establish the order basis. Established negative mechanism review returns `CORRECTION_NOT_SUPPORTED_BY_MECHANISM_REVIEW` instead of conflating it with review pending. Consumers must migrate the changed candidate interface/label.

## Measured by the external reviewer, not rerun by this integration

| Reviewed tree with patches | pytest | unittest | Distribution |
|---|---|---|---|
| Main review base + P1–P4 | 1245 passed, 6 xfailed | 854 OK | 7/7 |
| V5 review base + both series | 1344 passed, 6 xfailed | 953 OK | 7/7 |

The review used Python 3.13.18, offline dependency access. Installed corpus: 66/66 hashes and identical Elevator slot counts; five probe decisions matched. Wheel from tree and wheel from sdist had matching file lists. The reviewer measured the wheel increase from approximately 0.75 MB to 1.67 MB and the cycle-interruption condition sweep from 41/75 detected (54.7%) to 64/83 (77.1%). Different denominators matter; this is a scoped mutation measurement, not full V5 or production validation. A subsequent external follow-up measured RC7 itself; see the checkpoint below.

## Remaining release boundaries

Fresh GitHub CI on the integrated commits, actual target-environment staging and independent security/privacy assurance remain required. The integration retained the 4.1.0 source version, canonical corpus/schema and previous release manifests. No v4.1.0 stable tag or release is created by this patch. V5 remains a review candidate. License metadata deprecation, reproducible-release policy, broader adversarial review (including RC4/RC5), performance tuning, and service deployment remain outside this patch series.

Use `python scripts/verify_distribution.py` for a fresh clean distribution check. `--offline` reuses system dependencies and is not a fully isolated dependency-resolution test. See [production integration and readiness](PRODUCTION_READINESS.md).

## Follow-up on the pushed heads (2026-12-01)

The supplied `rc7-followup-fable.zip` contained 27 checksum-listed files; all SHA-256 checksums matched. The review independently confirmed exact patch-only trees at a2cb7f5 and cbf8fb4. It reran both pushed heads on Python 3.13.18:

| Exact tested commit | pytest | unittest | Distribution | Corpus |
|---|---|---|---|---|
| [af7ed42](https://github.com/Shaximus/semantic_compiler_kernel/commit/af7ed426a0b0c19320d4a5e186a61a2ef61804ba) | 1245 passed, 6 xfailed, 1499 subtests passed | 854 tests, 6 expected failures | 7/7 | 66/66 |
| [a871b7e](https://github.com/Shaximus/semantic_compiler_kernel/commit/a871b7eee29878b0cb48482b4c143c09b4720f82) | 1344 passed, 6 xfailed, 1827 subtests passed | 953 tests, 6 expected failures | 7/7 | 66/66 |

The RC7 condition sweep covered only `cycle_interruption.py`: 64 killed, 19 survived, 83 total (77.1%). This is reviewer-measured on a871b7e, not a full-repository mutation score.

The follow-up reproduced a missing-PyYAML error when the distribution harness's launching interpreter lacked runtime dependencies. Patch `05-distribution-check-source-probe-in-venv.patch` (SHA-256 `6006a676805222ec1661db502f0529358d886705bc8fe59ebe46339bb7341493`) runs both probes using the installed virtual environment's interpreter and independently verifies the import locations. The reviewer reported 7/7 checks with the corrected harness from a dependency-less launcher and in the normal offline run. The old corpus-less tree still failed three checks, preserving the negative control.

Live GitHub Actions [run 46645283729](https://github.com/Shaximus/semantic_compiler_kernel/actions/runs/46645283729) on af7ed42 independently reported success for the required test job (3.12) and compatibility jobs (3.10, 3.11, 3.13), with failure in the distribution job. Fresh checks on the corrected heads remain separate. No new artifact was published, and a future main release must receive a distinct version (main has changed since the historical 4.1.0 release tree).

## Corrected-head review and V5 source integration

The external reviewer subsequently reported exact script blob `289ff76030c3f2e34b2762505550620af79b917a` on both corrected heads, and fresh results:

| Reviewed commit | pytest | unittest | Distribution normal / dependency-less launcher |
|---|---|---|---|
| bf75ed8 (PR #110) | 1245 passed, 6 xfailed | 854 tests | 7/7 / 7/7 |
| d9bdf46 (RC7) | 1344 passed, 6 xfailed | 953 tests | 7/7 / 7/7 |

GitHub reported [run 46669735871](https://github.com/Shaximus/semantic_compiler_kernel/actions/runs/46669735871) completed successfully for bf75ed8; [PR #110](https://github.com/Shaximus/semantic_compiler_kernel/pull/110) merged into main at [d9bac31](https://github.com/Shaximus/semantic_compiler_kernel/commit/d9bac3154364f45a72964ee4f102176c0664c08b). The maintainer directed the next source version to be 5.0.0, rather than an intermediate 4.2.0. The V5 integration reconciles main and RC7 through [PR #108](https://github.com/Shaximus/semantic_compiler_kernel/pull/108). The corrected implementation and corpus payloads are preserved; version metadata, documentation and the new manifest are reconciled. Earlier candidate statements above describe their historical checkpoints. Fresh CI on the integrated version, independent security assurance and any publication are separate.
