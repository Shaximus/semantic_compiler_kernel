# Release status and documentation maintenance

**Integration checkpoint:** 2026-12-01 (local). Source, publication, runtime validation and deployment are distinct. The latest-release API confirmed v3.8.0 after PR #112.

| Surface | State | Authority |
|---|---|---|
| Source/package/kernel | 5.0.0 | [Package](../pyproject.toml), [kernel](../core/packet.py), [manifest](../calibration_output/RELEASE_MANIFEST_V5_0_0.json) |
| Main production remediation | PR #110 merged at d9bac31 | [Merge commit](https://github.com/Shaximus/semantic_compiler_kernel/commit/d9bac3154364f45a72964ee4f102176c0664c08b), [CI](https://github.com/Shaximus/semantic_compiler_kernel/actions/runs/46669735871) |
| V5 integration | PR #108; live merge/check status on GitHub | [Integration PR](https://github.com/Shaximus/semantic_compiler_kernel/pull/108) |
| Published GitHub Release at checkpoint | v3.8.0 | [Releases](https://github.com/Shaximus/semantic_compiler_kernel/releases) |
| Schema | 3.5.0 | [Schema](../schemas/logos_semantic_training_sample_v3_5_0.schema.json) |
| Canonical corpus | 69 entries: 12 GOLD, 57 SILVER | [Manifest](../calibration_output/compiled_entries/manifest.json) |
| Expansion | 46 YAML templates (45 domains + generic fallback) | [Directory](../expansion/templates/) |
| Consent/domain integration | PR #111 merged; three entries added to reach 69 | [Record](INTEGRATION_2026-12-01_CONSENT_DOMAINS.md) |
| Rx design review | PR #112 merged; two unassessed candidates remain outside corpus | [Bundle](../patches/incoming-20261201/rx-sentience-salience-v2/README.md), [post-merge CI](https://github.com/Shaximus/semantic_compiler_kernel/actions/runs/46800841554) |
| Rx salience validation | Explicit synthetic reference and test suite; target runtime integration not certified | [Scope and fixtures](RX_SALIENCE_REFERENCE.md) |

The historical V4.1.0 manifest describes 65 entries at its original checkpoint; the subsequent SC-SOV-TRADE-001 addition brought the corpus to 66 entries (11 GOLD, 55 SILVER). The December 1 consent/domain integration adds Ashborn, Yuta and RADPATH as entries 67–69, with their supplied grades preserved. The V5 source integrates those changes and all RC1–RC7 work. The seven V5 reference capabilities are packaged, while the three proposed structured entries remain ungraded and outside canonical routing and training admission. The 99 V5 reference test methods are a code inventory, not empirical validation. SC-SOV-TRADE-001 remains an unaudited reference with R-16 unmet.

Historical release manifests and incoming source bytes are preserved. The current compiled manifest remains at compiler version 5.0.0 and now records the amended payload hashes plus the three added entries. Scores and schema are unchanged; see the [consent/domain integration record](INTEGRATION_2026-12-01_CONSENT_DOMAINS.md). A source version record is not a tag, published artifact or registry release.

## Which version should a reader install?

Use the actual release page for published artifacts. For V5 source, clone the repository, verify the desired reviewed commit and inspect installed package metadata. See PR #108 for the integration state, [production integration and readiness](PRODUCTION_READINESS.md) for deployment boundaries, and [production pass evidence](PRODUCTION_PASS_2026-12-01.md) for exact independently tested commits. Do not infer production authorization from compiler grades or a passing build.

## About description

Recommended version-neutral GitHub About text (to avoid repeating stale counts and version strings):

> Reflexion Semantic Compiler Kernel: evidence-conditioned semantic compilation, cross-domain invariant mapping, schema-checked dataset candidates, domain and section retrieval, and explicit governance and regulation reference evaluators. See README for source, release and review status.

A maintainer can change the About text using the settings gear beside About, or the authenticated GitHub CLI:

```bash
gh repo edit Shaximus/semantic_compiler_kernel --description 'Reflexion Semantic Compiler Kernel: evidence-conditioned semantic compilation, cross-domain invariant mapping, schema-checked dataset candidates, domain and section retrieval, and explicit governance and regulation reference evaluators. See README for source, release and review status.'
```

The repository file-editing connection cannot update the About setting or publish releases. This documentation refresh does not claim either action.

## Maintenance checklist

At each version/corpus or release change, compare the branch's package version and kernel constant, schema, canonical manifest count and classifications, template inventory, and the actual GitHub Release and review-branch status. Update the README overview and relevant package descriptions. Keep source version, schema version, released tag and proposed reference status distinct. Never repoint historical tags or silently promote candidates. Run `python scripts/repository_status.py` to derive the local checkout facts instead of guessing counts. Use `gh release view --repo Shaximus/semantic_compiler_kernel` to inspect the published release separately.
