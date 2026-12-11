# Semantic Compiler Kernel — AGENTS.md

## Project Overview

**Semantic Compiler Kernel** is a semantic compilation and isomorphism-analysis pipeline that converts raw natural language into structured, schema-validated training data for language-model fine-tuning. It implements the Reflexion Semantic Compiler specification with evidence-conditioned cross-domain semantic compilation.

**Current Version:** 3.0.0 (canon freeze, 2026-07-23)

**Technology Stack:**
- Python 3.10+
- setuptools (pyproject.toml packaging)
- jsonschema, PyYAML
- pytest for testing

## What It Does

1. **Extraction** — skeleton (actors/objects), relationships, claims, evidence, frames
2. **Semantic IR** — normalized intermediate representation
3. **Gates** — security, boundaries, causality, measurement, corpus completeness, contradiction repair, missing-organ scope
4. **Scoring** — mapping quality, assessment coverage, isomorphism quality
5. **Dataset export** — schema-validated JSONL for SFT/DPO/contrastive training

### V2.2 Expansion — Medical-Ontology System Decompression

The `expansion/` layer adds system decompression: given a `SemanticPacket`, `expansion.decompress()` reconstructs the whole system the input describes, diagnoses its failure modes in medical-ontology terms, and advises on treatment.

- **16 domain templates** (`expansion/templates/`, via `expansion.registry`) — biology, computation, construction, corporate, ecology, economic, environmental, evolutionary, government, informational, law, medical, military, organizational, reflexion, social
- **Pathology taxonomy** (`expansion.pathology`) — structural pathologies (boundary_breach, cancer, autoimmune, prompt_injection, data_corruption, ...) mapped to medical diagnoses
- **Isomorphism overlay** (`expansion.isomorphism`) — universal functional graph with coverage ratios
- **Reconstruction** (`expansion.reconstruction`) — missing-component inference by cross-domain analogy
- **Architecture advisor** (`expansion.advisor`) — diagnosis, prescriptions, architecture improvements, resilience training, prognosis

### V2.2 Expansion — Corpus Mapping and Mission Readiness

Multi-document corpus mapping into a cross-document **invariant registry**:

- **Corpus orchestration** (`expansion.corpus`) — `compile_corpus()` accepts document paths, `(doc_id, text, metadata)` tuples, or dicts; chunks long documents paragraph/section-aware; aggregates corpus-level reports with invariant registries
- **Evidence tiers** (`expansion.evidence_tiers`) — five mission-facing tiers
- **Counter-mapping** (`expansion.counter_mapping`) — attach real disconfirmations to mappings
- **Derivation order** (`expansion.derivation_order`) — per-claim event log
- **Verdict translation** (`expansion.verdicts`) — HOLDS / STRAINS / UNRESOLVED

### Gem → Inference Executable Translation (`expansion.gem_decode`)

Decompiles Path of Exile build specifications into inference-architecture build sheets:

```python
from semantic_compiler.expansion import decode_build

result = decode_build(
    "verifier: MiniMax M2.5; draft: Qwen draft; supports: MTP K=5, vLLM",
    params={"draft_rate": 4000, "verifier_acceptance_capacity": 5000},
)
print(result.sheet)     # founder-readable build sheet
print(result.verdict)   # HOLDS | STRAINS | UNRESOLVED
```

### Gem Forge (`expansion.gem_forge`)

All-gem inference translation over a pinned, hash-verified corpus with multi-gem composite synthesis and NOVEL-effect protection.

## Project Structure

```
semantic_compiler/
├── __init__.py              # Package root, exports compile_semantic_packet and types
├── core/                    # Core compilation pipeline (frozen V2.1.3)
│   ├── __init__.py
│   ├── audit.py             # Audit record building
│   ├── dataset.py           # Logos V2.1 dataset row exporter
│   ├── decisions.py         # Decision engine logic
│   ├── packet.py            # SemanticPacket dataclass
│   ├── pipeline.py          # Master compilation pipeline (8-stage pipeline)
│   ├── scoring.py           # Quality scoring machinery
│   ├── semantic_ir.py       # Typed intermediate representation
│   └── types.py             # All enums and type definitions
├── extraction/              # LLM-extraction operations (skeleton, claims, etc.)
│   ├── __init__.py
│   ├── claims.py            # classify_claim_types
│   ├── constraints.py       # extract_declared_constraints
│   ├── evidence.py          # extract_evidence_inventory, bayesian_coherence
│   ├── frames.py            # detect_source_frames, infer_target_systems
│   ├── provenance.py        # Provenance tracking
│   ├── relationships.py     # extract_relationships
│   └── skeleton.py          # extract_structural_skeleton, build_semantic_ir
├── gates/                   # Hard semantic gates (cannot be averaged away)
│   ├── __init__.py
│   ├── authority.py         # scan_approval_vectors, authority lattice
│   ├── binary_resolution.py # Binary resolution gate
│   ├── boundaries.py        # enforce_boundary_preservation
│   ├── causality.py         # separate_causality_from_analogy
│   ├── contradiction_repair.py # detect_and_repair_contradictions
│   ├── corpus_completeness.py # Missing organ detection
│   ├── measurement.py       # evaluate_measurement_paths
│   ├── scale.py             # enforce_scale_separation
│   ├── security.py          # scan_semantic_and_operational_risk
│   ├── substrate.py         # detect_sovereignty_threat (dimensional ladder)
│   └── wave_function.py     # evaluate_wave_function_coherence (v2.0)
├── modes/                   # Operating modes
│   ├── __init__.py
│   ├── coherence.py         # evaluate_coherence
│   ├── defense_pathology.py # Defense pathology mode
│   └── reality_orientation.py # apply_reality_orientation
├── registry/                # Term registry and mappings
│   ├── __init__.py
│   ├── buildcraft.py        # BUILDCRAFT_MAPPINGS (PoE → compute ontology)
│   ├── cosmological_constants.py
│   ├── isomorphism_table.py # Universal department mappings
│   ├── negative_samples.py  # Negative test samples
│   ├── rules.py             # Compiler rules
│   ├── terms.py             # Term registry
│   └── universal_departments.py
├── translation/             # Cross-domain translation
│   ├── __init__.py
│   ├── buildcraft.py        # resolve_buildcraft_mappings, structural_resolver
│   ├── fractal.py           # map_fractal_similarity, identify_missing_departments
│   └── structural_resolver.py # Two-layer relation-aware resolver
├── expansion/               # V2.2 expansion modules (medical-ontology decomposition)
│   ├── __init__.py          # decompress(), decode_build(), gem_forge exports
│   ├── advisor/             # Advice generation
│   ├── corpus.py            # Multi-document corpus orchestration
│   ├── counter_mapping.py   # Disconfirmation tracking
│   ├── derivation_order.py  # Per-claim derivation event logging
│   ├── evidence_tiers.py    # Five-tier evidence classification
│   ├── gem_decode/          # Gem → inference executable translation
│   │   ├── __init__.py
│   │   ├── archetypes.py
│   │   ├── checks.py
│   │   ├── parser.py
│   │   ├── schema.py
│   │   └── translator.py
│   ├── gem_forge/           # Bidirectional PoE gem / LLM component synthesis
│   │   ├── __init__.py
│   │   ├── corpus.py
│   │   ├── forge.py
│   │   ├── models.py
│   │   ├── taxonomy.py
│   │   └── translator.py
│   ├── isomorphism/         # Universal functional graph overlay
│   ├── ontology/            # Ontology modules
│   ├── pathology/           # Pathology detection and taxonomies
│   ├── reconstruction/      # Missing component inference
│   ├── registry/            # Domain template registry
│   ├── schema/              # V2.2 schema validators
│   ├── skill_decompression.py # Rx /skill decompression mode
│   ├── templates/           # 16 domain JSON templates
│   └── verdicts.py          # HOLDS / STRAINS / UNRESOLVED translation
├── scripts/                 # Corpus generation and freeze artifacts
│   ├── build_decompression_calibration.py
│   ├── build_gem_corpus_snapshot.py
│   ├── decode_build_demo.py
│   ├── deduplicate_and_audit_v2_1_3.py
│   ├── evaluate_missing_organ.py
│   ├── generate_calibration_corpus.py
│   ├── generate_release_candidate_corpus.py
│   ├── generate_v2_1_3_freeze_artifacts.py
│   └── quarantine_disputed_cases_v2_1_3.py
├── schemas/                 # JSON schemas
│   └── logos_semantic_training_sample_v2_1.schema.json
├── tests/                   # Test suite (216 tests)
│   ├── __init__.py
│   ├── expansion/           # Expansion module tests
│   ├── test_*_*.py          # Individual test files
├── calibration_output/      # Generated corpora and reports
└── pyproject.toml           # Package configuration
```

## Build and Install

```bash
# Install in editable mode
pip install -e .

# Install with test dependencies
pip install -e ".[test]"
```

## Running Tests

```bash
# Full test suite (pytest)
python -m pytest tests -q

# unittest discovery (unittest-style subset)
python -m unittest discover

# Run specific test file
python -m pytest tests/test_my_test.py -v

# Run expansion tests only
python -m pytest tests/expansion -v
```

### Test Organization

- **Core tests:** `tests/test_*.py` (unittest-style)
- **Expansion tests:** `tests/expansion/test_*.py` (pytest-style function tests)
- Total: 216 tests (82 unittest, 134 pytest)

## Key APIs

### Core Compilation

```python
from semantic_compiler import compile_semantic_packet

packet = compile_semantic_packet(
    input_text="Your input text here",
    context={
        "source_type": "transcript",
        "origin": "user_session",
        "trust_level": "DIRECT",
    },
    requested_mode="AUTO",  # or specific CompilerMode
)
```

### Expansion Decompression

```python
from semantic_compiler.expansion import decompress

model = decompress(packet)
# Returns: domain, components, relationships, pathology_profile, reconstruction, advisor
```

### Gem Decode (PoE → Inference)

```python
from semantic_compiler.expansion import decode_build

result = decode_build(
    "verifier: MiniMax M2.5; draft: Qwen draft; supports: MTP K=5",
    params={"draft_rate": 4000, "verifier_acceptance_capacity": 5000},
)
```

### Corpus Compilation

```python
from semantic_compiler.expansion.corpus import compile_corpus

report = compile_corpus([
    "doc1.md",
    ("doc2", "raw text", {"evidence_tier": "PRIMARY_RECORD"}),
])
```

### Buildcraft Resolution

```python
from semantic_compiler.translation import resolve_buildcraft_mappings

mappings = resolve_buildcraft_mappings(
    "PCIe slots are weapon slots; the GPU is the weapon"
)
```

## Type System (`core/types.py`)

### Enumerations

| Enum | Purpose |
|------|---------|
| `ClaimType` | 21 claim types: OBSERVATION, MEASUREMENT, ANALOGY, METAPHOR, COSMOLOGICAL_CLAIM, etc. |
| `RelationshipType` | 25 relationship types: CAUSES, CORRELATES_WITH, FRACTAL_MAPS_TO, etc. |
| `ScaleType` | 13 scale layers: QUANTUM, CELLULAR, COMPONENT → COSMOLOGICAL |
| `AuthorityType` | 12 authority levels: NONE → FOUNDER_OVERRIDE |
| `CompilerMode` | 16 operating modes including AUTO, UNIVERSAL_DECOMPRESSION, REGULATED_REALITY_ORIENTATION |
| `Decision` | 8 decision outcomes: COMPILED, QUARANTINE, REJECT, etc. |
| `DatasetTier` | Quality tiers: BRONZE, SILVER, GOLD, DIAMOND, DIAMOND_PLUS, REJECT |
| `FunctionalDepartment` | 15 universal departments: PROCESSOR, SECURITY, STORAGE, etc. |

### Key Dataclasses

- `SemanticPacket` — The main packet flowing through the pipeline
- `SemanticIR` — Typed intermediate representation
- `TypedClaim`, `TypedEntity`, `TypedRelationship` — Typed semantic units
- `ScaleTransform` — Scale transformation record
- `TemporaryElevation` — Authority elevation protocol

## Semantic Gates

All gates in `gates/` are **hard gates** — failures cannot be averaged away by soft scores:

1. **causality** — separates causation from analogy
2. **scale** — enforces scale separation
3. **boundaries** — preserves ownership/trust/authority boundaries
4. **authority** — deterministic authority lattice
5. **security** — quarantine and credential detection
6. **measurement** — measurement path integrity
7. **wave_function** — thinking-output convergence (v2.0)
8. **substrate** — dimensional ladder / substrate control (v2.0)
9. **contradiction_repair** — detects and repairs semantic errors
10. **corpus_completeness** — missing functional department detection

## Pipeline Stages (`core/pipeline.py`)

The master pipeline executes in 10 stages:

1. **Initialization** — Packet creation, mode resolution
2. **Evidence** — Evidence inventory, constraints, unknowns, bayesian coherence
3. **Semantic IR** — Frame detection, target inference, SIR construction
4. **Structural Translation** — Skeleton extraction, relationship mapping, fractal mappings
5. **Hard Gates** — Causality, scale, boundaries, measurement, wave function, substrate
6. **Adversarial Reasoning** — Contradictions, category errors, negative tests, hidden variables
7. **Governance** — Risk scan, approval scan, routing
8. **Human-Readable Outputs** — Literal, public, executive translations
9. **Coherence Verification** — Coherence composite scoring
10. **Score and Decide** — Final scoring, decision, routing

## Schema Versions

| Schema | Location | Description |
|--------|----------|-------------|
| V2.1.0 | `schemas/logos_semantic_training_sample_v2_1.schema.json` | Core dataset row schema |
| V2.2.0 | `expansion/schemas/v2_2_system_model.schema.json` | Decompression system model |
| V2.2.0 | `expansion/schemas/v2_2_invariant_registry.schema.json` | Corpus invariant registry |
| V2.2.0 | `expansion/gem_decode/schema.py` | Gem build record |
| V2.1.3 | Frozen core version (core/, extraction/, gates/, registry/) |

## Calibration Artifacts

Location: `calibration_output/`

| Artifact | Path |
|----------|------|
| V3.0.0 Release Manifest | `RELEASE_MANIFEST_V3_0_0.json` |
| V2.1.3 Known Limitations | `KNOWN_LIMITATIONS_V2_1_3.md` |
| V2.2 Decompression Corpus | `decompression_calibration_v2_2.jsonl` |
| V2.2 Calibration Report | `DECOMPRESSION_CALIBRATION_REPORT_V2_2.md` |
| DPO Diagnostic Registry | `DPO_DIAGNOSTIC_REGISTRY.json` |
| Missing Organ Evaluation | `MISSING_ORGAN_LABELED_BENCHMARK.md` |

## Key Conventions

### Code Style

- Python 3.10+ type hints with `from __future__ import annotations`
- `@unique` enum pattern for all categorizations
- Dataclasses for compound structures
- Docstrings cite Reflexion spec sections

### Testing

- Unit tests in `tests/` and `tests/expansion/`
- Both unittest and pytest styles used
- Expansion tests are pytest-style functions
- Core tests are unittest-style

### Versioning

- Core pipeline frozen at V2.1.3
- Expansion modules at V2.2
- Current release V3.0.0

### Security Rules

- Default-deny for external training (`qwen_sft_ready = false` until explicitly approved)
- Privacy sensitivity levels: PUBLIC, INTERNAL, SENSITIVE, CRITICAL
- Sensitive packets are redacted in training outputs
- Hard gate failures trigger REJECT or QUARANTINE decisions

## Scripts Usage

```bash
# Generate calibration corpus
python scripts/generate_calibration_corpus.py

# Build decompression calibration
python scripts/build_decompression_calibration.py

# Run gem decode demo
python scripts/decode_build_demo.py

# Generate V2.1.3 freeze artifacts
python scripts/generate_v2_1_3_freeze_artifacts.py
```

## Key References

- `core/types.py` — All type definitions with spec citations
- `core/pipeline.py` — Master pipeline with stage documentation
- `core/semantic_ir.py` — Intermediate representation schema
- `core/dataset.py` — Logos V2.1 dataset exporter implementation
- `expansion/__init__.py` — V2.2 decompression public API