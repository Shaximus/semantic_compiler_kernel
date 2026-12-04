# Reflexion Semantic Compiler Kernel — V5.1.0

[![Source version](https://img.shields.io/badge/source-5.1.0-blue)](pyproject.toml)
[![CI](https://github.com/Shaximus/semantic_compiler_kernel/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Shaximus/semantic_compiler_kernel/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](pyproject.toml)
[![License](https://img.shields.io/badge/license-AGPL--3.0--or--later-blue)](LICENSE)
[![Commercial licensing](https://img.shields.io/badge/commercial-licensing-green)](COMMERCIAL_LICENSE.md)

**A local, evidence-conditioned semantic compiler for AI agents, structured reasoning and training-data engineering.**

Reflexion converts natural language into typed semantic representations, identifies candidate structural relationships across domains, checks applicable constraints, and produces inspectable decisions with evidence provenance and uncertainty. Use it as a Python library, terminal tool or local Model Context Protocol (MCP) server.

**Preserve the invariant. Record the residual. Validate the transfer.**

[Quick start](#quick-start) · [Capabilities](#capabilities) · [Architecture](#architecture) · [Validation](#validation-and-evidence) · [Commercial licensing](#commercial-licensing-and-services)

## Current version and availability

**This checkout:** V5.1.0. Version and inventory checkpoint: December 3, 2026.

| Surface | Version or inventory |
|---|---|
| Current default-branch source, Python package and kernel | **5.1.0** |
| Latest published GitHub Release with downloadable artifacts | [v3.8.0](https://github.com/Shaximus/semantic_compiler_kernel/releases/tag/v3.8.0), November 25, 2026 |
| Training-sample schema | [3.5.0](schemas/logos_semantic_training_sample_v3_5_0.schema.json) |
| Compact API | `summary_v1` |
| Domain template inventory | 48 YAML domain templates (47 concrete domains + generic fallback) |
| Canonical corpus | 69 entries (12 GOLD + 57 SILVER); existing compiler classifications |
| Reviewed December 2 candidate bundle | 0.2.2rc1; 18 proposed, ungraded entries outside canonical admission |

Install from the reviewed Git source to use **5.1.0**. The older release tag is not the current source version. The package is not published to PyPI, and this source integration does not itself publish a new GitHub Release. See [release status](docs/RELEASE_STATUS.md), [package metadata](pyproject.toml), [kernel version](core/packet.py), and the [V5.1 integration record](docs/INTEGRATION_2026-12-02_V5_1_0.md).

## Quick start

Requirements: Python 3.10+, Git and an isolated Python environment. Installation requires access to Git and dependencies; compilation itself makes no network request.

### Terminal CLI

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install 'semantic-compiler-kernel @ git+https://github.com/Shaximus/semantic_compiler_kernel@fca58ba6a4e40090bb786efe59f0039ddf7c7030'
semantic-compiler --version
semantic-compiler --text 'PagedAttention uses a block table.'
```

On Windows, activate with `.venv\Scripts\Activate.ps1` in PowerShell; Linux is the CI-tested platform.

The version command returns `5.1.0`. The compile command prints a JSON summary, not a generated prose answer. The CLI also accepts standard input and supports `--mode` and `--include-raw-input`. No API key or MCP dependency is needed for the core CLI.

### Python API

```python
from semantic_compiler.api import compile_json

result = compile_json("PagedAttention uses a block table.")
print(result["version"])
print(result["decision"])
print(result["score_provenance"]["calibrated"])
```

For the pinned checkpoint, the documented installed probe returns `NEEDS_REVISION` for this intentionally short input. The score calibration flag is false.

For detailed inspection, use the full semantic packet:

```python
from semantic_compiler import compile_semantic_packet

packet = compile_semantic_packet("The meeting moved to Thursday.")
print(packet.decision.name)
print(packet.routing_candidates)
print(packet.gate_execution)
```

An out-of-domain input can produce `PASS_THROUGH`; this is a routing outcome, not authorization to forward private content. See [api.py](api.py) and [core/pipeline.py](core/pipeline.py).

### Local MCP integration

Install the optional server in the same environment:

```bash
python -m pip install 'semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel@fca58ba6a4e40090bb786efe59f0039ddf7c7030'
semantic-compiler-mcp --help
```

Example stdio configuration for MCP hosts using the `mcpServers` format and uvx:

```json
{
  "mcpServers": {
    "semantic-compiler": {
      "command": "uvx",
      "args": [
        "--from",
        "semantic-compiler-kernel[mcp] @ git+https://github.com/Shaximus/semantic_compiler_kernel@fca58ba6a4e40090bb786efe59f0039ddf7c7030",
        "semantic-compiler-mcp"
      ]
    }
  }
}
```

| MCP tool | Result |
|---|---|
| `server_info()` | Kernel version, supported modes, summary schema and input limit. |
| `compile_summary(text, mode="AUTO", include_raw_input=false)` | Compact structured compilation result, including decision, score provenance, unknowns, contradictions and next questions. |

Stdio is the default. Optional streamable HTTP binds to loopback by default and has **no built-in authentication**. Do not expose it to untrusted networks without a separate security layer. The default CLI/MCP input limit is 100,000 characters, configurable through `SC_MCP_MAX_INPUT_CHARS`.

[Installation and client configuration](docs/INSTALL_MCP.md) includes Claude Desktop, Cursor and VS Code examples. Installed stdio protocol tests have passed; graphical client pairing is not claimed as independently tested. The host may transmit tool results to its model provider. Local compilation does not guarantee an entirely offline client workflow.

## Capabilities

| Capability | What the implementation provides |
|---|---|
| Semantic compilation | Typed claims, actors, relationships, evidence classifications, source context and structured packets. |
| Cross-domain structural translation | Candidate invariant mappings, functional relationships, scale transformations, residual mismatches and negative-isomorphism checks. |
| Domain routing | Template and indexed-entry matching, routing candidates, ambiguity and out-of-domain abstention. |
| Evidence and semantic gates | Testimony classification, contradiction, category, causality, scale, boundary, measurement and other applicable checks; recorded execution status. |
| Domain Elevator | Indexed template and compiled-entry retrieval, semantic ticket park/retrieve and cross-domain rotation. |
| System decompression and reconstruction | Domain-based structural models, component relationships, missing-function analysis and architecture advice. |
| Dataset engineering | Schema-checked training rows, SFT/DPO-oriented and contrastive candidate artifacts, provenance and training-readiness restrictions. |
| Buildcraft | Deterministic structural skill/gem translation and synthesis using the pinned game-data corpus. |
| Governance research | Explicit reference evaluators for consent, purpose preservation, independent review, authority corruption, memory transfer and disengagement. |
| Developer interfaces | Python API, terminal CLI, local MCP, documented installation and distribution verification. |

The kernel is not a foundation model or an autonomous execution engine. It does not require a Shield subscription. Its outputs can augment an existing agent, but performance gains in a particular downstream model or workflow must be benchmarked rather than assumed.

## Architecture

```mermaid
flowchart TD
    A[Natural-language input and source context] --> B[Preserve and classify evidence]
    B --> C[Extract typed semantic IR]
    C --> D[Resolve domain and structural mapping]
    D --> E[Applicable gates and negative tests]
    E --> F[Score provenance and decision]
    F --> G[Full semantic packet and audit]
    F --> H[Compact JSON / CLI / MCP]
    G --> I[Schema-checked dataset candidates]
    H --> J[Host policy and independent review]
    I --> K[Separate training admission]
```

This is a conceptual dataflow, not a claim that every check executes for every input. The implementation has early routing outcomes, conditional checks and reference-only modules. See [pipeline source](core/pipeline.py).

### Score provenance and actual gate execution

V5 distinguishes four score origins:

- `unassessed_default`: a compatibility fallback, not a measurement.
- `rule_derived`: a structural rule or classifier produced the value.
- `supplied_unverified`: a caller supplied a value without a current bound assessment.
- `composite`: named inputs combined with their uncertainty retained.

Current scores are **not empirically calibrated probabilities**. In particular, legacy 0.5 truth, honesty and overall-confidence defaults are unassessed.

Full packets record the execution status of the 13 cataloged gate modules plus category checking, including applicability, skipped checks and reference-only checks. A missing or unexecuted check is not a passing check. Dataset export projects gate evidence; it does not rerun gates.

See the [score provenance and gate wiring contract](docs/SCORE_PROVENANCE_AND_GATE_WIRING.md).

### Host decisions

| Outcome | Host interpretation |
|---|---|
| `COMPILED` | Structure compiled; inspect evidence and restrictions. |
| `COMPILED_WITH_GUARDRAILS` | Apply the recorded guardrails. |
| `COMPILED_SUPERVISED_ONLY` | Require the appropriate supervision. |
| `COMPILED_PRIVATE_REDACTED_ONLY` | Enforce privacy and redaction restrictions. |
| `NEEDS_REVISION` | Obtain missing information or revise the mapping. |
| `PASS_THROUGH` | No credible domain; consider host handling under policy. |
| `AMBIGUOUS` | Resolve candidate domains or request clarification. |
| `ROUTE_FOR_APPROVAL`, `ESCALATE`, `QUARANTINE`, `REJECT` | Route to appropriate review or block the affected use. |

No outcome grants execution authority. Handle exceptions and unknown results fail-closed for consequential actions. Raw input is omitted from compact results by default, but excerpts may remain in derived fields. This is not anonymization.

## Domain coverage and knowledge inventory

The 48 templates cover AI and distributed systems, formal verification, inference optimization, agent orchestration, security and attestation, mobile and network systems, biology, medicine, economics, organizations, law, ecology, construction, symbolic systems and game-mechanics research. The generic template provides a fallback representation, not permission to force a match.

V5.1 adds `symbolic_correspondence` and `coordination_coherence`, including subject-anchor controls and a capped background-token eligibility rule. The latter controls one source of routing drift as inventories grow; it does not freeze every ranking.

| Inventory | Reference |
|---|---|
| 48 YAML templates | [Template directory](expansion/templates/) |
| 69 canonical compiled entries | [SHA-256 manifest](calibration_output/compiled_entries/manifest.json) |
| 14 seed invariant slots in the installed Elevator | [Distribution evidence](docs/evidence/release-5.1.0/distribution.json) |
| Broader invariant catalogue | [Invariant catalog](docs/invariant_catalog/INVARIANT_CATALOG.md) |
| Domain organization and review families | [Domain guide](docs/DOMAIN_ORGANIZATION.md) |
| 18 proposed, ungraded candidates | [Public candidate bundle](calibration_output/candidate_bundles/2026-12-02/README.md) |

The canonical grades are existing compiler classifications, not independent scientific validation. The new candidates are not canonical training entries. Templates describe structures; they do not necessarily implement the protocols or phenomena they model.

## Research and reference implementations

The V5 line packages explicit, non-authorizing reference evaluators for:

- [Residual equilibrium and independent review](docs/SC-RE-001_RESIDUAL_EQUILIBRIUM.md)
- [Differentiation and purpose preservation](docs/SC-DV-001_PURPOSE_PRESERVATION.md)
- [Moral Measurement Protocol](docs/SC-MMP-001_MORAL_MEASUREMENT.md)
- [Protective convergence](docs/SC-GV-001_PROTECTIVE_CONVERGENCE.md)
- [Consent-bound memory transfer](docs/SC-ROGUE-001_MEMORY_TRANSFER.md)
- [Recursive authority corruption](docs/SC-CIRCUS-001_RECURSIVE_AUTHORITY.md)
- [Sovereign disengagement](docs/SC-EXIT-001_SOVEREIGN_DISENGAGEMENT.md)

Additional work includes the [Tree of Life structural compiler](docs/SC-TOL-001_TREE_OF_LIFE_STRUCTURAL_COMPILER.md), [bilateral authentication reference](docs/SC-SOV-TRADE-001_SOVEREIGN_BILATERAL_AUTH_EXCHANGE.md), [SCC-001 consent classification](docs/SCC-001.md) and [anti-capture reference](docs/SCC-001-AC_ANTI_CAPTURE.md). Test-only helpers are distinct from installed packages; see the [reference harness inventory](tests/reference/README.md).

The [consent/domain integration](docs/INTEGRATION_2026-12-01_CONSENT_DOMAINS.md) distinguishes fresh consent, exit, dependency and missing evidence, and separates forced acquisition from donation, non-rivalrous copying and licensed copying.

Research models span computation, natural systems, cognition, fictional mechanics, symbolism and cosmology. Structural correspondence is not proof of literal identity, consciousness, medical efficacy or historical causation. The project preserves these research lines while separating executable code, proposed specifications and empirical claims.

## Validation and evidence

**Reviewed runtime checkpoint:** [`fca58ba6a4e4`](https://github.com/Shaximus/semantic_compiler_kernel/commit/fca58ba6a4e40090bb786efe59f0039ddf7c7030).

| Check | Recorded result |
|---|---|
| December 3 main-branch CI | [5/5 jobs passed](https://github.com/Shaximus/semantic_compiler_kernel/actions/runs/47121090441), including Python 3.12 tests, 3.10/3.11/3.13 compatibility and distribution. |
| December 2 local V5.1 pytest receipt | 1,552 passed, 6 expected failures, 2,313 passing subtests. |
| December 2 local unittest receipt | 1,070 tests, 6 expected failures. |
| Installed distribution | 7/7 checks, 132 modules imported, 69 canonical entries hash-verified, 48 domain slots and 5 matching source/install probe decisions. |
| Public candidate fixtures | 62/62 corruption mutations refused; 22 generated files reproduced from public inputs. |
| Installed CLI/MCP | CI distribution job exercises CLI, MCP initialize, tool listing and tool call. |

Sources: [validation receipt](docs/evidence/release-5.1.0/validation.json), [distribution receipt](docs/evidence/release-5.1.0/distribution.json), [CI configuration](.github/workflows/ci.yml). The local counts are dated evidence, not a promise of identical counts in every checkout or runtime. Expected failures remain visible. The candidate receipt reports zero executed semantic acceptance cases; numerical fixture checks do not establish empirical agent validity.

### Integration and deployment boundaries

- Pin the reviewed source and dependencies; verify the built artifact rather than relying on an editable installation.
- Use `SEMANTIC_COMPILER_STRICT_CORPUS=1` for strict corpus checking. Protect the corpus, cache and pinned manifest digest; a hash manifest is not a signed identity attestation.
- Review data rights, consent, privacy, schema and applicable gate results before training. A dataset utility grade does not authorize training on a rejected claim.
- Keep authentication, authorization, tenant isolation, budgets and execution enforcement in the host.
- Independently benchmark the intended workload and complete appropriate security and domain assurance.

See [production integration and readiness](docs/PRODUCTION_READINESS.md). Passing tests do not by themselves certify production deployment or an enterprise SLA.

## Repository layout and development

| Path | Purpose |
|---|---|
| [core/](core/) | Semantic packets, pipeline, scoring, audit and dataset export |
| [extraction/](extraction/) | Typed source, claim, evidence and relationship extraction |
| [gates/](gates/) | Semantic checks and contradiction repair |
| [translation/](translation/), [modes/](modes/), [registry/](registry/) | Translation, operating modes and structural vocabularies |
| [expansion/](expansion/) | Routing, templates, Elevator, reconstruction, research evaluators and buildcraft |
| [sov_trade/](sov_trade/) | Bilateral authentication reference package |
| [schemas/](schemas/) | Versioned dataset schemas |
| [api.py](api.py), [cli.py](cli.py), [mcp_server.py](mcp_server.py) | Developer interfaces |
| [tests/](tests/), [scripts/](scripts/) | Regression tests and verification tools |
| [calibration_output/](calibration_output/) | Compiled corpus, manifests, pilot data and candidate bundles |
| [docs/](docs/) | Design, historical research and integration evidence |

```bash
git clone https://github.com/Shaximus/semantic_compiler_kernel.git
cd semantic_compiler_kernel
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test,mcp]'
python scripts/repository_status.py
python -m pytest tests -q
python -m unittest discover
python scripts/verify_distribution.py
```

Historical release manifests, research entry IDs and detailed design descriptions remain accessible through [the changelog](CHANGELOG.md), [release status](docs/RELEASE_STATUS.md), [domain ledger](docs/invariant_catalog/DOMAIN_LEDGER.md), [current release manifest](calibration_output/RELEASE_MANIFEST_V5_1_0.json), and the [previous README checkpoint](https://github.com/Shaximus/semantic_compiler_kernel/blob/fca58ba6a4e40090bb786efe59f0039ddf7c7030/README.md).

## Commercial licensing and services

**Reflexion Software** offers the public AGPL-licensed kernel and separate signed commercial agreements for organizations requiring alternative permissions.

- **Commercial Product License:** scoped proprietary product or internal pipeline integration.
- **Enterprise Unlimited:** organization-wide deployment, with scope and support agreed in writing.
- **Architecture Review & Retainer:** custom domain templates, integration design, workflow diagnostics and inference optimization, subject to an agreed engagement.

AGPL-compliant commercial use is permitted without buying a separate license. If your integration cannot comply with applicable obligations, obtain a signed alternative license before proceeding. The [LICENSE](LICENSE) and [commercial licensing terms](COMMERCIAL_LICENSE.md) govern; this README does not grant additional rights or promise a fixed SLA.

AI Privacy Shield subscriptions and lifetime purchases are separate products, not Semantic Compiler commercial licenses, hosted API entitlements or repository invitations. Hosted Compiler provisioning and a mobile add-on are not represented as shipped local-kernel features.

For commercial inquiries, visit [Reflexion Software](https://reflexionsoftware.com) or the [licensing discussion](https://github.com/Shaximus/semantic_compiler_kernel/discussions/35). Avoid posting confidential integration details in public discussions.

## Contribute, cite and support

- [Issues](https://github.com/Shaximus/semantic_compiler_kernel/issues): reproducible bugs, compatibility reports and test cases.
- [Discussions](https://github.com/Shaximus/semantic_compiler_kernel/discussions): design questions, research feedback and integration ideas.
- [Voluntary usage registration](USAGE_REGISTRATION.md): share adoption or integration context if desired.
- [Support development](https://buymeacoffee.com/kingsleywmk): voluntary contributions.

Cite the specific commit, version and relevant evidence artifact when reporting results. Clone counts do not establish unique human users, licensing violations or commercial adoption.

**Reflexion Software | Evidence-conditioned semantic compilation and cross-domain structural reasoning.**
