# Semantic Compiler Kernel: agent guide

The kernel turns natural language into a typed, gated semantic packet, with
cross-domain mappings, scores, a decision and schema-validated dataset rows.
Scores are uncalibrated: treat them as structural readings, not as evidence.

Counts and versions change, so this file names where to look instead of copying
them:

| Fact | Source of truth |
|---|---|
| Compiler version | `COMPILER_VERSION` in `core/packet.py`; must match `pyproject.toml` |
| Dataset schema version | `SCHEMA_VERSION` in `core/dataset.py`; files in `schemas/` |
| Enums (decisions, modes, tiers, claim types) | `core/types.py` |
| Domain templates | `expansion/templates/*.yaml` |
| Compiled entries | `calibration_output/compiled_entries/manifest.json` |
| What changed | `CHANGELOG.md` |
| Release claims | `docs/RELEASE_STATUS.md` |

`schemas/*_DRAFT.schema.json` is unreleased. Do not emit rows against it.

## Setup and tests

Python 3.10+. The repository root *is* the `semantic_compiler` package.

```bash
pip install -e ".[test,mcp]"
python -m pytest tests -q
python -m unittest discover
```

CI (`.github/workflows/ci.yml`) runs both commands on Python 3.10 to 3.13 and
verifies the built distribution. `main` is protected: open a pull request and
wait for the `test` check.

In a git worktree, an editable install still resolves to the main checkout, so
tests would silently run the wrong code. `scripts/run_tests_worktree.sh` avoids
this; its interpreter path is specific to the maintainer's machine.

## Layout

| Path | Purpose |
|---|---|
| `core/` | Pipeline, packet, types, scoring, decisions, dataset export |
| `extraction/` | Skeleton, claims, evidence, frames, relationships |
| `gates/` | Semantic gates; a hard failure is not averaged away by scores |
| `modes/`, `translation/` | Operating modes; buildcraft and fractal mapping |
| `registry/` | Terms, rules, isomorphism tables, correspondence checks |
| `expansion/` | Decompression, routing, elevator, corpus, organ assessment |
| `expansion/gem_decode/`, `expansion/gem_forge/` | Path of Exile builds to inference architectures |
| `sov_trade/` | SC-SOV-TRADE-001 reference; not production-certified |
| `api.py`, `cli.py`, `mcp_server.py` | `summary_v1` facade, `semantic-compiler`, `semantic-compiler-mcp` |
| `compat.py` | Re-exports `compile_semantic_packet`; fixes belong in `core/` |
| `calibration_output/` | Corpora, reports and release manifests |

## Main APIs

```python
from semantic_compiler import compile_semantic_packet
from semantic_compiler.api import compile_json
from semantic_compiler.expansion import decompress, decode_build
from semantic_compiler.expansion.corpus import compile_corpus
from semantic_compiler.expansion.organs import assess_system
from semantic_compiler.translation import resolve_buildcraft_mappings

text = "The nervous system routes signals like a network routes packets."

packet = compile_semantic_packet(text, context={"source_type": "transcript"}, mode="AUTO")
summary = compile_json(text)            # compact summary_v1; omits raw input by default
model = decompress(packet)              # dict: domain, components, pathology_profile, advisor, ...
organs = assess_system("An agent with tools and no sandbox.", family="AUTO")
report = compile_corpus([("doc1", text, {"evidence_tier": "PRIMARY_RECORD"})])
sheet = decode_build("verifier: MiniMax M2.5; draft: Qwen draft; supports: MTP K=5, vLLM")
maps = resolve_buildcraft_mappings("PCIe slots are weapon slots; the GPU is the weapon")
```

Use `assess_system` to look for missing components. `decompress` cannot find
them: it compares a template with itself. `assess_system` is lexical, so
`MISSING` means unobserved, not absent.

## Pipeline

`core/pipeline.py`: (1) classify the source and run the testimony gate,
(2) evidence, (3) semantic IR, (4) structural translation, (5) hard gates,
(6) adversarial reasoning, (7) governance, (8) human-readable outputs,
(9) score and decide, (10) audit. The security scan runs before the Stage 3
early exit. Early exits carry no routing packet.

## Rules for changes

- The V2.1.0/V3.0.0 freeze is lifted. Every layer is live.
- Editing a compiled entry means updating its `bytes` and `sha256` in the
  compiled-entries manifest. Tests check both.
- Entries with `training_ready: false` are held on purpose. Do not flip one to
  make a test pass.
- `gates/security.py` quarantines credential vocabulary as well as
  credential-shaped values. Never copy matched secrets into reports.
- Sensitive packets stay redacted in training output, and external training use
  is denied by default.
- This repository is public. Keep secrets and private-repository details out.
- Use atomic commits (`feat:`, `fix:`, `docs:`, `test:`) and run the tests first.
