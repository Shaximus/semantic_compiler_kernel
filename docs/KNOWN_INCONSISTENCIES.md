# Known Inconsistencies — disclosed, pinned, not silently fixed

**Status:** additive disclosure document (coherence audit 2026-12-09, finding D-4 = audit T2-F2 + T2-F3). Writing this document changed no frozen corpus payload, no published manifest payload or grade, no published schema version, and no license text. The complete fix for the inconsistency below — a schema version bump plus a corpus republish — is a release decision flagged for Curtis at the end of this file.

## 1. The admission invariant

Two shipped documents state the training-admission invariant in the present tense:

- `README.md` (Assessment provenance and gate execution): "Dataset export does not run gates, and failed or incomplete applicable checks block positive training readiness."
- `docs/SCORE_PROVENANCE_AND_GATE_WIRING.md`: "An applicable failed or incomplete gate blocks positive row and mapping training readiness."

## 2. Where the invariant is enforced — and where it is not

- **Live enforcement (exporter code only).** `core/dataset.py` computes
  `blockers = [name for name, gate in gates.items() if gate["applicable"] and gate["passed"] is not True]`;
  when any blocker exists it forces `quality.training_ready = false` and
  `isomorphism_quality.hard_gate_passed = false`, and it always writes the
  blocker names into `semantic_compilation.v2_extensions.training_gate_blockers`.
  Note the live predicate is stricter than "failed": it blocks on any
  applicable gate whose `passed` is not `true` (including `null` — the schema
  permits `passed: null`). The rule landed in commit `648481f` (2026-12-02,
  "fix: bind score provenance and wire gate execution through exports").
- **Published schema gap (3.5.0).** `schemas/logos_semantic_training_sample_v3_5_0.schema.json`
  declares `quality.training_ready` as a bare boolean (line ~1561) and defines
  `training_gate_blockers` (line ~1501) as **optional** (absent from
  `v2_extensions.required`). The schema contains no `if`/`then`/`allOf` or any
  other cross-field rule linking gate outcomes to `training_ready`, so a row
  with `training_ready: true` and a failed applicable gate is schema-valid.
  Audit verification: all 69 rows of `numerology_astrology_corpus_v3_5_0.jsonl`
  validate against the published schema, including the violating row listed
  below, whose `tier_reasons` even read "Schema-valid and compiler complete."
- **Frozen data (not rewritten by this disclosure).** The violating rows predate
  the exporter rule: the two v2.1.3 corpora date to the initial commit
  (`4110edc`, 2026-07-15) and the numerology corpus was added in `567c4d1`
  (2026-11-23); the blocker rule landed 2026-12-02. `calibration_output/RELEASE_MANIFEST_V2_1_3.json`
  pins both v2.1.3 corpora via `artifact_hashes` and its `corpus_statistics`
  count the violating rows as training-ready (`training_ready: 15` calibration,
  `127` release-candidate). Rewriting the frozen payloads would change those
  hashes and the freeze record — a republish decision, not a documentation fix.

## 3. The known-inconsistent census (34 rows)

Every row below carries `quality.training_ready: true` together with a failed
applicable gate — in all 34 cases `substrate_sovereignty`
(`applicable: true`, `passed: false`, `score: 0.0`, reason "sovereignty threat
detected", with the `SOVEREIGNTY THREAT DETECTED: ['MEASUREMENT_PATH_MODIFIED']`
compiler warning retained in the row). None of the 34 rows carries a
`training_gate_blockers` field (the field postdates the corpora).

| Corpus (frozen) | Rows | Violating rows |
|---|---|---|
| `calibration_output/calibration_corpus_v2_1_3.jsonl` | 76 | 1 |
| `calibration_output/release_candidate_corpus_v2_1_3.jsonl` | 500 | 32 |
| `calibration_output/numerology_astrology_corpus_v3_5_0.jsonl` | 69 | 1 |
| **Total** | **645** | **34** |

Sample ids (line numbers within each file):

- `calibration_corpus_v2_1_3.jsonl`: `LOGOS:SAMPLE:c387121e-7f0c-4f` (line 4)
- `numerology_astrology_corpus_v3_5_0.jsonl`: `LOGOS:SAMPLE:9012fba3-6f4e-4d` (line 64)
- `release_candidate_corpus_v2_1_3.jsonl` (32): `66521b38-6dbd-49` (3), `3ba8ceed-98b7-48` (25), `1b7d47df-d87d-4b` (46), `9b4b5331-05b9-4e` (52), `e4cb35a6-8f78-4b` (77), `1c241d84-b787-41` (105), `5c7ecafc-9032-43` (126), `b90daf80-4140-40` (154), `e8ea2b13-a076-40` (165), `820d763b-c258-42` (172), `5a6ee1db-f921-4b` (187), `b87cd2ed-8a8e-4d` (190), `6084e22f-446e-42` (198), `be969b62-a91d-43` (200), `03d9c08b-5de6-4a` (253), `61301716-ae05-4a` (293), `c27f01df-0588-4b` (308), `1a37d684-c595-40` (338), `e0c8f3e6-7112-40` (341), `ec1c5787-0661-49` (343), `f3d470b1-1a4f-45` (355), `f0272e94-29a7-4e` (360), `5e27ca51-3461-42` (365), `6c8f7d7a-3e85-40` (373), `2e853a5a-db6a-42` (382), `9ef5bf30-8649-4d` (403), `ca92368c-13eb-47` (451), `5ba88425-59d8-4c` (459), `5067b295-927c-43` (479), `5067485c-03c4-44` (489), `627c1b40-3df8-44` (495), `acd337f1-fc2c-48` (496) — all prefixed `LOGOS:SAMPLE:`.

Related disclosed context (not invariant violations): a further 50 frozen rows
(3 in the calibration corpus, 47 in the release-candidate corpus) carry a failed
applicable gate with `training_ready: false` — consistent with the invariant's
conclusion, but they lack the `training_gate_blockers` field that the live
exporter always writes. 21 of the 50 carry `passed: false` explicitly; the remaining 29 carry
`passed: null`. The aligned successor draft rejects both cases without the
correct blocker field (section 4).

**CI pin:** `tests/test_corpus_integrity.py::FrozenCorpusAdmissionCensusTests`
pins this census — the exact 34 sample ids, the per-corpus counts, and the
invariant that the set does not grow. Any new violating row fails the suite; a
republish that clears the census forces a deliberate test update.

## 4. Aligned successor schema (draft only — not published or default)

`schemas/logos_semantic_training_sample_v3_6_0_DRAFT.schema.json` is an
**unreleased DRAFT** successor derived from published 3.5.0. The merge audit
closes the earlier draft/exporter desynchronization:

- A gate is a blocker exactly when `applicable: true` and `passed` is
  `false` or `null` (the live predicate is `passed is not True`).
- Every row must include `semantic_compilation.v2_extensions.training_gate_blockers`.
  Membership must exactly match the nine exported gate records; passing or
  inapplicable gates, unknown names, and duplicates are rejected. An empty
  list is correct only when no gate blocks admission.
- Any blocker forces `quality.training_ready` and
  `quality.isomorphism_quality.hard_gate_passed` to false, as well as every
  mapping's `training_ready`. When embedded SFT metadata is present as an
  object, it must carry `qwen_sft_ready: false` and `review_status: "draft"`.
- The reverse does not hold: no blocker does not guarantee readiness, because
  privacy, mapping quality and other admission requirements still apply.

`tests/test_score_gate_exports.py::DraftAdmissionSchemaTests` explicitly
loads and checks the full draft with real exported rows and mutations covering
every gate, false/null, missing and spurious blocker names, multiple blockers,
hard-gate state, mapping readiness and SFT metadata. This is schema contract
testing, not live schema selection: the default exporter and validator still
use published 3.5.0; the draft retains a distinct schema ID.

## 5. Remaining release operation

The aligned draft fixes the prospective schema contract. Historical 3.5.0
validation and the frozen 645-row census remain unchanged. To retire the
historical inconsistency, promote a versioned 3.6.0 schema and exporter,
regenerate the affected corpora with a new freeze manifest and fresh hashes,
and independently verify admission and artifact integrity. Separately
recompute the 41 stale canonical-manifest confidence values without changing
the original entry payloads or grades. Preserve prior release artifacts and
their historical hashes. These release operations are not performed by this
merge; until then the 34 inconsistent rows remain disclosed and pinned.
