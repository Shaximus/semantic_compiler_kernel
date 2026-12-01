# Release status and documentation maintenance

**Verified snapshot:** 2026-12-01. This file records source and publication state, not a release or deployment.

| Surface | State at checkpoint | Authority |
|---|---|---|
| GitHub Release | v3.8.0, published 2026-11-25 | [Releases](https://github.com/Shaximus/semantic_compiler_kernel/releases) |
| Main package/kernel | 4.1.0 | [pyproject.toml](https://github.com/Shaximus/semantic_compiler_kernel/blob/main/pyproject.toml), [core/packet.py](https://github.com/Shaximus/semantic_compiler_kernel/blob/main/core/packet.py) |
| Main code checkpoint before documentation refresh | `02d577c485dba6ec9e8162d76b3d8f9336c511fc` | [Commit](https://github.com/Shaximus/semantic_compiler_kernel/commit/02d577c485dba6ec9e8162d76b3d8f9336c511fc) |
| V5 development | 5.0.0rc7, PR #108 open | [PR](https://github.com/Shaximus/semantic_compiler_kernel/pull/108), [candidate manifest](https://github.com/Shaximus/semantic_compiler_kernel/blob/feat/sc-re-001-v5-rc1/calibration_output/RELEASE_MANIFEST_V5_0_0_RC7.json) |
| RC6 code checkpoint | `9d56b97a13ef60f039d37ee7607cbb41c4848c3d` | [Commit](https://github.com/Shaximus/semantic_compiler_kernel/commit/9d56b97a13ef60f039d37ee7607cbb41c4848c3d), [CI #323](https://github.com/Shaximus/semantic_compiler_kernel/actions/runs/46557693154) (passed) |
| Schema | 3.5.0 | [Schema](../schemas/logos_semantic_training_sample_v3_5_0.schema.json) |
| Baseline corpus | 66 compiled entries: 11 GOLD, 55 SILVER | [Manifest](../calibration_output/compiled_entries/manifest.json) |
| Expansion templates | 46 YAML files (45 domains + generic fallback) | [Directory](../expansion/templates/) |

V4.1.0's historical release manifest describes 65 entries at its original checkpoint, with no GitHub Release or registry publication accompanying that manifest. The later SC-SOV-TRADE-001 integration adds the 66th entry, SILVER. Do not rewrite a historical manifest to reflect a subsequent source state. The v4.1.0 tag was not found by the Git reference lookup at this checkpoint. Do not imply that a manifest alone creates a tag, release, downloadable wheel or registry publication.

V5's reference evaluators and proposed entries are not canonical corpus additions. RC6 CI success does not establish empirical validation, complete mutation coverage, external security certification or authorization. The 99 V5 reference test methods are a code inventory, not a separate count of verified pytest assertions.

## Which version should a reader install?

- For the published release, use the historical release page and its actual tag.
- For the current default-branch source, clone main and inspect the installed package version.
- For experimental V5 work, explicitly switch to the candidate branch. Review the RC3 migration notes, RC6 scope and RC7 production-pass migration. Do not install candidate software expecting production authorization or stable behavior.

The [README](../README.md) documents the checkout and links to the active candidate. See [production integration and readiness](PRODUCTION_READINESS.md) for installed-distribution verification, cache trust, strict corpus validation, API boundaries and deployment acceptance. [Production pass integration](PRODUCTION_PASS_2026-12-01.md) records measured external evidence and the exact patch checkpoints. Historical evidence READMEs, patch provenance, source hashes, commercial plan entitlements and frozen release manifests are not rolling version dashboards.

## About description

Recommended version-neutral GitHub About text (to avoid repeating stale counts and version strings):

> Reflexion Semantic Compiler Kernel: evidence-conditioned semantic compilation, schema-checked dataset export, cross-domain invariant mapping, indexed retrieval, consent and authority reference checks, and a bilateral authentication reference. See README for release and candidate status.

A maintainer can change the About text using the settings gear beside About, or the authenticated GitHub CLI:

```bash
gh repo edit Shaximus/semantic_compiler_kernel --description 'Reflexion Semantic Compiler Kernel: evidence-conditioned semantic compilation, schema-checked dataset export, cross-domain invariant mapping, indexed retrieval, consent and authority reference checks, and a bilateral authentication reference. See README for release and candidate status.'
```

The repository file-editing connection cannot update the About setting or publish releases. This documentation refresh does not claim either action.

## Maintenance checklist

At each version/corpus or release change, compare the branch's package version and kernel constant, schema, canonical manifest count and classifications, template inventory, and the actual GitHub Release and review-branch status. Update the README overview and relevant package descriptions. Keep source version, schema version, released tag and proposed reference status distinct. Never repoint historical tags or silently promote candidates. Run `python scripts/repository_status.py` to derive the local checkout facts instead of guessing counts. Use `gh release view --repo Shaximus/semantic_compiler_kernel` to inspect the published release separately.
