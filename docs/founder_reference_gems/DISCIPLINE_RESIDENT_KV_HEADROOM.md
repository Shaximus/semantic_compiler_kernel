# Founder Reference Gem — Discipline / Resident KV Headroom Law

Status: PROPOSED FOUNDER-REFERENCE CANON — first gem with measured boundary cases on both sides
Compiler target: Semantic Compiler V3 / gem_decode + Gem Forge
Source class: practice-derived (LI-02 investigation, 2026-08-02); refines the
`concurrency_vs_kv_vram_budget` Cadence check from a scalar assertion into an executable law.

## Canonical identity

**PoE-side mechanic:** Discipline (aura — flat energy shield reserve, always-on defensive buffer)

**Compute-side mechanic:** the concurrency a serving engine may admit is bounded by the
KV working set that is RESIDENT on the executing device. Reserve is only reserve if the
execution surface can address it.

## The law (executable)

```
admit_concurrency_max = floor( gpu_kv_pool_tokens / max_model_len )
INVARIANT: max_num_seqs × max_model_len ≤ gpu_kv_pool_tokens        (resident coverage ≥ 1.0)
```

**Corollary (measured, this stack):** host-offloaded KV does NOT count toward the reserve.
On vLLM 0.24.0 with the FLASHINFER backend + native KV offloading + speculative decoding,
the engine dies with `CUDA illegal memory access` in the attention metadata build at the
moment the resident pool exhausts and the offload path engages. Offload here is not
Blood Magic (a working pool conversion) — it is a false floor.

## Measured boundary cases (receipts)

| Case | Config | Coverage (pool / seqs×len) | Outcome | Receipt |
|---|---|---|---|---|
| Production crash | 27B, FLASHINFER + 64 GiB offload, seqs=5 | 0.62 | illegal access, `flashinfer.py:1064` | `/var/log/qwen27-mtp.log:1743-1744,2649-2670` |
| Sidecar repro | 4B-INT8, 3080 Ti, FLASHINFER + 8 GiB offload, seqs=5 | 0.40 | SAME line, same signature | `local-inference/experiments/li02_probe/stage1_server.log` (18:11:42) |
| Production live | 27B, TRITON_ATTN, resident, seqs=4 | 1.37 (5.48x/4) | stable (weeks) | `/var/log/qwen27-mtp.log:1051038-1051039` |
| Sidecar safe-path | 4B-INT8, TRITON_ATTN, resident, seqs=5 | 1.11 | soak in progress (2026-08-02) | `experiments/li02_probe/stage2_server.log` |

Transfer strength of the repro: different GPU (sm_86 vs sm_120), different scale (4B vs
27B), different weight quant (INT8 vs online fp8) — same config shape, same crash line.
The trigger is configuration, not hardware.

## Structural mapping

| PoE mechanic | Compute mechanic |
|---|---|
| Energy shield reserve (Discipline) | Resident GPU KV pool headroom |
| Reserved mana (aura cost) | VRAM budget carved out of gpu_memory_utilization |
| ES that exists only on paper | Host-offloaded KV under a backend that cannot safely address it |
| Aura radius | The set of sequences actually covered by the resident pool |
| Overextending past ES into life | Scheduler admitting seqs×len beyond the pool → fatal, not graceful |

## Boundaries & falsifiers

- The corollary is stack-versioned: it is measured on vLLM 0.24.0 FLASHINFER+offload
  (upstream vllm#44879 open; vllm#44784's fix was present and did not prevent it). A
  future vLLM may make offload a true Blood Magic; re-measure before carrying the
  corollary forward.
- The law's ≥1.0 threshold is sufficient-by-measurement, not proven necessary: engines
  with working preemption can run coverage <1.0 legally (recompute cost, no crash) when
  no offload+FLASHINFER trigger is present. UNKNOWN whether 0.24.0 TRITON_ATTN
  preemption at coverage <1.0 with MTP is safe — untested.
- Boot-time enforcement belongs in the launcher (profile validation), not in a frozen
  constant: the current production `.pth` hard-codes `SAFE_MAX_NUM_SEQS=4`, which is this
  law evaluated once in July and cached — stale the moment pool geometry changed.

## Executable schema

```yaml
founder_reference_id: FRG_DISCIPLINE_RESIDENT_KV_001
source_gem: Discipline
layer: Aura
compute_component: resident KV pool admission control
mechanic_family: defensive_reserve_law
invariant: max_num_seqs * max_model_len <= gpu_kv_pool_tokens
measured_boundary_cases: 4  # two crash-side, two safe-side (one pending soak)
false_floor: host_offloaded_kv_under_flashinfer_specdecode_vllm_0_24_0
enforcement_point: launcher_boot_validation
status_of_claims: measured_with_receipts
```
