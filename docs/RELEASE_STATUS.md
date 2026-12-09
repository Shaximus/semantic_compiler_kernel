# Release status and documentation maintenance

**Integration checkpoint:** 2026-12-02. Source, publication and deployment are distinct.

| Surface | State | Authority |
|---|---|---|
| Source/package/kernel | 5.1.0 | [Package](../pyproject.toml), [kernel](../core/packet.py), [manifest](../calibration_output/RELEASE_MANIFEST_V5_1_0.json) |
| Main production remediation | PR #110 merged at d9bac31 | [Merge commit](https://github.com/Shaximus/semantic_compiler_kernel/commit/d9bac3154364f45a72964ee4f102176c0664c08b), [CI](https://github.com/Shaximus/semantic_compiler_kernel/actions/runs/46669735871) |
| V5 reference integration | Historical PR #108 | [Integration PR](https://github.com/Shaximus/semantic_compiler_kernel/pull/108) |
| V5.1 reviewed source integration | Source-minimized public candidates, two domains and router fix | [Integration evidence](INTEGRATION_2026-12-02_V5_1_0.md) |
| Published GitHub Releases | Check the release page separately; historical December 1 checkpoint was v3.8.0 | [Releases](https://github.com/Shaximus/semantic_compiler_kernel/releases) |
| Published/default schema | 3.5.0 | [Schema](../schemas/logos_semantic_training_sample_v3_5_0.schema.json) |
| December 9 coherence audit | PR #124; successor schema 3.6.0 DRAFT aligned to live admission | [PR](https://github.com/Shaximus/semantic_compiler_kernel/pull/124), [draft](../schemas/logos_semantic_training_sample_v3_6_0_DRAFT.schema.json), [disclosure](KNOWN_INCONSISTENCIES.md) |
| Canonical corpus | 69 entries: 12 GOLD, 57 SILVER | [Manifest](../calibration_output/compiled_entries/manifest.json) |
| Expansion | 48 YAML templates (47 domains + generic fallback); two reviewed structural additions | [Directory](../expansion/templates/) |
| December 2 source candidates | 18 PROPOSED_UNGRADED entries; no canonical admission | [Reviewed bundle](../calibration_output/candidate_bundles/2026-12-02/README.md) |

The historical V4.1.0 manifest describes 65 entries at its original checkpoint; the subsequent SC-SOV-TRADE-001 addition brought the corpus to 66 entries (11 GOLD, 55 SILVER). The December 1 consent/domain integration adds Ashborn, Yuta and RADPATH as entries 67–69, with their supplied grades preserved. The V5 source integrates those changes and all RC1–RC7 work. The seven V5 reference capabilities are packaged, while the three proposed structured entries remain ungraded and outside canonical routing and training admission. The 99 V5 reference test methods are a code inventory, not empirical validation. SC-SOV-TRADE-001 remains an unaudited reference with R-16 unmet.

Historical release manifests remain unchanged. The December 2 private submission and review correspondence are excluded; the public candidate derivative is revision 0.2.2rc1 and rebuilds from public definitions and synthetic examples. The current compiled manifest advances its compiler version to 5.1.0 while retaining all 69 canonical entry payloads, hashes and grades from the base commit. The published/default schema remains 3.5.0. The December 9 draft is explicitly exercised in tests and is not yet a published or default runtime schema. Historical frozen inconsistencies are disclosed and pinned; corpus and manifest republication require a new versioned freeze. The earlier payload additions are documented in the [consent/domain integration record](INTEGRATION_2026-12-01_CONSENT_DOMAINS.md). A source version record is not a tag, published artifact or registry release.

## Which version should a reader install?

Use the actual release page for published artifacts. For V5.1 source, clone the repository, verify the desired reviewed commit and inspect installed package metadata. See the [V5.1 integration record](INTEGRATION_2026-12-02_V5_1_0.md), [production integration and readiness](PRODUCTION_READINESS.md) for deployment boundaries, and [earlier production pass evidence](PRODUCTION_PASS_2026-12-01.md) for historical independently tested commits. Do not infer production authorization from compiler grades or a passing build.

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
