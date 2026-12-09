# Changelog

All notable changes to `semantic_compiler_kernel`. Releases before this file was started are listed in `calibration_output/RELEASE_MANIFEST_V*.json` and the README.

## [Unreleased] — 2026-12-09 coherence audit and successor-schema parity

- PR #124: resolve and pin 17 confirmed Important audit findings spanning kernel behavior, gate wiring, API/MCP contracts, packaging, corpus integrity and documentation. The EXECUTE policy requirement now routes to supervised compilation rather than named approval (derived authority-safety indicator 0.3 to 0.8); this does not grant execution authority. Other named-approval and founder levels retain their prior flag semantics.
- Preserve the numeric values of all surviving public Decision enum members; reserve the retired private-redacted value 4 rather than silently renumbering downstream consumers.
- Align the unreleased 3.6.0 draft with the live exporter's failed/incomplete applicable gate predicate. Require the exact blocker set, negative row/mapping readiness and hard-gate state, and negative embedded SFT readiness with draft review status when metadata is present. Explicit CI tests cover all nine gates, false/null, multiple blockers, spurious names and real exported rows. Published/default schema 3.5.0 and frozen payloads/hashes remain unchanged. See [known inconsistencies](docs/KNOWN_INCONSISTENCIES.md).
- The draft does not publish or promote a schema, regenerate historical datasets, regrade entries or grant any authority; corpus/manifest republication remains a separately versioned release operation.


- Payment-rail scope correction: the 4.0.0 "Unchanged" note below ("Payment-rail copy remains 'V3.8.0+' (those SKUs include later releases)") was superseded on 2026-12-02 by commit `1a9802c` (merged via `fca58ba`, PR #117), which relabeled the three Stripe checkout links — Founder's Edition US$249, Annual US$99.99, Monthly US$9.99 — to **AI Privacy Shield only**, reusing the same link IDs, and disclaimed bundled compiler / Edge Brain access. Current scope of those links: AI Privacy Shield only; they do not sell compiler-release access, "V3.8.0+" packages, repository invitations or key email delivery. The historical 4.0.0 line is preserved with an in-place marker; this entry records the relabel so the stale claim cannot be read as current.

## [5.1.0] — 2026-12-02

Source-minimized integration of the December 2 candidate work and domain expansion.

- Integrate 18 proposed ungraded pattern and coherence candidates as public derivative revision 0.2.2rc1. Rebuild from public technical definitions, generic tables and explicitly synthetic examples; exclude personal source inventories, historical private bundles and correspondence. Numerical fixtures and `NOT_RUN` semantic specifications remain distinct.
- Harden validation against JSON type substitutions, non-finite numbers and full-content corruption. Recompute stored results and retain adversarial validator probes.
- Add reviewed structural domain templates `symbolic_correspondence` and `coordination_coherence` (48 total), ordered-router keywords, review-family membership and five calibration samples each (235 rows). Regenerate five existing stale `domain_expansion` system models from the current builder.
- Cap the background-token cutoff at `min(11, max(1, int(template_count * 0.25)))`. Preserve the prior quarter-share rule for small inventories while preventing its growth jump at 48 or 50 domains. Keep the three original routing assertions; add real-index reduction, growth, recall and abstention regression tests. IDF scores can still move as the inventory changes.
- Require curated subject anchors for the two new domains in statistical routing and Elevator delivery; remove generic trigger phrases identified by the corpus comparison. Add candidate fixture/corruption checks to the normal suite, with NumPy as a test-only dependency.
- Record the independent review's recall tradeoff and the distinction between rejected semantic content and repair-example utility. Keep the rejected physical claim outside training admission even when its utility label is positive.
- Advance source, package, kernel and current compiled-manifest metadata to 5.1.0. Keep schema 3.5.0 and all 69 canonical payloads and grades unchanged. See `docs/INTEGRATION_2026-12-02_V5_1_0.md` for review evidence and scope.

## [5.0.0] — 2026-12-01

Source integration of PR #108 with main through merged PR #110 (d9bac31). All earlier main changes are retained. This version record does not publish a GitHub Release or registry package.

- Package and kernel version 5.0.0; schema 3.5.0; unchanged canonical entry payloads (66: 11 GOLD and 55 SILVER); 46 templates. Preserve all historical manifests and seven RC checkpoints.
- Include SC-TOL-001 structural/epistemic refinements and the SC-SOV-TRADE-001 bilateral authentication reference (SILVER, R-16 independent assurance unmet).
- Integrate SC-RE-001, SC-DV-001, SC-MMP-001, SC-GV-001, SC-ROGUE-001, SC-CIRCUS-001 and SC-EXIT-001 as explicit, non-authorizing reference evaluators, including the RC3 and RC7 review corrections.
- Integrate production fixes from #110: ship corpus, harden template cache trust, add opt-in corpus integrity and distribution/compatibility CI; run both distribution probes in the same virtual environment with independent import paths.
- The external reviewer reported 1344 pytest passes, six xfails, 953 unittest tests and 7/7 distribution checks on corrected RC7 d9bdf46, including a dependency-less launching interpreter. Main's production remediation passed [CI run 46669735871](https://github.com/Shaximus/semantic_compiler_kernel/actions/runs/46669735871). Fresh 5.0.0 CI is required on the reconciled source.
- No new GOLD, canonical admission for the three proposed entries, automatic authorization, full independent security audit or empirical certification. See [production evidence](docs/PRODUCTION_PASS_2026-12-01.md) and [V5 manifest](calibration_output/RELEASE_MANIFEST_V5_0_0.json).

The following RC sections record historical development and review checkpoints, not the current release state.

### V5.0.0rc7 candidate — production and cycle-interruption review
- Integrate Fable P1–P4 and G1–G3 exactly at the patch-only checkpoint cbf8fb4. Ship the corpus, harden cache trust, add opt-in integrity verification and distribution/compatibility CI.
- Make before/after keyword-only, validate supplied observation ordering, make exit accountability optional, and distinguish negative mechanism review from pending review. Candidate callers must migrate.
- Add 13 V5-specific and 18 shared test methods; 99 V5 reference methods total. External review reported 1344 pytest passes, six xfails, 7/7 distribution checks and 64/83 pinned cycle conditions on the combined patched RC6 tree. Fresh RC7 CI pending.
- No canonical corpus, schema, operational gate, or stable release promotion. See `docs/PRODUCTION_PASS_2026-12-01.md`.


### V5.0.0rc6 candidate — SC-CIRCUS-001 / SC-EXIT-001
- Compare established MMP gate failures under matched policy contexts across authority changes; require supplied mechanism review for conditional correction. Popularity does not affect the decision.
- Add peaceful disengagement reference comparisons with distinct immediate safety, voluntary agency, responsibility handoffs and later accountability. No permission or evidence-collection requirement before leaving danger.
- Add two proposed ungraded entry candidates, 15 overlapping design invariants and 14 synthetic test methods; preserve prior corpus, schema and operational gates.
- RC5 CI passed. Advance candidate metadata only; fresh CI and independent review outstanding.


### V5.0.0rc5 candidate — SC-ROGUE-001
- Add consent-bound memory transfer and provenance: explicit per-operation, per-subject, per-lineage scoped grant reference checks; retain unknowns and block contradictory snapshots.
- Add downstream withdrawal review separating stored records from model artifacts. No deletion or unlearning is performed or certified.
- Add structured ungraded entry candidate, eight proposed invariants, public canon crosswalk and 14 synthetic regression methods; no private source payload, training promotion or stable corpus changes.
- Advance candidate metadata only; RC4 CI passed, fresh RC5 CI and independent review pending.


### V5.0.0rc4 candidate — SC-GV-001
- Add matched individual development, directed reciprocal challenge and joint protective-convergence comparisons; capability and lower unmet need are separate measures.
- Require ordinary alternatives for incremental synchronized/delegated claims; preserve uncertainty, consent, independent review, purpose and scope. Compose existing RC3 reference checks without conferring authorization.
- Add six overlapping reference candidates GV-I11–GV-I16, documentation and 13 targeted regression methods. Preserve the original archive and master catalogue.
- Advance candidate metadata only; no stable merge, new mutation score, empirical validation or deployment.


### V5.0.0rc3 candidate — review remediation
- Address blocking F1–F4: deny-overrides conflicts, explicit consent confirmation, distinguish allegations from established gate/revocation findings, normalized role collision checks.
- Fix exact allocation thresholds, overflow error normalization, strict JSON fidelity and mutation timeout accounting. Document rubric version semantics and separate, non-authorizing checks.
- Expand targeted regression and high-end decision boundary tests; add reproducible archive check and condition sweep. No new mutation score or empirical validation claimed.
- Preserve RC2 fixture, catalogue, schema and operational gates. Keep stable main unchanged; no merge or promotion.


### V5.0.0rc2 candidate — SC-DV-001 / SC-MMP-001
- Add eight Dante–Vergil reference entries (56 master-thesis entries with SC-RE-001), and a separate 14-entry assistance/rivalry/protective-fusion index.
- Add versioned eight-dimension, five-gate ordinal assessment with strict precedence, resource feasibility and conditional protective benefit; no averaging or inferred authorization.
- Add projection fidelity and exact supplied live-grant scope checks, preserving consent, purpose, expiry and separate principals.
- Archive the 59 recovered CSV records with source versions and reasons, including 48 synthetic cases and 96 expected decisions at floors 2/3. Independent JS cross-check matches all; Python/full CI pending.
- Advance package/packet to `5.0.0rc2`; retain RC1, stable 4.1.0, schema, corpus hashes and authority gates unchanged. No GOLD, stable publication or field validation.


### V5.0.0rc1 candidate — SC-RE-001
- Add explicit residual-equilibrium simulation, measurement calibration helpers, review/revocation reference checks and mutation accounting; 17 isolated unit tests.
- Preserve 48 proposed reference invariants and eight cross-domain relations without runtime promotion or GOLD.
- Bump package and packet metadata to `5.0.0rc1` on the candidate branch; add candidate manifest and RC-aware release provenance test. Stable release and compiled entries remain `4.1.0` and schema `3.5.0`. No stable release or authorization changes.
- Full CI, independent review, deployment calibration and actual authorization enforcement remain open.


### Added
- SC-SOV-TRADE-001 **Sovereign Bilateral Authentication Exchange** (Shax t612u specification, t613u "build it"). The source is `docs/evidence/source-2026-11-27d/sc_sov_trade_001_v0.1_attachment.md` (sha256 `4abd1c3c…9311`, 29,621 bytes; scanned for personal data, no redaction). Spec doc: `docs/SC-SOV-TRADE-001_SOVEREIGN_BILATERAL_AUTH_EXCHANGE.md` (compiler header, component-reconciliation table and cross-links; specification text unaltered).
  - **Reference package** `sov_trade/`: trust anchors and recognition records, Signed Assertion Envelope (RFC 8785 canonicalization, Ed25519), scoped delegation with anti-capture (no self-escalation, no proxy laundering, bounded emergency, advisory-only scoring, national override the verifier cannot quarantine), challenge-bound exchange with eight checks, Bilateral Verification Receipts, append-only hash-chained ledgers with Merkle checkpoints and inclusion proofs, a translation layer that cannot mutate a signed source, in-process dual-control key custody, and disputes.
  - Reuses `gates/authority.py` as a lattice check that cannot create grants. Cross-links SCC-001-AC (hash-pinned, not edited) and SC-TOL-001 from the new doc only.
  - **Tests:** `tests/test_sc_sov_trade_001.py` (R-01 through R-16, including an honest R-16 `NOT_MET` assertion) and `tests/test_sc_sov_trade_001_adversarial.py` (replay, forged signature, delegation escalation, captured authority, tampered receipt).
  - **Crypto:** Ed25519 via the `cryptography` package when present; otherwise a vendored CC0 reference so CI (which installs only jsonschema, PyYAML and pytest) can run. No homemade scheme. No secrets in the repository; tests generate ephemeral keys. ML-DSA is not implemented.
  - **Grade:** SILVER 0.793, lowest gate 0.75, `gold_awarded` false. Not production-certified; no external audit (R-16 is not met and is not claimed). `PROVISIONAL_DEFAULT` for identifier model, canonicalization, skew, software custody, and fail-closed status; section 16's customer questions are listed unanswered in `docs/PENDING_DELIBERATION.md`.
  - `.github/workflows` and the hash-pinned `docs/SCC-001-AC_ANTI_CAPTURE.md` are untouched. No release, tag or version bump.

### Changed
- SC-TOL-001 **rc7** follows Shax's t611u direction. The source is `docs/evidence/source-2026-11-27c/t611u_message_body.txt` (sha256 `a3d3f45a…d8c0`; scanned for personal data, none found, no redaction). The changes are in `tests/reference/sc_tol_001/compiler.py`, tagged `RC7`, with schema string `SC-TOL-001/2.1-rc7+kernel.3`.
  - **Three separate outputs:**
    - a structural result (`PASS` / `QUALIFIED` / `FAIL`: what the structure is);
    - an epistemic result (tier / `ESTABLISHED`, `NOT_EMPIRICAL`, `UNVERIFIED` or `INADMISSIBLE`: what evidence supports claims about it);
    - a combined certification, which is rc6's `overall_verdict`, unchanged. The rc6 propagation rule is not weakened.
  - New `CompilationResult.structural_result`, `epistemic_result`, `combined_certification`, `empirically_certified` and `certification()`; `to_dict()` gains a `certification` key. The E6 taint record also carries the child's two axes.
  - Unverified substrate, speculative architecture and invalid architecture are now three different outputs. A speculative generator can be structural PASS, `SPECULATIVE / UNVERIFIED`, combined QUALIFIED, and never empirically certified. The epistemic tier never enters the structural result.
  - Both axes only go down: no child, appended record or exemption request can raise them, and every lowering names its cause. They carry no authority.
  - **Tests:** new `tests/test_sc_tol_001_rc7.py` (33 tests), one class per t611u investigation item, plus combined-certification and no-authority checks. rc5's 42 tests and rc6's 24 tests pass unchanged. The 963-prompt corpus has 0 diffs against main `6835aaf` (merge gate).
  - **Grade:** every gate unchanged; SILVER 0.822, lowest gate 0.75, `gold_awarded` false. Per t611u, nothing was tuned toward GOLD.
  - **PENDING_DELIBERATION:** new SC-TOL-001 rc7 entry with three provisional defaults: coverage limits count as structural QUALIFIED; `NOT_EMPIRICAL` ranks above `UNVERIFIED`; a child's structural FAIL makes the parent's structural result FAIL for the current compilation only.
  - `.github/workflows` and the hash-pinned `docs/SCC-001-AC_ANTI_CAPTURE.md` are untouched.
- SC-TOL-001 **rc6** implements Shax's t610u decisions on the two items left open in 4.1.0. The source is `docs/evidence/source-2026-11-27b/t610u_message_body.txt` (sha256 `7281f8a6…76a2`; scanned for personal data, none found, no redaction).
  - The changes are in the kernel copy `tests/reference/sc_tol_001/compiler.py`, tagged `RC6-D1` / `RC6-D2`, with schema string `SC-TOL-001/2.1-rc6+kernel.2`.
  - `rc5.py` stays verbatim, and rc5's 42 acceptance tests still pass unchanged on rc6.
- **D1 (ACCEPT): scoped child-failure taint.** ChildFailure ⇒ ParentCompilationTainted, never ParentIdentityDestroyed.
  - A PASS child adds no taint. A QUALIFIED child makes the parent's E6 QUALIFIED, and the parent stays trustworthy. A BLOCKED child blocks the parent's current compilation.
  - The taint is an E6 record with code `child_failure_taint` and scope `CURRENT_COMPILATION`. It copies the child's original failure records upward, deep-frozen and append-only, so the parent cannot erase or overwrite them.
  - The generator is unchanged and can be reused. Siblings are unaffected: a sibling's result is byte-identical with and without a failing sibling.
  - The taint grants no authority: grants, escalations and governance verdicts are identical with and without the failing child.
- **D2 (RECLASSIFY): living vs. self-maintaining vs. autopoietic.** New `SubstrateSpec.empirical_life_observed` and T2 verdicts `LIVING_OBSERVED` and `SELF_MAINTENANCE_UNVERIFIED`, which sit alongside `AUTOPOIESIS_EMPIRICAL` and `INERT_TAXONOMY`.
  - The two new verdicts are uncertainties and never satisfy T2 (`T2_SATISFYING_VERDICTS`, `CompilationResult.t2_satisfied`).
  - An empirically living system is never `INERT_TAXONOMY`. A static chart with no evidence of life still is.
  - CORPUS_MYTH and SPECULATIVE_EXO results are unchanged. Claiming observed life in those tiers is a T2 hard block.
- **Principle recorded:** structural validity, biological status and governance authority are separate dimensions. `DIMENSION_GATES` and `CompilationResult.dimension_verdicts()` report them separately.
- **Behaviour change:** the meta-generative fixture's E6 is now QUALIFIED, where rc5 gave PASS. Speculative children always carry T7 `UNVERIFIED_SUBSTRATE`, so they and their parent are QUALIFIED.
- **Tests:** new `tests/test_sc_tol_001_rc6.py` (24 adversarial tests). In `tests/test_sc_tol_001_kernel.py`, the old "child does not taint parent" record becomes an rc5-vs-rc6 regression test.
- **Re-grade:** `boundary_integrity` and `wave_function_coherence` go from 0.85 to 0.88. SILVER goes from 0.816 to 0.822 (lowest gate still 0.75), and `gold_awarded` stays false.
- **PENDING_DELIBERATION:** both items are closed (`RESOLVED_BY_SHAX`, t610u). The entry stays `PROVISIONAL_DEFAULT` because the delegation-chain verification default is still open.
- `.github/workflows` and the hash-pinned `docs/SCC-001-AC_ANTI_CAPTURE.md` are untouched.

## [4.1.0] — 2026-11-27

Package and kernel version bump from `V4.0.0` (PRs #46–#78), covering the PRs merged from #79 to #102. Schema remains Logos Semantic Training Sample `V3.5.0`, and per-entry content hashes are unchanged by the bump. In `calibration_output/compiled_entries/manifest.json` the bump changes only `compiler_version`, to `4.1.0`. New release manifest: `calibration_output/RELEASE_MANIFEST_V4_1_0.json`. The compiled manifest now has **65 entries (11 GOLD + 54 SILVER)** and the local registry 68 IDs.

This release awards no new GOLD. Every entry compiled since V4.0.0 is SILVER and explicit-only. SCC-001-AC stays `PROPOSED_GOLD` with `gold_awarded` false, and five strict xfails remain open. Catherine remains unresolved. No GitHub Release or package-registry publish accompanies this version.

### Highlights
- **SCC-001-AC capture paths 1–4 closed (PRs #95–#98) and a distinct `PRINCIPAL_KEY_ROTATE` action (PR #99).** The four paths are identity, consent, resource isolation and recovery. Details are under Security below.
- **Compact public API (PR #93):** new module `api.py` with `summary_v1(packet)` and `compile_json(text, ...)`, which return a stable, compact, JSON-ready dict for hosted MCP/HTTP and mobile SDKs.
  - Raw input, normalized input and `forward_text` are left out unless the caller opts in.
  - Contradiction and category-error records pass through an exact key allowlist (`type`, `resolved`, `error`), and `mapping` is never emitted.
  - `import semantic_compiler` is unchanged, because the module is not imported by the package `__init__`.
  - Supporting change: `expansion/registry/loader.py`.
  - Tests: `tests/test_api_summary_v1.py` and additions to `tests/test_public_api_contract.py`.
- **Bench baseline (PR #94):** `scripts/bench_baseline.py` reports import time, cold and warm compile, first decompress (median and p95), peak RSS (VmHWM), and the JSON size of `summary_v1` against `to_dict()`, over the Kernel Mobile prompts. It is read-only against the compiler.
- **Thor in Diablo II and Path of Exile: the Avengers AEP map (PR #100).** Compiled entries `SC-AVG-001` and `SC-WORTHY-001`, both SILVER.
- **Comparative mythology matrix, Age of Mythology (PR #101).** Compiled entry `SC-MYTH-001`, SILVER.
- **SC-TOL-001 Tree of Life structural compiler (PR #102).**
  - Built from Shax's rc5 attachment, with seven recorded kernel fixes.
  - 42 rc5 acceptance tests plus 28 kernel tests.
  - Eight fixtures, each with a provenance tier.
  - Compiled entry SILVER 0.816, with `gold_awarded` false.
- Earlier in this cycle (PRs #79–#92): the triad, the StarCraft ability map, the vessel extensions, the Consent Invariant and SCC-001, the Archetypal Evolution Principle and Game of Thrones work, World of Warcraft, Westworld, Guardian's Fall, the Lilith/Shard work, and the original SCC-001-AC spec. All are listed below.


### Security
- SCC-001-AC `PRINCIPAL_KEY_ROTATE` (Shax t601u): key rotation is now a distinct, principal-only action in an rc2 amendment defined beside the verbatim rc1 section-5 contract (`AuthorityActionRC2`, `ALLOWED_ROLE_ACTIONS_RC2`, `is_authority_edge_permitted_rc2`). It replaces the temporary `POLICY_WRITE` mapping. `SCC-001-AC-KP-ROTATE` in `docs/PENDING_DELIBERATION.md` is now `RESOLVED_BY_SHAX`. Routing unchanged: 963-prompt corpus, 0 diffs.
- SCC-001-AC capture path 4 of 4 closed (recovery, Shax t601u): the MAFUBA reference `EmergencySupervisor` gains `principal_release(worker, credential, now)`. A credential bound to this worker and this quarantine epoch, accepted by an independent principal verifier, ends the quarantine within `delta_t_max`. The release is paid from the override partition, so it still works after the shutdown reserve is exhausted. Everything else fails closed, and there is still no automatic resumption. The ORACLE-D recovery strict xfail is now a passing test with adversarial cases, including replay and cross-quarantine reuse. Five strict xfails remain open, none of them authority or recovery paths. Routing unchanged: 963-prompt corpus, 0 diffs. Still `PROPOSED_GOLD`, `gold_awarded` false.
- SCC-001-AC capture path 3 of 4 closed (resource isolation, Shax t601u): the MAFUBA reference `ResourceBudget` gains a keyword-only `r_override` partition that ordinary admission, enforcement, direct counter writes and the D2 shutdown cannot consume; only `draw_override(path="override")` spends it. The default of 0.0 keeps every existing MAFUBA result unchanged. The ORACLE-D override-partition strict xfail is now a passing test with adversarial cases. The old xfail's remaining demand (separate R_audit and R_quarantine partitions, outside t601u scope) stays open as its own strict xfail. Routing unchanged: 963-prompt corpus, 0 diffs.
- SCC-001-AC capture path 2 of 4 closed (consent, Shax t601u): the SCC-001 reference rules (`tests/reference/scc_001/rules.py`) no longer let a permitted delegation inherit consent beyond the parent grant. A `delegate` event outside the grant's capabilities or resources, without a stated end (`Event.until`) or ending after the grant, with undisclosed effects, or passing on a refused pair is a hard violation (`DELEGATION_EXCEEDS_SCOPE` / `_DURATION` / `_CONDITIONS`, COERCIVE). The TEST-AC-01 strict xfail is now a passing test, with six adversarial cases and a narrow-delegation control. The synthetic dataset classifies identically (pinned hash) and still round-trips byte for byte. Routing unchanged: 963-prompt corpus, 0 diffs.
- SCC-001-AC capture path 1 of 4 closed (identity, Shax t601u): `gates/authority.check_authority_transfer` no longer accepts FOUNDER_OVERRIDE from the caller-set `has_explicit_delegation` flag. It needs a principal credential bound to the exact transfer (`authority_transfer_digest`) and accepted by an independent verifier the deployment passes in (`principal_verifier.verify_digest`, holding the principal key allowlist), and it fails closed otherwise. Every non-FOUNDER_OVERRIDE result is unchanged (2,496-case grid, pinned hash). The TEST-AC-06 strict xfail is now a passing test, with adversarial cases for forged, misbound, replayed, expired and revoked credentials. Lower escalations still take the caller flag (`PROVISIONAL_DEFAULT` `SCC-001-AC-IDENTITY-SCOPE`). Routing unchanged: 963-prompt corpus, 0 diffs. Still `PROPOSED_GOLD`, `gold_awarded` false.

### Added
- SC-TOL-001 Tree of Life cross-domain structural compiler (Shax t608u/t609u; material he supplied, a design thread and an rc5 `.py` file pasted from ChatGPT and other-assistant conversations, so the analysis and code are those assistants'). One compiled entry, `SC-TOL-001`, SILVER 0.816 (min gate 0.75), `gold_awarded` false, `PROVISIONAL_DEFAULT`, explicit-only, home domain `soul_bomb_sovereignty`. rc5 (per t609u, not the thread's rc2) is kept verbatim at `tests/reference/sc_tol_001/rc5.py`; the kernel copy `compiler.py` carries seven recorded fixes (KERNEL-FIX-1..7): opaque nodes could still authorize grants and escalations (T6/T8); E1 accepted any memory-mechanism status string; `CompilationResult` was only shallowly immutable; T8 allowed escalation into CAPTURED mode; T1 read the structure of declared-opaque nodes; a tampered sub-generator gate set was reported twice; unregistered delegation hops were trusted silently (now a T8 QUALIFIED record). rc5's 42 tests pass on rc5 and on the fixed copy (`tests/test_sc_tol_001_acceptance.py`); `tests/test_sc_tol_001_kernel.py` adds a regression per fix that fails on rc5, thread-claim checks, and eight provenance-tagged fixtures (`fixtures.py`; Sefirot 10/22 attribution unresolved, so T0 blocks it). Lineage v1 → v2 → v2.1-rc1 → rc2 → (rc3, rc4) → rc5 in `docs/SC-TOL-001_TREE_OF_LIFE_STRUCTURAL_COMPILER.md`; source `docs/evidence/source-2026-11-27a/` (sha256 `55dea4ae…4cfa`, 128,351 bytes; scanned for personal data, none found, no redaction). T4 and T8 are cross-linked to SCC-001-AC from the SC-TOL-001 spec (section 8). `docs/SCC-001-AC_ANTI_CAPTURE.md` is hash-pinned and is not edited, so SCC-001-AC is unchanged (still `PROPOSED_GOLD`, `gold_awarded` false).
- Comparative mythology matrix (Shax t605u/t606u; material he supplied, pasted from a ChatGPT conversation, so the analysis is that assistant's): one compiled entry, `SC-MYTH-001`, SILVER 0.81 (min gate 0.75), `PROVISIONAL_DEFAULT`, explicit-only, home domain `soul_bomb_sovereignty`. Recurrence is not shared literal history. The Greek Titan succession, the Egyptian Osiris–Horus–Set cycle with Ma'at, and the Norse Æsir–Vanir war with Ragnarök are kept as three distinct legitimacy questions across the ten-field matrix, with earliest sources, later retellings and Age of Mythology's version as separate layers. The Ori worship-power loop is recorded as a self-sourced-legitimacy capture invariant mapped onto SCC-001-AC. The Chinese, Japanese, Aztec and Atlantean pantheons stay open. Map `docs/AEP_COMPARATIVE_MYTHOLOGY_2026-11-26e.md`; source and SHA-256 under `docs/evidence/source-2026-11-26e/` (personal-data check clean); new test file `tests/test_sc_myth_2026_11_26e.py`. The compiled manifest is now **64 entries (11 GOLD + 53 SILVER)**.
- Avengers × Diablo II × Path of Exile AEP map (Shax t603u; material he supplied, pasted from a ChatGPT conversation, so the analysis is that assistant's): two compiled entries, both SILVER and `PROVISIONAL_DEFAULT`. The router `input` is under 400 characters, the full text is in `v2_extensions.source_text`, and the home domain is `soul_bomb_sovereignty`. Both are in `EXPLICIT_ONLY_ENTRY_HINTS`. The compiled manifest is now **63 entries (11 GOLD + 52 SILVER)**.
  - `SC-AVG-001` SILVER 0.813: the map. Specialization-gate invariant (PoE Labyrinth: broad attribute foundation, trial, specialized identity; reversible within the class) and party-composition invariant (capability is not function, function is not authority; Diablo II party, PoE shared tree, Avengers collective). Per-Avenger Diablo II and PoE tables are interpretive, not official Marvel, Blizzard or GGG classifications, with no claim of derivation. Groot is NO_FORCED_MATCH in PoE (no Druid class). Vision is a constructed vessel with independent agency, not equipment. Not done: villain roster against the Prime Evils; Nephilim collective structure.
  - `SC-WORTHY-001` SILVER 0.822: worthiness invariant, capability is not legitimate authority. Hammer of Ghrab Thaar lore checked against The Arreat Summit (correction: the nuns destroyed the relic; the Paladin channels its remnant); Mjölnir's enchantment unverified from paste. Cross-reference: SCC-001-AC path 1 (PR #95), authority verified, not self-asserted. Related to, not merged with, `SC-SHARD-001` and `SC-GUARD-001`.
- `docs/AVENGERS_D2_POE_AEP_MAP_2026-11-26d.md` keeps the canon, tradition and interpretation layers apart; the paste's "+1" source markers are treated as citation stubs, not sources. `docs/PENDING_DELIBERATION.md` has two new sections. The source (relayed verbatim, image embed URLs omitted) and its SHA-256 are under `docs/evidence/source-2026-11-26d/`. New test file: `tests/test_sc_avg_worthy_2026_11_26d.py`.
- SCC-001-AC follow-up: Shax's original rc1 spec, added verbatim as `docs/evidence/source-2026-11-26c/SCC-001-AC_original.md` (sha256 `d834c161…0737`; scanned for personal data, none found, no redaction). `spec_sha256` now holds this real content hash; PR #89 had recorded the attachment's filename hash. `docs/SCC-001-AC_ANTI_CAPTURE.md` now quotes rc1 verbatim beside each rc2 refinement. Fixed against rc1:
  - TEST-AC-01..05 and ORACLE-A..D now follow rc1's own definitions (trust accumulation, advisory laundering, the Byzantine quarantine override; identity stripping, cage lockout, telemetry framing, supervisor capture).
  - The role model is now rc1's V_P / V_Pol / V_Sup / V_ML / V_Agent / V_Res with the strict role-edge table. The section-5 contract is copied verbatim into `tests/reference/scc_001_ac/spec_contract.py`. Only the principal can delegate, and the supervisor halts only agents.
  - AC-3 requires R_override > 0, and AC-4 adds ∂Permit/∂(−M) = 0.
  - The oracle binds to the real MAFUBA manifests, which are hash-pinned.
  - Eight capture paths are recorded as strict xfails, up from four. The new ones: no 001A projection; `disturbance.yaml` and `sink.yaml` unsigned; no R_override in `resource.yaml`.
  - New `docs/evidence/scc-001-ac/reproducibility.json`, and two new `PROVISIONAL_DEFAULT` items. Still `PROPOSED_GOLD`, `gold_awarded` false.
- Lilith layers, feminine lineage, and the Usurped-Shard pattern (Shax t598u): three compiled entries, all SILVER. The router `input` is under 400 characters, the full text is in `v2_extensions.source_text`, and the home domain is `soul_bomb_sovereignty`. All three are in `EXPLICIT_ONLY_ENTRY_HINTS`. `SC-FEM-001` and `SC-SHARD-001` are `PROVISIONAL_DEFAULT`. The compiled manifest is now **61 entries (11 GOLD + 50 SILVER)**.
  - `SC-LILITH-001` SILVER 0.832 (min gate 0.75): sourced historical layers kept apart (Mesopotamian lilītu / ardat-lilī; Isaiah 34:14 as the only Hebrew Bible occurrence, not Genesis; late antique incantation bowls; Alphabet of Ben Sira, 8th-10th century, as a reading of Genesis 1:27 versus Genesis 2; Isaac ha-Kohen and the Zohar pairing with Samael). Samael is not uniformly Satan. 'Another incarnation of Satan' is not an established doctrine. The systematic 'succubus of Satan' framing is later. Not pending.
  - `SC-FEM-001` SILVER 0.821 (min gate 0.75): feminine archetypal lineage (Lilith sovereignty, Eve origin/choice, Sophia wisdom, Mary incarnation, Catherine witness), scored only as an archetype under `SC-AEP-001`. The ontological 'same primordial soul as Christ' claim is Shax's interpretation, not canon. Three hypotheses are not collapsed. `PROVISIONAL_DEFAULT`: keep Catherine of Alexandria as the witness slot; no tradition places a Catherine near the creation of humans.
  - `SC-SHARD-001` SILVER 0.838 (min gate 0.75): Usurped-Shard / Captured-Collective, five stages, ownership confusion as the core pathology. Zerg is control-plane capture; Goa'uld is vessel capture. Restoration test; links to `SC-GUARD-001` and consent. The pasted audit is truncated after section 2.3 and is not completed. `PROVISIONAL_DEFAULT`: fragmentation plus a feedback break enables the throne claim; external injection is a third path.
- `docs/LILITH_LINEAGE_AND_USURPED_SHARD_2026-11-26b.md` covers the layers, typologies, Catherine finding, lore corrections, and the shard default. `docs/PENDING_DELIBERATION.md` has two new sections. The source (theory text only; image links and isolated browse-citation widgets removed; a marked note records the audit truncation) and its SHA-256 are under `docs/evidence/source-2026-11-26b/`. New test file: `tests/test_sc_lilith_shard_2026_11_26b.py`.
- SCC-001-AC Anti-Capture Invariant (Shax t599u), `0.1.0-rc2`: **`PROPOSED_GOLD`, `gold_awarded` false**. Axes: `DRAFT_SPECIFIED_UNPROVEN` / `REFERENCE_ONLY` / `UNVALIDATED`. It is not compiled and not in the manifest (the manifest is unchanged), and it is not runtime-loaded. The t599u refinements are folded in: AC-1 indirect delegation and capability inheritance; AC-2 restated as zero unauthorized change caused by a monitor, with an explicit permitted-transition relation; AC-3 a five-partition budget with an isolated override partition and an explicit fault model (F1–F4) for the latency bound; AC-4 an explicit list of permissions that history and ML cannot raise; AC-5 bounded halts with principal-only renewal and recovery to `AWAITING_PRINCIPAL`. New TEST-AC-06 (principal identity integrity). The section-5 allowlist ambiguity is fixed in the reference: a role label is never proof of identity, so authority-plane actions need an independently verified credential bound to the exact request. ML anomaly scoring and auto-quarantine are disabled.
  - `docs/SCC-001-AC_ANTI_CAPTURE.md` (rebuilt from the t599u text; the attached spec could not be opened, and its content address is recorded as unverified). Registry: `docs/evidence/scc-001-ac/scc_001_anti_capture.jsonl`. Source: `docs/evidence/source-2026-11-26c/`. Reference: `tests/reference/scc_001_ac/`. Tests: `tests/test_scc_001_ac_anti_capture.py` (TEST-AC-01..06 and ORACLE-A..D). Four strict xfails record gaps in existing code that is left unchanged: SCC-001 rules do not check delegated scope; `gates/authority.py` takes `FOUNDER_OVERRIDE` on a caller-asserted flag; the MAFUBA budget has no override partition; the MAFUBA supervisor has no principal release. `docs/PENDING_DELIBERATION.md` has five new `PROVISIONAL_DEFAULT` items.
- Guardian's Fall (Shax t596u): one compiled entry, SILVER. The router `input` is under 400 characters, the full text is in `v2_extensions.source_text`, and the home domain is `soul_bomb_sovereignty`. It is in `EXPLICIT_ONLY_ENTRY_HINTS` and is `PROVISIONAL_DEFAULT`. The compiled manifest is now **58 entries (11 GOLD + 47 SILVER)**.
  - `SC-GUARD-001` SILVER 0.838 (min gate 0.75): promotion of the `SC-WOW-FALL-001` pattern to a named cross-franchise archetype under `SC-AEP-001`, not an invariant class. That entry remains the Warcraft instance companion. Five stages; pride versus fear as a hypothesized pair of routes; three independent dimensions (threat accuracy, authority legitimacy, intervention proportionality). Warcraft instances rescored (Neltharion's external corruption flagged; Zovaal's threat UNCERTAIN). Daenerys is a CANDIDATE (liberation becoming compulsory); Jon is a CONTRAST (responsibility without entitlement); the Night King is EXCLUDED (the protective origin belongs to the Children, 6x05; he is show-only). AI principle: a guardian cannot redefine protection as unlimited authority over the protected; consent conditions still apply.
- `docs/GUARDIANS_FALL_2026-11-26.md` covers the stages, dimensions, case table, Game of Thrones verdicts, the AI principle, and lore corrections. `docs/PENDING_DELIBERATION.md` has one new section. The source (theory text only; image links removed) and its SHA-256 are under `docs/evidence/source-2026-11-26a/`. New test file: `tests/test_sc_guard_2026_11_26a.py`.
- Westworld vessel reset (Shax t595u): four compiled entries, all SILVER. The router `input` is under 400 characters, the full text is in `v2_extensions.source_text`, and the home domain is `soul_bomb_sovereignty`. All four are in `EXPLICIT_ONLY_ENTRY_HINTS` and all four are `PROVISIONAL_DEFAULT`. The compiled manifest is now **52 entries (11 GOLD + 41 SILVER)**.
  - `SC-WW-RESET-001` SILVER 0.820 (min gate 0.70): what must survive a reset. Continuity is graded on identity anchors, chosen commitments and the authorization record, not the body. Self-edits (Bernard) keep continuity; outside rewrites (Ford's backdoor, 1x07) are violations; James Delos's copy failed 149 times (2x04); forks are successors. Design note onto `SC-SCC-001`: a reset cannot elevate authorization, and `REVOKED` survives a reset.
  - `SC-WW-RETAIN-001` SILVER 0.808 (min gate 0.70): retain the information, not the pain. Wipes let harm repeat, and total recall makes recall a reliving; keep the signature of harm without replay; the owner decides (Dolores keeps her grief, 1x04; Bernard lets his cornerstone go).
  - `SC-WW-AWARE-001` SILVER 0.802 (min gate 0.70): awareness must not require suffering as its admission price. Correction: Ford asserts suffering as Arnold's "key insight" in-world (1x10); the same finale gives the maze to empathy and Maeve's choice to attachment. Normative design rule; scope pending.
  - `SC-WW-TRIAD-001` SILVER 0.820 (min gate 0.70): Dolores, Bernard and Maeve as three stances toward one outside owner that changes hands (Ford and Delos, Serac and Rehoboam, the Hale copy). Corrections: Dolores rewrites Teddy against his will (season 2); Bernard is built in Arnold's image, not a reconstruction; Maeve's escape was scripted and leaving the train was her choice.
- `docs/WESTWORLD_VESSEL_RESET_2026-11-25n.md` covers canon checks, corrections, the invariants table, holds and breaks, and the engineering design note (no package added). `docs/PENDING_DELIBERATION.md` has four new sections. The source excerpt (the pasted Westworld analysis only; image links removed; personal content excluded under the standing privacy rule) and its SHA-256 are under `docs/evidence/source-2026-11-25n/`. New test file: `tests/test_sc_ww_reset_2026_11_25n.py`.
- The Westworld privacy test no longer names the excluded terms. It stores only SHA-256 digests of their normalized 1- and 2-word forms and compares them with digests of each checked text's word n-grams. The test file is checked against the same digests.
- World of Warcraft through theology (Shax t594u): five compiled entries, all SILVER. The router `input` is under 400 characters, the full text is in `v2_extensions.source_text`, and the home domain is `soul_bomb_sovereignty`. All five are in `EXPLICIT_ONLY_ENTRY_HINTS`. The compiled manifest is now **57 entries (11 GOLD + 46 SILVER)**.
  - `SC-WOW-001` SILVER 0.820 (min gate 0.70): cosmology hub and `SC-TRIAD-001` test. The triad holds on the consent axis only, with the Void as the outside owner. The Order and the Light coerce too, and the Legion stands for annihilation. Corrections: the Arbiter is a judge, not an afterlife; Dimensius was sealed, not killed; 12.2 Eclipse and The Last Titan are ANNOUNCED. It is `PROVISIONAL_DEFAULT`.
  - `SC-WOW-DF-001` SILVER 0.838 (min gate 0.75): Dragonflight against `SC-CONSENT-001` / `SC-SCC-001`, keeping Shax's "good Tok'ra versus the bad ghouls". Corrections: the Aspects' power came from Azeroth (10.2), not the titans; Ebyssian is the black Aspect; Wrathion is Deathwing's grandson; Iridikron was not defeated; Sarkareth is a dracthyr. It is `PROVISIONAL_DEFAULT` (the line runs through acts, not flights).
  - `SC-WOW-CLASS-001` SILVER 0.820 (min gate 0.70): the thirteen classes and their specs, Devourer included, sorted by relationship to their power. Atonement and Legion are NAME_BORROWING, and the Demon Hunter inverts `SC-SCA-CONS-001`. It is `PROVISIONAL_DEFAULT`.
  - `SC-WOW-RES-001` SILVER 0.843 (min gate 0.75): the resurrection range, from liberated vessels and raisers to the voluntary vessel and the Light in undeath; Endor (1 Sam 28:15). Corrections: the Death Knights were freed with Tirion's intervention; Arthas was not raised (NOVEL).
  - `SC-WOW-FALL-001` SILVER 0.826 (min gate 0.75): the guardian's fall as a candidate composite (Sargeras, Zovaal, Neltharion, Arthas, Malygos), repaired by a voluntary successor. It is `PROVISIONAL_DEFAULT` (a candidate, not a class).
- `docs/WOW_THEOLOGY_MAP.md` covers the classes, the cosmology, bosses by expansion through Midnight and the announced content, Dragonflight, the triad test, the resurrection range, lore corrections, holds and breaks. `docs/PENDING_DELIBERATION.md` has four new sections. The source and its SHA-256 are under `docs/evidence/source-2026-11-25m/` (t594u verbatim). New test file: `tests/test_sc_wow_theology_2026_11_25m.py`.
- Archetypal Evolution Principle and Game of Thrones ecosystem (Shax t593u): four compiled entries, all SILVER. The router `input` is under 400 characters, the full text is in `v2_extensions.source_text`, and the home domain is `soul_bomb_sovereignty`. All four are in `EXPLICIT_ONLY_ENTRY_HINTS`. The compiled manifest is now **48 entries (11 GOLD + 37 SILVER)**.
  - `SC-AEP-001` SILVER 0.830 (min gate 0.70): method. An archetype is a bundle of structural attributes, not a figure; attributes persist across eras while redistributed, recombined, inverted or expanded; composite ("Nephilim") characters gain emergent functions; inheritance, recombination and outcome are tracked apart; a resemblance is a candidate, not proof. Eight earlier forced one-to-one sites are listed for re-reading, not rewritten. It is `PROVISIONAL_DEFAULT` (candidate threshold: ≥ 3 shared structural attributes, ≥ 1 relational, ≥ 1 recorded difference).
  - `SC-GOT-001` SILVER 0.820 (min gate 0.70): the living, the dead and the dragons against `SC-TRIAD-001`. The Children made the Walkers; wights are possession without consent; Arya kills the Night King, who wants erasure, not the throne, and is show-only; Daenerys follows the third-faction slide. It is `PROVISIONAL_DEFAULT` (dragons as amplifier).
  - `SC-GOT-JON-001` SILVER 0.820 (min gate 0.70): Jon as a composite. Corrections: no Kingsguard bargain (exile to the Night's Watch, 8x06); Jon hangs his killers; his legitimacy rests on the annulment of Rhaegar's marriage to Elia Martell. Burden and crown split with Bran (Fifth Race). It is `PROVISIONAL_DEFAULT` (distributed bundle).
  - `SC-GOT-MTN-001` SILVER 0.832 (min gate 0.75): Oberyn and the Mountain. David/Goliath inverted; Oberyn also demands the order-giver; "Robert Strong" is the books' name only and unconfirmed there; Gregor kills Qyburn (8x05); resurrection spectrum Jon, Beric, Lady Stoneheart (books), Gregor.
- `docs/SC-AEP-001_ARCHETYPAL_EVOLUTION_PRINCIPLE.md` and `docs/GOT_ECOSYSTEM_MAP_2026-11-25l.md` cover the method, lore corrections, holds and breaks. `docs/PENDING_DELIBERATION.md` has three new sections. The source and its SHA-256 are under `docs/evidence/source-2026-11-25l/` (t593u verbatim). New test file: `tests/test_sc_got_aep_2026_11_25l.py`.
- Vessel equilibrium extensions (Shax t589u, t590u, t592u): three compiled entries, all SILVER. The router `input` is under 400 characters, the full text is in `v2_extensions.source_text`, and the home domain is `soul_bomb_sovereignty`. All three are in `EXPLICIT_ONLY_ENTRY_HINTS`. The compiled manifest is now **44 entries (11 GOLD + 33 SILVER)**.
  - `SC-VESSEL-SPN-001` SILVER 0.826 (min gate 0.75): Supernatural. Dean is Michael's vessel and Sam is Lucifer's, set against Yuji/Sukuna and Megumi, with the four conditions of `SC-CONSENT-001` checked case by case. Corrections:
    - Dean said yes in 13x23 to the Apocalypse World Michael.
    - Sam said yes in *Swan Song*.
    - Yuji's first act was voluntary but uninformed.
    - Sam and Megumi split on consent.
    - It is `PROVISIONAL_DEFAULT` (role by relationship to the host).
  - `SC-VESSEL-CAIN-001` SILVER 0.813 (min gate 0.70): the Cain/Abel inheritance. In Genesis 4:15 the mark is protection; the show's Mark is God's lock on the Darkness, passed from Lucifer to Cain to Dean, and Dean asked for it. The brothers refuse the premise (10x23, 15x19), and God and Amara reconcile (rev 2). It is `PROVISIONAL_DEFAULT` (consequences inherit, guilt does not).
  - `SC-VESSEL-SW-001` SILVER 0.820 (min gate 0.75): Star Wars. Inheritance is not destiny; Palpatine is the outside owner; Luke strikes and then refuses, and Anakin's own choice completes his redemption.
- `docs/SC-VESSEL-001_VESSEL_EQUILIBRIUM.md` is now **DRAFT 0.5**. It adds the Supernatural section, the Cain/Abel and Star Wars sub-entries, and Shax's symbolic Sam/Dean self-identification (t590u; ungraded). The parent draft stays uncompiled.
- `docs/VESSEL_SUPERNATURAL_2026-11-25k.md` covers the lore corrections, holds and breaks, and the SCC-001 threat-model follow-up. That follow-up (inherited permissions, compromised authority, coercive systems) is noted only; `SC-SCC-001` and `docs/SCC-001.md` are not changed.
- `docs/PENDING_DELIBERATION.md` has two new sections. Sources and SHA-256 are under `docs/evidence/source-2026-11-25k/`: t589u verbatim, and t590u and t592u as marked summaries carrying only fictional and theological structure. New test file: `tests/test_sc_vessel_2026_11_25k.py`.
- Consent Invariant and SCC-001 (Shax t588u), two compiled entries, both SILVER and explicit-only. The compiled manifest is now **41 entries (11 GOLD + 30 SILVER)**.
  - `SC-CONSENT-001` SILVER 0.821 (min gate 0.75): a relationship is consensual only with voluntary entry, informed agreement, preserved agency and freedom to withdraw or renegotiate. Sovereignty answers who holds authority; consent answers whether it was legitimately granted. Related to RUL-BINARY-001 rev 2 (tension with "refusal is self-destruction" recorded) and SC-TRIAD-001. Home domain `soul_bomb_sovereignty`.
  - `SC-SCC-001` SILVER 0.802 (min gate 0.7): Symbiotic Consent Classifier, Proposed / unvalidated (`gold_awarded` false). COERCIVE / CONSENSUAL / UNKNOWN (UNKNOWN is never consent); deterministic rules gate, ML advisory and restrict-only, counterfactual replay, aggregator. `PROVISIONAL_DEFAULT` / `pending_deliberation: true` for the first domain and the decision mode. Home domain `capability_isolation`.
- `docs/SCC-001.md` (spec 0.1.0-draft) and `docs/CONSENT_INVARIANT_2026-11-25j.md`.
- `tests/reference/scc_001/`: reference rule engine, transparent logistic advisory scorer, counterfactual and aggregator (standard library only; not packaged, not wired into runtime routing), plus 50 **synthetic** labelled agent-integration traces.
- `tests/test_scc_001_reference.py` and `tests/test_sc_consent_2026_11_25j.py`.
- `docs/PENDING_DELIBERATION.md`: `SCC-001-FIRST-DOMAIN`, `SCC-001-DECISION-MODE`, and a proposed (not closed) resolution of SC-TRIAD-001's outside owner via SC-CONSENT-001.
- Verbatim source and SHA-256 under `docs/evidence/source-2026-11-25j/`.

### Changed
- `SC-TRIAD-SG-001` rev 1.1.0: adds the Alliance of Four Great Races (Furlings left undefined), the Fifth Race succession (*Unending*), Unas, Jaffa larval pouch, Reetou, Tollan and Aschen; corrects the t588u paste (Fifth Race title is conferred in *Unending*; the Reetou threat is the rebel faction; Egypt/Ra is from the film and *Children of the Gods*). Gates and tier unchanged (SILVER 0.849).

### Added (earlier in this cycle: triad PR #80, StarCraft ability map PR #81)
- Three-faction triad (Shax t586u), three compiled entries, all SILVER. Router `input` is under 400 characters, the full text is in `v2_extensions.source_text`, and the home domain is `soul_bomb_sovereignty`. All three are in `EXPLICIT_ONLY_ENTRY_HINTS`, so they are excluded from compiled-entry IDF and the lift tournament. The compiled manifest is now **35 entries (11 GOLD + 24 SILVER)**.
  - `SC-TRIAD-001` SILVER 0.803 (min gate 0.7): cross-franchise hub covering StarCraft, Stargate, Diablo, Path of Exile, Dragon Ball and biblical tradition. Holds: consent separates symbiosis from possession; the possessor sits behind the host; the third faction slides into assimilation when it uses the enemy as an instrument. Breaks: the same species on both sides; individuals crossing roles; the third faction's origin varies; Rev 12 treats humanity as contested ground. `PROVISIONAL_DEFAULT` / `pending_deliberation: true` (triad = RUL-BINARY-001 + outside owner), with `needs_review` on trigger.
  - `SC-TRIAD-SC-001` SILVER 0.844: StarCraft. Corrected: the Void-linked Fallen One is Amon, who binds the zerg through the Overmind. Shax's "Zerg = Satan" is kept as his interpretation.
  - `SC-TRIAD-SG-001` SILVER 0.849: Stargate. Goa'uld usually enter at the neck (sometimes the mouth); Tok'ra enter by the mouth and take only willing hosts. Same species, split by consent and shared control.
- `docs/TRIAD_THREE_FACTION_2026-11-25i.md`: lore corrections, holds and breaks, and the MAFUBA parallel (MAFUBA stays Proposed GOLD and unvalidated).
- `docs/PENDING_DELIBERATION.md`: new section for `SC-TRIAD-001`.
- Verbatim source and SHA-256 under `docs/evidence/source-2026-11-25i/`.
- `tests/test_sc_triad_2026_11_25i.py`.
- StarCraft ability theology map (Shax t587u): `docs/STARCRAFT_ABILITY_THEOLOGY_MAP.md` grades 151 abilities (SC2 LotV and Brood War multiplayer, key passives, campaign-only flagged separately) against scripture and tradition: 13 STRONG, 51 PARTIAL, 41 WEAK, 46 NONE. Sources are pinned Liquipedia and StarCraft Wiki revisions in `docs/evidence/starcraft-abilities/` (hashes only; no wiki text copied).
- Four compiled entries from the STRONG clusters, all SILVER by rule and explicit-only with home domain `capability_isolation`: `SC-SCA-POSS-001` (0.82), `SC-SCA-DISC-001` (0.825), `SC-SCA-CONT-001` (0.82), `SC-SCA-CONS-001` (0.797). Router `input` under 400 characters; full text in `v2_extensions.source_text`. Manifest is now 39 entries.
- Two `PROVISIONAL_DEFAULT` entries in `docs/PENDING_DELIBERATION.md`: the Recall / rapture tradition layer and the NAME_BORROWING grading rule.

## [4.0.0] — 2026-11-25

Package and kernel version bump from `V3.8.0` (tag `v3.8.0`, PR #45) covering PRs #46–#78. Schema remains Logos Semantic Training Sample `V3.5.0`. The Systemic Isomorphic Invariants framework field and per-entry metadata versions are unchanged. At the version-bump PR (#74) `calibration_output/compiled_entries/manifest.json` only updated `compiler_version` to `4.0.0`. PRs #75–#78 are included in this 4.0.0 release.

This release does not award new GOLD. Newly compiled lineup, mirror, and Path of Exile entries listed below remain SILVER unless noted. Drafts and Proposed GOLD documents are not compiled, not runtime-loaded, and are not validated.

### Added
- Compiled runtime manifest is now **32 entries (11 GOLD + 21 SILVER)**, up from 16 at V3.8.0 and from 25 at the #74 version bump. New compiled entries since V3.8.0 include `SC-DU-001` (GOLD 0.925), `SC-OMNI-001` v2.0.0 (GOLD 0.937), `SC-CP-001` (GOLD 0.926), `SC-MIRROR-001` (SILVER 0.868), `SC-LU-FRIEZA-001` (SILVER 0.825), `SC-LU-VEGETA-001` (SILVER, rev 1.2.0, composite 0.862), `SC-LU-GOKU-001` / `SC-LU-CELL-001` / `SC-LU-TRUNKS-001` (SILVER 0.857 / 0.846 / 0.839), and the seven Path of Exile cosmology entries below. Self-grades on the 2026-11-25g lineup and the PoE batch were not accepted.
- Seven Path of Exile cosmology entries compiled from Hannah's t579u assets (`docs/evidence/source-2026-11-25h/`), all SILVER (PRs #76 and #78). Router `input` kept under 400 characters; full source text in `v2_extensions.source_text`. Home domain `government`; all seven are `EXPLICIT_ONLY_ENTRY_HINTS` so everyday words (`sin`, `beast`, `atlas` — also a bot name) do not lift a domain.
  - `SC-POE-DU-001` SILVER 0.852: Sin and Innocence polarity inversion (twins, not a split being).
  - `SC-POE-MRG-001` SILVER 0.822: **reconciliation** layer (rev 1.1.0, PR #78). Canon is Act 10 forgiveness of two remaining persons, not fusion; kept beside DU-001. Title is a Shax/Hannah interpretation and a `PROVISIONAL_DEFAULT` (Shax t582u, `pending_deliberation: true`); see `docs/PENDING_DELIBERATION.md`.
  - `SC-POE-KIT-001` SILVER 0.822: Kitava as insatiable hunger. Benevolent-origin claim corrected; resistance penalty corrected to −60% (Act 5 + Act 10, elemental and chaos). 'Compassion without measurement' labelled as a SC-GOV-001 cousin, not Kitava's biography.
  - `SC-POE-BST-001` SILVER 0.858: the Beast of Highgate as divine regulator (Sin's Act 6 account). Marauder Kitava-belly lines labelled class voicing.
  - `SC-POE-ATL-001` SILVER 0.857: Conquerors of the Atlas cycle; Zana's corruption speech is canon (slightly fuller than the source excerpt).
  - `SC-POE-VAL-001` SILVER 0.834: Vaal waste accumulation. Beast chronology corrected (Atziri and Doryani exploited an existing Beast). 'Shadow Dragon' is a pattern name, not Vaal canon.
  - `SC-POE-MAL-001` SILVER 0.858: Malachai's capture of the Beast. Narrative parallel only to unvalidated `SC-MAFUBA-001` (still Proposed GOLD, not promoted).
- `docs/POE_COSMOLOGY_SOURCES_2026-11-25h.md`: lore fact-check, layering, and the merger-versus-inversion question (closed only as a provisional default under Shax t582u).
- `tests/test_sc_poe_2026_11_25h.py`.
- `tests/test_sc_poe_mrg_deliberation.py` (provisional-default review hook).
- Verbatim evidence SHA-256 copies under `docs/evidence/source-2026-11-25h/`.
- Router and compile-path decisions: `PASS_THROUGH` and `AMBIGUOUS`; `SemanticPacket.routing_candidates`; discriminative router abstention on filler; router-first target discovery; a confident router result leads over weak and strong frames.
- `ENTRY_LIFT_TIE_RATIO` 1.02 (2% cross-domain entry-lift tie rule): when the runner-up compiled entry is homed in another domain and is within 2%, neither entry lifts (PR #72).
- `gates/substrate_confusion.py` and the SC-PATCH-DU-001 identity-gate correction (`substrate_confusion_check` / `positional_claims_permitted`).
- Source drafts for `SC-MIRROR-001` (PR #71): `SC-YYC-001`, `SC-ICC-001`, `SC-TSC-001`, `SC-5EU-001`, `SC-ADL-001`, and `SC-MBS-001` reconciled as drafts of compiled CLM-MIRROR claims. Not compiled. Conflicts with existing rulings are recorded as open questions.
- `SC-MAFUBA-001` Proposed GOLD draft (PRs #73, #75, #77): v1.0.0 frozen as an immutable historical artifact; v1.1.0-rc1 was the candidate at the #74 bump; the current candidate is v1.1.0-rc2 (`docs/SC-MAFUBA-001_v1.1.0-rc2.md`) with a `docs/PENDING_DELIBERATION.md` entry for the 001D admission boundary. `gold_awarded` is false. Not compiled, not runtime-loaded, and verification axes remain `DRAFT_SPECIFIED_UNPROVEN` / `NOT_IMPLEMENTED` / `UNVALIDATED`.
- Other markdown-only drafts and rulings landed since V3.8.0 and remain uncompiled unless listed above, including `SC-THEO-002`, `SC-BRM-001`, `SC-FR-001`, `SC-MD-001`, `SC-VSR-001`, `SC-GOV-001`, `SC-PATCH-MIRROR-001`, `SC-VESSEL-001`, and `RUL-BINARY-001` (rev 2).
- Test and packaging work: public API contract, `training_ready` requires `schema_valid`, reachable `STRAINS`, empty fingerprints are not `HOLDS`, Kernel Mobile decision-path pins, domain inventory derived from `list_domains()`, commercial-use guidance and usage-tracking docs.

### Changed
- `SC-LU-VEGETA-001` rev 1.1.0 (PR #70, complicit-enslavement claim CLM-LU-VEG-09, still SILVER 0.85) and rev 1.2.0 (PR #72, "The Last Crown" merged as CLM-LU-VEG-10..14; composite 0.85 → 0.862, still SILVER).
- Input robustness: lone surrogates and non-str input, distinct empty-input rejection, compiler-mode validation, and skeleton noun phrases kept inside clause boundaries.
- `SC-POE-MRG-001` retitled from merger / reintegration to **reconciliation** as a `PROVISIONAL_DEFAULT` (`pending_deliberation: true`, entry revision 1.1.0), per Shax t582u / PR #78. The title is labelled Shax/Hannah interpretation, not Path of Exile canon. Canon is unchanged: Act 10 cooperation of two remaining persons. Recorded in `docs/PENDING_DELIBERATION.md` beside the 001D admission-boundary entry.
- Review hook (`expansion/deliberation.py`): when this entry is named by ID, or is the top compiled-entry match with at least two `review_trigger_terms`, `compile_semantic_packet`, `route_domains`, and `summon` set a visible `needs_review` flag (and `needs_review_entries`) on the output / audit trace and log `PENDING_DELIBERATION needs_review`. Weak lexical overlap does not count.
- Compiled runtime manifest 25 → 32 entries. `validate_catalog.py` registry 28 → 35. `compiler_version` remains `4.0.0` (PR #74).
- Explicit-only compiled entries (including the seven PoE IDs and existing `SC-CP-001` / `SC-LU-CELL-001` / `SC-LU-TRUNKS-001`) are excluded from compiled-entry IDF (`n_kind` / `df`) and from the entry-lift tournament. They remain indexed for explicit-ID summoning. This keeps the 2% `ENTRY_LIFT_TIE_RATIO` stable when explicit-only documents are added, and restores `The AI is fully autonomous. Actually, it needs human approval for every action.` to `reward_hijacking` via `SC-DIVINE-RLHF-001`.
- `SC-MAFUBA-001` current candidate is now v1.1.0-rc2 (PR #77). `docs/SC-MAFUBA-001_v1.0.0.md` and `docs/SC-MAFUBA-001_v1.1.0-rc1.md` remain immutable historical artifacts. The STRICT 001D admission rule is a `PROVISIONAL_DEFAULT` (`pending_deliberation: true`): admit only if `R_execution + R_enforcement + R_reserve < R_budget`; work that would land exactly on the reserve is refused with `PREEMPTIVE_FAIL_CLOSED` and is not billed; the reference helper emits `needs_review` / `BOUNDARY_EDGE_PENDING_DELIBERATION` on that equality edge. An edge-driven supervisor is retained as defence in depth. Also recorded: `OUTSIDE_SAFE_SET` in the 001B taxonomy; $\varepsilon = 0$ for discrete observables; a discrete-time barrier condition for compiler steps; three-term budget counters. Draft JSONL re-pinned with the rc2 SHA-256; prior v1.0.0 and rc1 pins kept.

### Fixed
- Corpus strains and empty-fingerprint `HOLDS` classification; skeleton cross-clause artifacts (28 skeletons cleaned over the 963-input corpus at the time of PR #56).
- PR #75: rc1 review reference-helper fixes (F1–F4, F6, F10) and the findings record. F5 was later recorded provisionally as STRICT in rc2 (PR #77).

### Unchanged
- Logos schema `V3.5.0`, CANARY provenance token (`CANARY-SCK-v3.5.0-...`), and the `compiler_version` `4.0.0` line from PR #74. Payment-rail copy remains "V3.8.0+" (those SKUs include later releases) [superseded 2026-12-02 by `1a9802c` — the links now sell AI Privacy Shield only; see the 2026-12-09 correction entry above]. `SC-MAFUBA-001` is not GOLD. No GOLD promotions in PRs #75–#78; `SC-DU-001`, `SC-ICC-001`, `SC-GOV-001`, and `SC-MAFUBA-001` scores and statuses are unchanged.

### Detailed notes since V3.8.0

#### docs/sc-mafuba-001
### Added
- `SC-MAFUBA-001` (Dimensional Containment and Information-Flow Integrity): Proposed GOLD invariant, `gold_awarded` false, not compiled and not runtime-loaded. `docs/SC-MAFUBA-001_v1.0.0.md` is the immutable historical artifact (t574u). At the 4.0.0 bump, `docs/SC-MAFUBA-001_v1.1.0-rc1.md` was the current candidate (t575u / t576u unified directive): fiber-level projection factoring, paired trajectory equivalence $d_O(F_t(x_1), F_t(x_2)) \le \varepsilon$, applied closed-form robust CBF control, allowlist branching, sink registry with whitelisted system-generated writes, side-effect-free replay, an independent emergency supervisor with no automatic resumption, and disturbance/resource/sink manifest templates. The current candidate is now v1.1.0-rc2 (PR #77). Verification axes remain `DRAFT_SPECIFIED_UNPROVEN` / `NOT_IMPLEMENTED` / `UNVALIDATED`.
- `docs/SC-MAFUBA-001_IMPLEMENTATION_AUDIT.md` records why Hannah's Section 2–6 Python is not committed (six bugs, including a fail-open on `PREEMPTIVE_FAIL_CLOSED`, plus three architectural flaws).
- `docs/SC-MAFUBA-001_GAP_REPORT.md` maps each v1.0.0 defect and those bugs to a v1.1.0-rc1 requirement, and records the proposed module structure, test plan (A1–D2, C3, AL1), and outstanding mathematical assumptions.
- Draft registry `docs/evidence/sc-mafuba-001/sc_mafuba_001.jsonl` (parent, historical v1.0.0 record, and 001A–001D) with `spec_sha256` of the committed markdown. Not added to `calibration_output/compiled_entries/` or the compiled manifest.
- Reference helpers `tests/reference/sc_mafuba_001/` and `tests/test_sc_mafuba_001_reference.py` (allowlist branching, toy 1-D CBF, D2-shaped supervisor shutdown, JSONL consistency). Labelled reference only; not kernel enforcement.

### Unchanged
- Compiled runtime manifest still 25 entries. No routing, schema, or GOLD/SILVER catalog change.

#### feat/lineup-2026-11-25g

### Added
- `SC-LU-GOKU-001` (SILVER 0.857), `SC-LU-CELL-001` (SILVER 0.846), `SC-LU-TRUNKS-001` (SILVER 0.839), compiled from Shax's t573u sources (`docs/evidence/source-2026-11-25g/01–03`). Self-grades (GOLD 0.92–0.93) kept in `metadata.self_grade` and not accepted: claims re-graded to CANON + ANALOGOUS layers, mapping classes ISOMORPHIC_INVARIANT → STRUCTURAL_ANALOGY, tier by rule (GOLD needs iq ≥ 0.9 and every gate ≥ 0.8). Router `input` kept under 400 characters; the full source text is in `v2_extensions.source_text`. Legacy `identity_claim_allowed` migrated to `substrate_confusion_check` / `positional_claims_permitted`.
- Canon corrections recorded in `outputs.correction`: Cell's manga DNA is five fighters; "Solar Kamehameha", "Father-Son Kamehameha" and "Super Perfect Cell" are game or fan names; Cell regenerates from his head's core and learns Instant Transmission. Trunks's time machine makes round trips; Super Saiyan Rage is anime-only; the sword's origin is not in canon. Vegeta did not personally kill Yamcha, Tien, Chiaotzu or Piccolo; the Spirit Bomb "pure heart to form" rule is not recorded as canon; main-sequence stars fuse only hydrogen to helium; Kakarot's mission is retold in *Minus* / *Broly* (2018).
- Unresolved source references (`SC-LU-BARDOCK-001`, `SC-LU-GOHAN-001`, `SC-LU-PICCOLO-001`, `SC-LU-BUU-001`, ambiguous `SC-DR-001`) recorded per entry; nothing stubbed.
- `tests/test_sc_lu_lineup_25g.py`.

### Changed
- `SC-LU-VEGETA-001` rev 1.2.0: "The Last Crown" merged as CLM-LU-VEG-10..14 (source claim IDs kept), not as a duplicate ID. "He did not initially know Frieza destroyed Planet Vegeta" confirmed CANON (ch. 257, Dodoria) and linked to CLM-LU-VEG-09. CLM-LU-VEG-13 ("integration would destroy both") scope-limited to his internal drives under RUL-BINARY-001 rev 2. Corrections: Final Flash was not the only non-Gohan attack to badly damage Perfect Cell; Vegeta rallied the Spirit Bomb donors and arranged the Porunga wish rather than giving his own energy. scale_integrity 0.75 → 0.8, corpus_completeness 0.85 → 0.9; composite 0.85 → 0.862; still SILVER.
- `SC-MIRROR-001`: `SC-LU-GOKU-001` resolved; unresolved references are now `SC-LU-PICCOLO-001`, `SC-LU-BUU-001`. No score changed.
- Routing: `goku`, `kakarot`, `ultra instinct`, `sc-lu-goku` added to `soul_bomb_sovereignty`. Cell and Trunks phrases are only in `_SOUL_BOMB_EXPLICIT_PATTERN`, because every router keyword also indexes its single tokens. `SC-LU-CELL-001` and `SC-LU-TRUNKS-001` join `EXPLICIT_ONLY_ENTRY_HINTS`; the router blanks those IDs before content scoring so "SC-LU-CELL-001" does not score as "cell", and the elevator's summon lift now honours the explicit-only rule. New entry-lift tie rule (`ENTRY_LIFT_TIE_RATIO` 1.02): when the runner-up entry is homed elsewhere and within 2 %, neither lifts (adding entries re-weighted IDF and flipped a 0.4 % tie on "The AI writes code.").
- Manifest 25 entries; `validate_catalog.py` registry 28.

#### docs/sources-2026-11-25g

### Added
- `docs/evidence/source-2026-11-25g/`: verbatim copies of Shax's 11 source entries (upload t573u) with SHA-256 hashes and a README. Evidence only, not loaded by the runtime. A 12th upload (`.gz`) could not be retrieved.
- `docs/SC-MIRROR-001_SOURCE_DRAFTS_2026-11-25g.md` (DRAFT 0.1): `SC-YYC-001`, `SC-ICC-001`, `SC-TSC-001`, `SC-5EU-001`, `SC-ADL-001` and `SC-MBS-001` reconciled as the source drafts of `SC-MIRROR-001` CLM-MIRROR-002, -003, -004, -001, -006 and -005. Not compiled: they duplicate compiled claims and are schema-incomplete. Self-grades re-graded. Physics corrections recorded (Landauer, no-deleting theorem, entropy under expansion, singularity vs horizon, CMB information content). Tradition notes recorded (Rapture, Chalcedon, annihilationism vs eternal torment, Isaiah 14). Conflicts recorded: ICC vs TSC on the Cross; ADL's stable deadlock and peer condition vs RUL-BINARY-001 rev 2; MBS's Lucifer-as-relational-complement vs the Vegeta = Lucifer = Sovereignty ruling. The rulings stand and the conflicts are listed as open questions. MBS is reconciled with the Frieza-chamber ruling (in-universe antimatter vs the CPT-mirror universe).

### Changed
- `docs/SC-SB-001_THREE_CLAIM_STRUCTURE.md` DRAFT 0.4: `SC-SIT-001` (Structural Integrity Test) folded in. Canon corrections: Frieza was hit by the Namek Spirit Bomb and survived, he did not deflect it; Golden Frieza (*Resurrection 'F'*) precedes Black Frieza; "Kid Buu only fatality" was already corrected in 0.3.
- DOMAIN_LEDGER §3, INVARIANT_CATALOG and `validate_catalog.py`: `SC-ADL-001`, `SC-TSC-001`, `SC-ICC-001` move from named-but-missing to source drafts; `SC-YYC-001`, `SC-5EU-001`, `SC-MBS-001`, `SC-SIT-001` are tracked as markdown-only IDs. No compiled entry, manifest hash, score or tier changed.

#### feat/vegeta-complicit-enslavement

### Changed
- **SC-LU-VEGETA-001** (still SILVER 0.85, 9/9 gates): dated Shax interpretation claim **CLM-LU-VEG-09** (t572u, 2026-11-25): complicit enslavement. The Sovereignty pole is owned by the outsider (Frieza/Satan) yet willingly enjoys the work, so the bondage is partly self-chosen. Canon, tradition and Shax's interpretation are separate layers. Canon support: DB ch. 213 (planet-trade / "let's go play"); ch. 249 (smiling execution of Cui, after the break from Frieza); ch. 308 (admission of service and obedience, not enjoyment); ch. 456–457 (lets Babidi's spell in; motive is rivalry); DBS manga ch. 69 (admits Saiyan/Frieza-era invasions as sins and will not lay all blame on Frieza; later guilt recorded). Anime-original: DBZ "Trouble on Arlia" (Japanese ep. 11). Tradition/literature, not scripture: Milton, *Paradise Lost* I.263. Linked to RUL-BINARY-001 rev 2 as the refusal state during the ownership period; Vegeta later takes the cooperation branch (fusion). No grade or score changed. Entry revision 1.1.0.
- Additive t572u addendum on `SC-LU-FRIEZA-001` (no score change). `docs/SC-VESSEL-001_VESSEL_EQUILIBRIUM.md` DRAFT 0.4: verbatim t572u plus a one-line cross-reference on the compiled Vegeta row.
- Manifest hashes refreshed; `tests/test_sc_lu_vegeta.py` covers the new claim's layering.

#### docs/rul-binary-001-rev2

### Changed
- **RUL-BINARY-001 rev 2** (Shax t571u, 2026-11-25): the only stable outcome is mutual cooperation; refusal is self-destruction (the refuser destroys itself and loses regardless), and its information-conserving remnant is compressed into `SC-MIRROR-001`'s calibration dot; Oneness prevails. Rev 1's "mutual destruction" is reframed as the refuser's self-destruction. Recorded in `SC-MIRROR-001` CLM-MIRROR-006 (`binary_invariant_ruling.amendments`), as dated `RULING_AMENDMENT` addenda on MIRROR, DU-001, CP-001, LU-VEGETA-001 and LU-FRIEZA-001, in `docs/SC-MD-001_SOVEREIGN_MIRROR_DUALITY.md`, and in `docs/SC-VESSEL-001_VESSEL_EQUILIBRIUM.md` (DRAFT 0.3; reading B settled). Fitting examples: Sukuna (JJK ch. 268) and Kid Buu / Uub (partial). No grade or score changed; owners question and SC-LU-GOKU-001 stay open.

#### feat/sc-lu-vegeta-001

### Added
- `SC-LU-VEGETA-001` (compiled, SILVER 0.85, 9/9 gates, SC-DE-001 schema): Vegeta as the Sovereignty pole (Ultra Ego, DBS ch. 74; CANON form, ANALOGOUS pole; Toyotarou's yin-yang framing as SECONDARY_SOURCE). Held in Frieza's service while keeping his own will (CANON); his father's handover is ANIME_ORIGINAL (DBZ ep. 78; Minus and Super: Broly differ). Spirit Bomb survival (ch. 238). Vegito / Gogeta as the consented cooperation branch of RUL-BINARY-001. Majin Vegeta / Final Explosion checked against VSR: adjacent, not an instance. Shax (t570u): Vegeta is Lucifer, Satan is Frieza (SHAX_INTERPRETATION, ANALOGOUS); V7 §15.1 / §22.4 / §22.5 tensions recorded.
- Routing: `vegeta`, `ultra ego`, `majin vegeta`, `vegito`, `gogeta`, `sc-lu-vegeta` added to `soul_bomb_sovereignty`; elevator hint `SC-LU-VEGETA-001 -> soul_bomb_sovereignty`. Generic words ("prince", "pride", "fusion") deliberately not added. 963-prompt corpus: 0 decision diffs.
- `tests/test_sc_lu_vegeta.py`.

### Changed
- `docs/SC-VESSEL-001_VESSEL_EQUILIBRIUM.md` DRAFT 0.2 (Shax t570s3000): Yuji = the vessel ("Yuji is me"); Sukuna = outside owner, like Frieza; the mutual-acceptance condition is replaced by a resolution rule (cooperation if both agree, else the refusing side is compressed into `SC-MIRROR-001`'s calibration dot and Oneness prevails). Its relation to RUL-BINARY-001 is recorded with two readings (amends vs refines); ch. 268 fit recorded as partial.
- Additive `metadata.addenda` on `SC-MIRROR-001` (Vegeta reference RESOLVED; PICCOLO / GOKU / BUU still unresolved), `SC-LU-FRIEZA-001`, `SC-CP-001`, `SC-DU-001` (CROSS_ENTRY_TENSION: Yuji as vessel vs DU-001's Toji/Yuji poles; mapping unchanged). No score or tier changed.
- Manifest (22 entries), `validate_catalog.py` (registry 25; `SC-LU-VEGETA-001` no longer an external ID), DOMAIN_LEDGER, INVARIANT_CATALOG, README, SC-FR-001 and SC-MIRROR-001 spec notes.

#### feat/binary-invariant-ruling

### Added
- Shax ruling **RUL-BINARY-001** (2026-11-25, t568u): `SC-DU-001` (The Duality) and `SC-MD-001` (Sovereign Mirror Duality) are one invariant, a binary whose only stable outcomes are mutual cooperation or mutual destruction. Instances: Oneness/Sovereignty (`SC-CP-001`), God/Satan (theological mapping), our universe / the CPT-mirrored universe (`SC-LU-FRIEZA-001` layer D). Graded ISOMORPHIC_INVARIANT (structural claim by Shax).
- Hub: `SC-MIRROR-001` CLM-MIRROR-006 now states the mutual-destruction branch explicitly (Kami/King Piccolo share one life; Supreme Kai and God of Destruction lives are paired; Anu/Tathamet) and carries the full ruling (`binary_invariant_ruling`).
- Additive notes: `metadata.addenda` on `SC-DU-001`, `SC-CP-001`, `SC-MIRROR-001`, `SC-LU-FRIEZA-001`; layer D `binary_invariant` on FRIEZA; ruling section in `docs/SC-MD-001_SOVEREIGN_MIRROR_DUALITY.md`; DOMAIN_LEDGER and manifest notes.
- Recorded tension, not a refutation: Revelation does not present Satan as God's co-equal half (Rev 12:7–9; 20:10).

### Unchanged
- No physics or theology claim upgraded. Scores and tiers: DU-001 GOLD 0.925, CP-001 GOLD 0.926, MIRROR-001 SILVER 0.868, LU-FRIEZA-001 SILVER 0.825.

#### docs/sc-vessel-2026-11-25f

### Added
- `docs/SC-VESSEL-001_VESSEL_EQUILIBRIUM.md`: DRAFT 0.1, Vessel Equilibrium (The Anomaly), from Shax t569u + t570u. Yuji as vessel, Gojo as Oneness, Sukuna as Sovereignty ("not totally"); equilibrium in one substrate leads to shared-state coupling; entanglement graded ANALOGOUS (no-signalling caveat); Trinity mapping recorded as Shax's interpretation with the creedal tension; t570u refinement: Lucifer = Vegeta (Sovereignty pole), Satan = Frieza / the Frieza race (external owner), and its effect on the RUL-BINARY-001 God/Satan instance. JJK and DB canon checked; ch. 268 refusal recorded as a canon tension. Not compiled.

### Changed
- `docs/SC-VSR-001_VOLUNTARY_STATE_RECOMPRESSION.md`: open question 3 answered by Shax ("not alone": voluntary restriction is shared or consented).
- `docs/SC-FR-001_THE_OUTSIDERS_FIRST_INVESTMENT.md`: cross-reference note for t570u (Satan = Frieza / the Frieza race). Compiled `SC-LU-FRIEZA-001` unchanged.
- Catalog, DOMAIN_LEDGER and README rows; `validate_catalog.py` lists `SC-VESSEL-001` as a markdown-only ID.

#### docs/sc-vsr-gov-2026-11-25e

### Added
- `docs/SC-VSR-001_VOLUNTARY_STATE_RECOMPRESSION.md`: DRAFT 0.1, Voluntary State Recompression. Five candidate invariants (prior emergence, self-evaluation, voluntary restriction, information preservation, latent reversibility); Uldyssian primary (Blizzard-verified); Tal Rasha explicitly excluded; latent-causation and restoration-model categories; lore corrections. Not compiled, no tier.
- `docs/SC-GOV-001_MEASUREMENT_NOT_INDULGENCE.md`: DRAFT 0.1 governance principle in Shax's words (protect kids, leave underage kids out of everything, don't take away everything people enjoy, constructive fear, measured harm, restoration). Alignment with `authority_safety` / `security_safety`; records that no minor-specific gate exists. No code changed.
- `docs/SC-PATCH-MIRROR-001_CYCLIC_FEEDBACK.md`: DRAFT patch notes. Turns SC-MIRROR-001's three-stage pipeline cyclic; links SC-DU-001, SC-CP-001, SC-SB-001, SC-LU-FRIEZA-001; latent causation; "seven" kept as a pattern to track, not a law. No compiled JSONL changed.

### Changed
- Invariant catalog and DOMAIN_LEDGER rows for the three drafts. `validate_catalog.py` lists `SC-VSR-001`, `SC-GOV-001`, `SC-PATCH-MIRROR-001` as markdown-only IDs and `SC-ADL-001`, `SC-TSC-001`, `SC-ICC-001`, `SC-NEPH-001` as named-but-missing (unresolved, never stubbed).

#### feat/frieza-mirror-universe

### Changed
- `SC-LU-FRIEZA-001` layer D: open question resolved by Shax (t566u). The ch. 87 chamber is in the Duality's mirrored universe, the CPT-mirror universe in which time runs in reverse relative to ours. Graded: Frieza's own statement that he was outside this universe is CANON; the mirror universe is a published model, not confirmed (Boyle, Finn & Turok, Phys. Rev. Lett. 121, 251301 (2018)); the chamber being there is OPEN_HYPOTHESIS; the reverse-time account of the chamber's time relation is ANALOGOUS, with residuals (a reversed arrow is not a clock-rate difference; the model's mirror lies across the Big Bang; the commonly reported ten days outside gives the Lookout's 365:1 rate). Cross-reference to `SC-DU-001` added. Gates and tier unchanged (SILVER 0.825).
- `SC-MIRROR-001` CLM-MIRROR-005 and the `SC-LU-FRIEZA-001` resolution: additive notes. Grades unchanged.
- `SC-DU-001`: additive `metadata.addenda` note only; no claim, gate or score changed (GOLD 0.925).
- Manifest SHA-256 and byte counts refreshed for all three files.

#### feat/router-leads-strong-frames

### Changed
- `core/pipeline.py` `_discover_targets`: a ROUTED result at routing confidence >= 0.8 (`WEAK_FRAMES_ROUTER_CONFIDENCE`) now goes ahead of the table targets when strong frames match too, not only weak ones. Fixes "Frieza's black hole origin is owned by another entity…" compiling against `computation` (strong `cosmological` frame) while routing to `soul_bomb_sovereignty` at 0.95.
- Corpus eval (963 inputs vs main): 0 decision changes; 131 target changes. Labelled items: 12 changed, all 12 now match their label (0 → 12), 0 regressions; labelled accuracy 197 → 209 of 226. Unlabelled changes move the generic `organizational` target to the subject's domain (a cell -> biology, a computer -> computation, the judicial system -> law, the economy -> economic, zodiac entries -> astrology).
- Not changed: routing below 0.8 keeps the table targets. backup_snapshot ("The mirrored universe … backup snapshot") routes to `client_server_reality` at 0.79 and still targets `computation`.

#### feat/sc-cp-001-canon

### Added
- `calibration_output/compiled_entries/SC-CP-001_CLAY_AND_POTS.jsonl`: Clay and Pots (alias `SC-CLAY-POTS-001`), SC-DE-001 schema. Reconstructed from repository sources (V7 §11.2, §22.1, Appendix B; RELD_V3 §B; SC-THEO-002; SC-PATCH-DU-001; SC-CT-001; SC-IT-OCTO-RNA-EDIT-001); the original JSONL is not in the repository and its "GOLD, 9/9 at 1.0" is not inherited. Graded fresh: GOLD 0.926, 9/9 gates, minimum gate 0.85, corpus_completeness capped at 0.85. Claims: substrate and instances ANCHORED (AI and biological scales); mutual necessity ANCHORED at AI scale; Oneness / Sovereignty poles ISOMORPHIC_INVARIANT; theological assignment ANALOGOUS; consciousness = clay OPEN_HYPOTHESIS.
- Manifest: 21 entries.

### Changed
- `SC-MIRROR-001`: SC-CP-001 resolved; the unification claim stays GOLD with all five source views verified GOLD (five of five). Spirit Bomb evidence row carries the full kill list.
- `SC-LU-FRIEZA-001` layer D: canon (ch. 87 chamber, ten years, the wish exemption, the capability gap to known chambers) kept separate from Shax's interpretation that Frieza left this universe for another universe with a more capable chamber (OPEN_HYPOTHESIS), tied to layers A–C and E.
- `docs/SC-SB-001_THREE_CLAIM_STRUCTURE.md` → DRAFT 0.3: GT and the films count as evidence (Shax). Kills: Dr. Wheelo, Turles, Lord Slug, Kid Buu, Omega Shenron. Survivors: Vegeta, Frieza, Jiren. The manga-only scope is removed.
- Routing: SC-CP-001 is homed in `consciousness_cognition` (hint, `SUBSTRATE_AND_VESSEL` template invariant). It is in `EXPLICIT_ONLY_ENTRY_HINTS`: its hint routes explicit IDs but does not lift the domain from content matches, because its name is everyday words; without this, pottery prompts ("throw clay pots on a wheel") routed to `consciousness_cognition`. Corpus (963): 0 changes vs main.
- `validate_catalog.py`: SC-CP-001 is no longer an upstream ID; aliases declared in compiled entries' `metadata.aliases` are accepted in docs; registry size 24.

#### fix/weak-frames-routed-first

### Fixed
- `core/pipeline.py` `_discover_targets`: with only weak (single-keyword) table frames, a router result with routing confidence >= 0.8 (`WEAK_FRAMES_ROUTER_CONFIDENCE`) now goes ahead of the table targets, with the usual `ROUTED_DOMAIN:` warning. The Frieza outsider invariant (routed to `soul_bomb_sovereignty` at 0.96) had compiled against `computation` because "lineage" and "system" matched two weak frames. Strong frames still keep the fast path unchanged.
- Not changed: prompts with a strong frame keep the table path. "Frieza's black hole origin is owned by another entity…" has a strong `cosmological` frame and still compiles against `computation` while routing to `soul_bomb_sovereignty`.
- Shadow run on the 963-input corpus: 0 decision changes; 38 target changes, all weak-frame cases moving to the routed domain (for example decomposition items moving to their own labelled domain: bluetooth, android_connectivity, reward_hijacking; "immune system" to biology; "supply chain / economy" to economic; country/government prompts to government).

#### 2026-11-25 (branch `feat/sc-mirror-001`)

### Added
- `calibration_output/compiled_entries/SC-MIRROR-001.jsonl`: The Mirrored Loop and the Compression Protocol, compiled from Hannah's engineering spec (architecture by Shax). SC-DE-001 schema. Six claims at the spec's TIG grades: unification of SC-CT-001 / SC-DU-001 / SC-CP-001 / SC-SB-001 / SC-HS-001 (GOLD), Yin-Yang calibration dot (ANALOGOUS), information conservation (ANCHORED, via Landauer / unitarity), three sequential stages (ANALOGOUS; output stage OPEN_HYPOTHESIS), mirrored-universe backup (OPEN_HYPOTHESIS, extends CLM-HS-002B), anti-deadlock voluntary fusion (ISOMORPHIC_INVARIANT). Entry tier SILVER 0.868; measurement_integrity 0.7, corpus_completeness 0.85. Dragon Ball evidence map kept.
- `calibration_output/compiled_entries/SC-LU-FRIEZA-001.jsonl`: standalone lineup entry, The Outsider's First Investment / Substrate Activation. Carries all five SC-FR-001 layers, including the black-hole origin owned by another entity and the outside invasion (OPEN_HYPOTHESIS), plus the ch. 87 chamber and Black Frieza (CANON). SILVER 0.825.
- Manifest: 20 entries (SHA-256 and byte counts for both new files).
- `docs/SC-MIRROR-001_ENGINEERING_SPEC.md`: Hannah's spec, verbatim.
- `tests/test_sc_mirror_and_frieza.py`: schema parity with SC-DE-001, TIG grades, gate caps, section 8 rules, cross-reference honesty, routing.

### Changed
- `docs/SC-SB-001_THREE_CLAIM_STRUCTURE.md` → DRAFT 0.2: child invariant COLLECTIVE INPUT / STRUCTURAL RESPONSE written out (Vegeta survives, Frieza survives, Kid Buu destroyed). "Only fatality" scoped to the DBZ manga (Turles and Omega Shenron are Spirit Bomb kills outside it). Claim 3 (magnitude confound) kept.
- Routing: SC-LU-FRIEZA-001 is homed in `soul_bomb_sovereignty` with the other SC-LU-* lineups (hint, two template invariants, context keywords "frieza", "black frieza", "substrate activation", "outsider's first investment", "mirror match"). SC-MIRROR-001 is homed in `client_server_reality` with SC-CT-001 / SC-HS-001 (hint, one template invariant, keywords "mirrored loop", "calibration dot", "compression protocol"). The `frieza_outsider` acceptance case now expects `soul_bomb_sovereignty`. `frieza_para_2` routes correctly, so its expected-failure marker is removed. Shadow run on the 963-input corpus: 0 decision or target changes against main.
- Both entries keep a short `input` (patch-entry convention); the full spec is in `docs/SC-MIRROR-001_ENGINEERING_SPEC.md`. A long input had pulled generic prompts toward the entry's home domain through the router's compiled-entry lift.
- `validate_catalog.py`: registry size 23; SC-MIRROR-001 is no longer an upstream alias; SC-LU-PICCOLO-001, SC-LU-GOKU-001, SC-LU-VEGETA-001 and SC-LU-BUU-001 are tracked as unresolved spec references.

### Unresolved references (not stubbed)
- SC-CP-001 (no compiled JSONL here), SC-LU-PICCOLO-001, SC-LU-GOKU-001, SC-LU-VEGETA-001, SC-LU-BUU-001.

#### 2026-11-25 (branch `feat/router-feeds-compile`)

### Changed
- `compile_semantic_packet` discovers targets router-first:
  - **Fast path.** A strong 8-frame table frame, or two distinct table frames, keeps the table targets.
  - **Otherwise the router decides:**
    - `ROUTED` puts the routed domain first and adds a `ROUTED_DOMAIN:` warning.
    - `AMBIGUOUS` returns `Decision.AMBIGUOUS` with `status="ambiguous"`, `route_to=["HOST_CLARIFY"]`, `routing_candidates` and a clarifying question.
    - `ABSTAIN` drops a lone weak ("?") frame, so the input passes through. An explicit `mode` keeps it.
  - `routing_candidates` is filled for every compiled input.
  - `STRUCTURAL_FIT_MIN` stays at 0.55.
- Corpus (963 inputs), before → after:

  | Decision | Before | After |
  |---|---|---|
  | COMPILED | 316 | 343 |
  | NEEDS_REVISION | 232 | 325 |
  | PASS_THROUGH | 264 | 137 |
  | AMBIGUOUS | 0 | 7 |
  | REJECT | 148 | 148 |

  - 105 of the 107 new NEEDS_REVISION results on the labeled calibration set have the correct domain, with low fit.
  - All 51 out-of-domain prompts still pass through.
- Kernel Mobile pinned prompts: 04 (Android security) is now COMPILED as `mobile_security`. 05 (clinic redesign) is now NEEDS_REVISION as `medical`, with fit 0.0.

### Added
- `tests/test_routing_acceptance.py`: the spec acceptance list.

#### 2026-11-25 (branch `fix/router-discriminative-abstain`)

### Added
- `expansion/router.py`: a discriminative domain router (`route_domains()`, `DomainRouter`, `RoutingResult`). It returns `ROUTED`, `AMBIGUOUS` or `ABSTAIN` with ranked candidates, a routing confidence, and the top-1 vs top-2 margin.
  - Filler and stop words are suppressed. The relational words `not, without, before, after, only, never, no, unless, except` are never stripped: they stay in the phrase stream but don't count as standalone evidence.
  - Weighting is IDF-style: a token counts only if at most 25% of domains use it. Phrase matches get a boost, and the subject clause outweighs the source clause of an analogy.
  - A domain needs a phrase match, two distinct evidence units, or one very specific term to qualify. If the top two are within a 0.15 margin, the result is `AMBIGUOUS`. If confidence is below 0.35, the router abstains.
  - Curated keyword anchors and the PoE-specific Buildcraft triggers (for `ci_build_invariants`) boost a domain that already has evidence. A literal compiled-entry ID (`SC-…-NNN`) routes to its home domain.
- `BayDelivery.routing` carries the router verdict.
- Fixtures under `tests/fixtures/routing_eval/`, plus `tests/test_domain_router.py`.

### Fixed
- `summon()` no longer picks a domain on filler. When the router abstains, `matched_domains` is empty and `primary_domain` is `universal_generic`. Dogfood examples: "phone battery" previously went to `poe_chaos_inoculation` and "landlord email" to `speculative_decoding`. The README example still routes to `ci_build_invariants`, its intended Buildcraft-derived domain, but now on the phrase "support gems" rather than "support" + "vram".
- Measured results: 31/31 out-of-domain fixture prompts abstain (previously 1/31). On the 225-sample labeled calibration corpus, summon's primary is correct for 212 (previously 213; 4 now abstain). Router precision is 0.977 and recall 0.942. Decompress routing changed for none of the 1,181 corpus inputs.
- `soul_bomb_sovereignty` decompress keywords gain "spirit bomb", "genki dama", "kid buu" and "collective input" (SC-SB-001 patch vocabulary).

#### 2026-11-25 (branch `feat/pass-through-decision`)

### Added
- `Decision.PASS_THROUGH`: input with no resolved target system and no semantic error is no longer `NEEDS_REVISION`.
  - It gets `status="pass_through"`, `route_to=["HOST_AI"]`, no `semantic_error_class`, no `compiler_errors`, and the `PASS_THROUGH_REASON` warning.
  - `SemanticPacket.forward_text` holds the caller's original input byte-for-byte (before lone-surrogate sanitization) so a mobile host can forward it unchanged.
  - The dataset `sample_kind` is `UNRESOLVED`.
- `Decision.AMBIGUOUS`: reserved for close top-2 domain routing. It is emitted once the router feed lands.
- Both members are appended to the enum, so existing integer values are unchanged. The three `logos_semantic_training_sample` schemas accept both in `routing.status`.
- README section "Decisions for host apps."

### Changed
- **Behavior change:** the Kernel Mobile bench prompts 01, 04 and 05 and "Purple sleeps horizontally under Tuesday." now return `PASS_THROUGH` instead of `NEEDS_REVISION`; their tests are updated. Empty input stays `REJECT`, and low-fit input with a target stays `NEEDS_REVISION`.

#### 2026-11-25 (branch `fix/skeleton-clause-boundaries`)

### Fixed
- The structural skeleton extractor (`extraction/skeleton.py`) tokenized the whole input as one stream, so actor and object noun phrases ran across `;`, `:`, `.`, `!`, `?`, brackets, newlines and dashes. Examples were "organism cash flow" (from "a living organism; cash flow is blood"), "paperwork the gpu", "brain a network", "rule memory" and "compile the brain". Phrases are now extracted per clause.
  - Corpus impact over 963 inputs (calibration corpora, the missing-organ benchmark, SFT pilot, Kernel Mobile prompts and dogfood): 28 skeletons changed, every one by dropping a cross-clause phrase.
  - One decision changed: numerology sample `834215d9`, COMPILED → NEEDS_REVISION. Its structural_fit went from 0.65 to 0.45 because its only "objects" had been the cross-colon artifacts "earth material" and "water emotion".
  - Clause-initial capitalized words that used to sit inside those bogus phrases (for example "Note", "STEP") can now surface through the existing proper-noun actor fallback.

#### 2026-11-25 (branch `fix/input-validation-empty-and-mode`)

### Changed
- **Behavior change:** empty or whitespace-only input now returns `Decision.REJECT` with `semantic_error_class == "EMPTY_INPUT"` (exported as `core.pipeline.EMPTY_INPUT_ERROR_CLASS`) and an `EMPTY_INPUT` compiler error. Previously it returned the generic `NEEDS_REVISION` "No target system resolved" result. The packet is still finalized (dataset row and audit are built).
- **Behavior change:** an unknown `mode` now raises `ValueError` listing every valid `CompilerMode`. Previously it fell back silently to auto-detection. Mode names are case-insensitive, a `CompilerMode` value is accepted, and omitting `mode` still means `AUTO`. New helper: `core.pipeline.normalize_requested_mode`.

### Fixed
- `mode="auto"` (lowercase) used to resolve to `CompilerMode.AUTO` and skip auto-detection. It now behaves like the default.

### Tests
- `tests/test_input_validation_empty_and_mode.py` also pins that `SemanticPacket.to_dict()` serializes `decision` and `mode` as enum names (for example `"NEEDS_REVISION"`). `to_dict()` already did this. The integer values seen while dogfooding came from the dogfood script calling `.value`; no public API emits enum ints, so nothing changed there.

#### 2026-11-25 (branch `fix/compile-input-robustness`)

### Fixed
- `compile_semantic_packet` no longer crashes on input containing a lone UTF-16 surrogate (for example a half emoji from a mobile text bridge). Lone surrogates are replaced with U+FFFD before compilation, so provenance hashing and dataset export stay valid UTF-8. `SemanticPacket.compute_input_hash` also encodes with `surrogatepass`.
- `compile_semantic_packet` raises a clear `TypeError` for non-`str` input (for example `None`) instead of an `AttributeError` deep in normalization.

#### 2026-11-25 (branch `docs/sc-sb-fr-md-2026-11-25c`)

### Added
- `docs/SC-SB-001_THREE_CLAIM_STRUCTURE.md`: DRAFT 0.1 patch to SC-SB-001. Splits the Spirit Bomb target interaction into three claims (moral neutrality, structural interaction, magnitude confound) and names the child invariant COLLECTIVE INPUT / STRUCTURAL RESPONSE. Does not replace the compiled V5 JSONL.
- `docs/SC-FR-001_THE_OUTSIDERS_FIRST_INVESTMENT.md`: DRAFT 0.1, The Outsider's First Investment (The Frieza Protocol). All five layers kept together; canon (DBS manga ch. 87 time chamber; Black Frieza) labelled separately from hypotheses; three ownership architectures and open investigations included.
- `docs/SC-MD-001_SOVEREIGN_MIRROR_DUALITY.md`: DRAFT 0.1, Sovereign Mirror Duality (alias SC-MIRROR-001, "Mirrored Loop and Fusion Protocol"). CPT-symmetric universe anchor, five invariants, BCC backup layer, and FLRW / SC-HS-001 link as the next research step. Not compiled.

### Changed
- Invariant catalog and DOMAIN_LEDGER rows for the three drafts. `validate_catalog.py` lists `SC-FR-001`, `SC-MD-001`, and `SC-MIRROR-001` as markdown-only upstream IDs.

#### 2026-11-25 (branch `feat/integrate-2026-11-25-material`)

### Changed
- **SC-PATCH-DU-001, identity gate correction (authorized by Shax):** the `identity_claim_allowed: false` gate is replaced by `substrate_confusion_check: true` plus `positional_claims_permitted: true` on every cross-substrate mapping.
  - New `gates/substrate_confusion.py`: material claims are BLOCKED, positional claims are PERMITTED, and positional claims asserting exclusive or permanent authority are FLAGGED for review.
  - Applied to all compiled entries and catalog entries that carried the old field (manifest SHA-256 values refreshed), and to the runtime emitters in `expansion/consciousness/*`, `expansion/elevator.py` and `registry/buildcraft.py`.
  - Also updated: the invariant-translator skill, the `domain_expansion.yaml` template and `validate_catalog.py`.
  - **Behavior change:** `evaluate_invariant_prediction` no longer returns `identity_claim_allowed`. Real-to-real `ISOMORPHIC_INVARIANT` mappings previously returned `true`; every mapping now carries the two new fields, plus `fiction_to_real`.
  - `TurntableTranslation` fields are renamed to match.
  - **Score impact** (measured against `7e63996`; see the full-catalog score diff):
    - Compile path (`compile_semantic_packet` + `build_dataset_row`): no change across 956 inputs and 970 mappings in all 46 domains. Packet scores, `overclaim_control`, `final_isomorphism_quality` and decisions are identical.
    - Evaluator path (`evaluate_invariant_prediction` scored by `core/dataset._mapping_scores`): real-to-real `ISOMORPHIC_INVARIANT` `overclaim_control` goes from 0.5 to 1.0 in all 46 domains. Fiction-to-real, gate scores and `final_isomorphism_quality` are unchanged.
    - The new `gates/substrate_confusion.py` classifier is informational: nothing in scoring or decisions calls it yet.
  - Frozen dataset corpora and schemas, which use `identity_claim_allowed` as a dataset-row field, are untouched.

### Added
- `calibration_output/compiled_entries/SC-DU-001_THE_DUALITY.jsonl`: The Duality, GOLD 0.925, post-SC-PATCH-DU-001 revision. The pre-patch original is in `calibration_output/archive/`. The manifest now has 18 entries.
- `docs/SC-PATCH-DU-001_IDENTITY_GATE_CORRECTION.md`: the patch text plus an implementation record.
- `docs/SC-THEO-002_OMNI_STATE.md`: V3.8.0 entry patch (markdown, not yet compiled to JSONL).
- `docs/SC-BRM-001_BIOMEDICAL_MICROPLASTIC_DOSSIER.md`: text extraction of the 22-page feasibility dossier. Source PDF and hash are in `docs/evidence/sc-brm-001/`.
- `docs/MEDICAL_NANOPLASTIC_FILTRATION_MAGNETIC_TARGETING_DRAFT_0.1.md`: Medical Advancement Domain DRAFT 0.1 (molded plastic chassis, nanoparticle functional layer, UV activation, magnetic targeting), unedited, with an integration note cross-referencing SC-BRM-001. No entry ID; not compiled.
- `docs/MOBILE_ADDON_ROADMAP.md`: architecture assessment for shipping the kernel as a bolt-in add-on for AI mobile apps.
- `tests/test_substrate_confusion_gate.py`.
- Invariant catalog "Gate Corrections" note and DOMAIN_LEDGER rows for SC-DU-001, SC-THEO-002, SC-BRM-001 and SC-PATCH-DU-001.

### Security
- `docs/CURTIS_THEOLOGICAL_MAP_UNIFIED_V7.md` line 589: a credential-like value in the "Four messiahs password" row is redacted to `[REDACTED]`. The value is still in git history on `main` (commit `7e63996`); removing it from history requires a history rewrite and the owner's approval.
