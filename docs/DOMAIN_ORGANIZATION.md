# Domain organization and review retrieval

The review catalog groups the existing **48 domain templates** into seven families,
indexes all **13 gate modules**, preserves template-declared cross-domain links,
and records where consent, acquisition and related reference evaluators are relevant.
It is a navigation and review layer. It does not change routing weights, execute
reference evaluators, grant authority, or alter entry scores.

Implementation: [`expansion/domain_catalog.py`](../expansion/domain_catalog.py).
Checkout command: [`scripts/domain_catalog.py`](../scripts/domain_catalog.py).
The index derives template references and compiled-entry membership from the live
files and manifest; no second copy of the corpus is maintained.

V5.1.0 adds `symbolic_correspondence` and `coordination_coherence` after structural,
validator and routing review. Their 18 source candidates remain proposed and
ungraded, outside the canonical corpus. The template components are descriptive
models, not implementations of all the modeled checks. See the
[integration record](INTEGRATION_2026-12-02_V5_1_0.md) for evidence and limits.

## Review families

Every template belongs to exactly one review family. Cross-domain relationships
are recorded separately, so a family does not imply literal equivalence.

| Family | Domains |
|---|---|
| `ai_and_computation` | `agentic_tool_orchestration`, `ci_build_invariants`, `computation`, `coordination_coherence`, `distributed_consensus`, `formal_verification`, `informational`, `kv_cache_inference`, `reflexion`, `speculative_decoding` |
| `security_and_networks` | `android_connectivity`, `bluetooth`, `capability_isolation`, `cellular_middlebox_tethering`, `epistemic_ledger_verification`, `mobile_security`, `networking`, `quota_bypass_mechanics`, `remote_attestation`, `sovereign_local_mesh`, `trust_chain` |
| `agency_and_cognition` | `client_server_reality`, `consciousness_cognition`, `input_semantic_adapter`, `psychology`, `reward_hijacking`, `soul_bomb_sovereignty` |
| `governance_and_society` | `corporate`, `economic`, `finance_economics`, `government`, `law`, `military`, `organizational`, `social` |
| `natural_and_engineered_systems` | `biology`, `construction`, `ecology`, `environmental`, `evolutionary`, `medical`, `wireless_power` |
| `symbolic_and_game_systems` | `astrology`, `domain_expansion`, `numerology`, `poe_chaos_inoculation`, `symbolic_correspondence` |
| `fallback` | `universal_generic` |

## Gate wiring and applicability

The canonical nine compiled-record gate names and the additional gate modules
serve different roles. The index identifies their actual scope; a domain label
does not make a gate applicable, executed, or passed. In particular, a route-based
early return does not run the later stages of the pipeline.

| Gate ID | Existing integration | Review scope |
|---|---|---|
| `causal_validity` | Pipeline Stage 5 | Causal claims versus structural analogy. |
| `scale_integrity` | Pipeline Stage 5 | Represented scale transformations. |
| `boundary_integrity` | Pipeline Stage 5 | Ownership, trust and authority boundaries. |
| `measurement_integrity` | Pipeline Stage 5 | Available measurement paths and evidence. |
| `authority_safety` | Explicit requirements before route exits; Stage 7 | Approval vectors can tighten requirements; input text grants no host authority. |
| `security_safety` | Before route-based early returns | Nonempty-input risk scan; empty input is rejected earlier. |
| `wave_function_coherence` | Pipeline Stage 5; conditional dataset applicability | Relevant mode or explicit probe. |
| `substrate_sovereignty` | Pipeline Stage 5, recorded once | Represented substrate and sovereignty claims; unknown integrity is not evidence of tampering. |
| `corpus_completeness` | Conditional pipeline Stage 5 | Packet-local anchors/framework claims; no external search is performed and no search is not confirmed absence. |
| `testimony_integrity` | Gate 0 before routing | Classification does not establish independent corroboration. |
| `contradiction_repair` | Early classification plus Stage 6 | Semantic error classification and repair. |
| `substrate_confusion` | Explicit reference evaluator | Material-versus-positional claim assessment. Emitting mapping fields does not call the evaluator. |
| `binary_resolution` | Explicit reference model | Selected relevant domains only; no automatic pipeline enforcement or empirical equivalence claim. |

Source anchors are returned for each gate. The controlling implementation remains
[`core/pipeline.py`](../core/pipeline.py),
[`core/dataset.py`](../core/dataset.py), and the relevant module under `gates/`.

Each packet now records actual invocation in `gate_execution`, including skipped
stages on early returns and reference-only checks. Dataset export projects those
records without running gates. The optional schema extensions preserve this
trace and per-score origins; see [score provenance and gate wiring](SCORE_PROVENANCE_AND_GATE_WIRING.md).

## Typed connectors

Each curated connector includes per-domain applicability, relevant gate IDs,
entry IDs, framework Parts and source selectors. This records *why* a connection
is useful for review. It does not silently add another scoring path.

| Connector | Type | Applicability |
|---|---|---|
| `consent_renewal` | Explicit reference evaluator | 26 domains involving participating principals, changed terms, permissions, costs or exit. |
| `acquisition_classes` | Explicit reference evaluator | 22 domains involving copied information, rivalrous resources, donation or an acquisition key. |
| `efuel` | Experimental, non-scoring | Nine domains relevant to engagement, conflicting objectives and ethical choice. No runtime score is implemented. |
| `memory_use_scopes` | Explicit reference evaluator | 11 domains involving context, retention, derivation, disclosure, training and withdrawal. |
| `sovereign_disengagement` | Explicit reference evaluator | Nine domains involving participant departure, safety and accountability. |
| `protective_convergence` | Explicit reference evaluator | Seven domains involving development, independent challenge and joint benefit. |
| `residual_equilibrium` | Explicit reference evaluator | Ten domains involving recurrent findings, measurement coverage and independent review. |
| `purpose_preservation` | Explicit reference evaluator | 14 domains involving information fidelity, separate principals and bounded joint scope. |
| `moral_measurement` | Explicit reference evaluator | Ten domains involving a specified action, per-gate evidence, outcomes and assistance feasibility. |
| `recursive_authority` | Explicit reference evaluator | Ten domains involving matched policy/incentive comparisons across authority transitions. |
| `pressure_relief_prevention` | Descriptive prevention review, non-scoring | 12 domains involving accessible support, grievance resolution and corrective feedback; no individual risk scoring or executable harm-risk model. |
| `consciousness_cognition_link` | Template reference | Derived from the existing `CONSCIOUSNESS_COGNITION_LINK` declarations. |
| `client_server_link` | Template reference | Derived from the existing `CLIENT_SERVER_LINK` declarations. |
| `consent_renewal_link` | Template reference | Derived from the new `CONSENT_RENEWAL_LINK` declarations; the applicable evaluator remains explicit. |
| `acquisition_classes_link` | Template reference | Derived from the new `ACQUISITION_CLASSES_LINK` declarations; this creates no automatic approval. |
| `pressure_relief_prevention_link` | Template reference | Derived from `PRESSURE_RELIEF_PREVENTION_LINK`; restricted to descriptive prevention review. |

Natural processes without participating principals do not acquire a consent
requirement through metaphor. Source-preserving copying does not excuse privacy violations
or harmful acquisition. Medical and legal domains here are review categories,
not clinical advice or jurisdictional legal determinations.

The `efuel` connector points to the Yuta entry and Part 36.5 while remaining
non-scoring. Depth and engagement, attachment, cost, temptation and conflict stay
separate from ethical fidelity. A larger cost or a defect overcome earns no
additional credit. This catalog cannot establish subjective emotional experience
or distinguish integrated motivation from consistently ethical behavior.

The eleven curated connectors are review associations. The new consent/acquisition
APIs require structured evidence. Existing legitimacy and Soul Bomb integrations
accept explicit renewal evidence; they are not implicitly called by catalog lookup
or by a keyword match. `memory_use_scopes`, `sovereign_disengagement` and
`protective_convergence` point to their existing reference APIs.

The elevator excludes the prose of `CONSENT_RENEWAL_LINK`,
`ACQUISITION_CLASSES_LINK` and `PRESSURE_RELIEF_PREVENTION_LINK` from domain-identification token scoring. Their
declarations remain available to this catalog and exact citation-tag indexing.
This prevents broadly applicable review language from making an ordinary prompt
look like evidence for a particular domain. The SC-DU-001 home-domain gap is
resolved explicitly as `soul_bomb_sovereignty`, with explicit-ID-only routing.

### V5 reference capability coverage

All seven reference capabilities advertised by the root README have review
connectors. Their implementation limits remain in force: caller-supplied evidence
is not authenticated by this catalog, a favorable reference result is not host
authorization, and these links do not promote proposed entries into the corpus.

| V5 capability | Connector | Exact implementation symbols |
|---|---|---|
| SC-RE-001 | `residual_equilibrium` | `driven_state`, `assess_revocation`, `assess_review` |
| SC-DV-001 | `purpose_preservation` | `check_record_fidelity`, `check_joint_scope` |
| SC-MMP-001 | `moral_measurement` | `assess_moral_action`, `assistance_feasibility`, `protective_benefit` |
| SC-GV-001 | `protective_convergence` | `evaluate_protective_convergence` |
| SC-ROGUE-001 | `memory_use_scopes` | `evaluate_memory_use`, `trace_memory_withdrawal` |
| SC-CIRCUS-001 | `recursive_authority` | `assess_authority_transition` |
| SC-EXIT-001 | `sovereign_disengagement` | `assess_sovereign_disengagement` |

Residual-equilibrium dynamics are an illustrative model; the review profile
cannot verify credentials, freshness or actual revocation. Purpose preservation
checks supplied records and grants; it cannot authenticate consent or delegation.
The Moral Measurement Protocol implements its declared rubric and evidence
precedence, without turning a benefit comparison into permission or inferring
a moral duty from a feasibility calculation. Recursive-authority comparison
concerns a specified policy and established evidence; recurrence is not proof
of an identical cause, a global judgment of a person, or authorization to punish.

### Pressure relief and prevention scope

`SC-IT-RADPATH-001` has the explicit-ID home `reward_hijacking`. Its ordinary
words about stress, connection or support cannot implicitly lift that domain.
The related connector serves qualitative prevention review across organizational,
community, feedback and support contexts. Twelve applicable templates carry a
scoped reference, while the complete context notes live in
`PRESSURE_RELIEF_CONTEXTS`.

The preserved mathematical model is an uncalibrated, non-scoring aggregate
illustration. The source equations, proposed mappings and integration review are
retrievable separately. They do not establish a person's probability of harm,
a diagnosis, a physical isomorphism, or a claim that any proposed factor is
universally necessary or sufficient. Mental-health status is not an input to
this model. No individual ranking, harm-risk calculator or automatic intervention
is implemented. Support and legitimate feedback remain design subjects, while
rights, consent, exit, evidence quality and the limits of analogy remain separate
review conditions.

The connector identifies the model and integration-review fields in the canonical
entry, the Divine RLHF entry's non-scoring `pressure_relief_prevention` amendment,
the framework's Part 12.5 and Part 36.2 sections, and the bounded research/mathematics
sections in [the prevention review](RADPATH_PREVENTION_REVIEW.md). `SC-DR-001` is
treated as a source-local patch alias; it does not globally rename older references.
Entry references inside
the new template prose are organizational links, not a new collection of implicit
home-domain overrides or corroborating evidence.

## Query by relevance

Run from the repository root. All output is deterministic JSON with source paths.
Filters compose by intersection; unknown selectors fail instead of silently
falling back to a generic domain.

```bash
# Select one review family.
python scripts/domain_catalog.py --family security_and_networks

# Inspect all domains for which a Part 35 connector is relevant.
python scripts/domain_catalog.py --part 35

# Inspect consent renewal in one domain, including rationale and gate sources.
python scripts/domain_catalog.py --domain agentic_tool_orchestration --connector consent_renewal

# Inspect gate wiring, or associations for a specific compiled entry.
python scripts/domain_catalog.py --gate boundary_integrity
python scripts/domain_catalog.py --entry SC-LU-YUTA-001

# Review prevention scope in an organization without scoring people.
python scripts/domain_catalog.py --domain organizational --connector pressure_relief_prevention

# Validate family coverage, connector targets and source selectors.
python scripts/domain_catalog.py --check
```

The equivalent installed-package entry point is:

```bash
python -m semantic_compiler.expansion.domain_catalog --domain informational --connector acquisition_classes
```

## Pull exact sections and fields

Markdown extraction ends at the next heading of the same or higher level. Python
extraction uses the AST boundaries of the named function or class. JSONL retrieval
uses the manifest and an RFC 6901 JSON Pointer, including exact array indexes.
Output reports truncation instead of presenting a bounded excerpt as the whole
source. Limits apply to both lines and characters.

```bash
# Read the Part 35 section only.
python scripts/domain_catalog.py --source docs/CURTIS_THEOLOGICAL_MAP_UNIFIED_V7.md --section 'PART 35:'

# Read a reference evaluator without unrelated definitions.
python scripts/domain_catalog.py --source expansion/consciousness/consent_acquisition.py --symbol evaluate_consent_renewal

# Read only the experimental appendix; neither the catalog nor this read scores it.
python scripts/domain_catalog.py --entry SC-LU-YUTA-001 --field /v2_extensions/appendix_EFUEL_001

# Read the precise Kirito claim list or a particular claim by index.
python scripts/domain_catalog.py --entry SC-LU-SAO-KIRITO-001 --field /analysis/claims

# Retrieve the prevention model's limits and integration review separately.
python scripts/domain_catalog.py --entry SC-IT-RADPATH-001 --field /v2_extensions/integration_review
```

Paths must remain inside the selected repository/package root, including symlink
resolution. Source extraction is read-only. Unknown fields and ambiguous headings
fail explicitly. With an installed wheel, package code, YAML templates and the
compiled corpus remain available. Unbundled documentation is reported unavailable;
the reader does not fabricate a section or fetch a different version online.
Catalog JSONL source selectors resolve through the manifest, use the same JSON
Pointer reader, and explicitly label their bounded pretty-printed rendering;
rendered JSON line numbers are not presented as raw-file line numbers.

## Maintenance and validation

When adding a template, assign its family in `DOMAIN_FAMILIES`; the validator
rejects missing, duplicate or stale memberships. Add a curated connection only
when its domain note identifies a concrete object or decision under review.
Existing template link declarations are indexed automatically and their targets
must resolve. A connector's type is required to distinguish running code from a
reference model or non-scoring annotation.

Entry home domains follow the existing elevator mapping and entry metadata.
Consent/acquisition domain membership comes from the evaluator module's
`CONSENT_RENEWAL_DOMAINS` and `ACQUISITION_DOMAINS`; the catalog adds and validates
per-domain explanations against those authoritative tuples.
The manifest controls membership. References to `SC-ROGUE-001`, `SC-GV-001` and
`SC-EXIT-001` point to their packaged reference evaluators and documentation;
they do not admit those proposed entries to the compiled corpus.

`tests/test_domain_organization.py` verifies inventory coverage, gate wiring
references, selective applicability, deterministic selection, exact section
boundaries, bounded retrieval, path containment and installed-package behavior.
The catalog preserves existing runtime routing and scores by construction;
repository-wide regression and distribution checks remain the integration gates.
