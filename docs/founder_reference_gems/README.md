# Founder-Reference Gems Index

> **WARNING — GAME NUMBERS ARE NOT SYSTEMIC INVARIANTS OR INFERENCE LIMITS**
>
> **Caps, durations, cooldowns, counts, and percentages from Path of Exile are game-balance inventions. They are NEVER systemic invariants and NEVER inference limits.**
> Only the **interaction** is mapped — what multiplies, adds, converts, gates, caps-in-principle, excludes, requires, amortizes, or stages. Every real inference limit MUST be measured on target hardware and carry an explicit provenance label (`[measured]`, `[reported]`, or `[predicted]`).
>
> | Game Balance Number | Wrong Import (FORBIDDEN) | Right Reading (Interaction-Only) |
> |---|---|---|
> | **Lightning Rod max count** (e.g. `max 10 rods`) | Treating `10` as a max concurrent sequence or batch cap | Map **batch amortization** (`AMORT`): one trigger/forward step chains across co-resident sequences; measure actual concurrency ceiling from resident KV pool and throughput curve on hardware (`[measured]`) |
> | **Skill / totem duration** (e.g. `20 s` or `12 s`) | Treating `20 s` as a KV-cache TTL, lease timeout, or burst window | Map **bounded state retention**: state expires unless refreshed; measure retention windows from actual workload turn gaps and memory pressure (`[measured]`) |
> | **Reservation / resist percentage** (e.g. `50% aura`, `75% resist cap`) | Treating `50%` as a VRAM cap or `75%` as a hard mitigation ceiling | Map **persistent pool reservation** / **bounded typed filter**: persistent allocations subtract from a finite pool and compose only within the same pool; measure exact GiB/token budgets on the target hardware ledger (`[measured]`) |

## Registered Reference Documents

| File | Compute Interaction / Law | Evidence Status |
|---|---|---|
| `ARCANE_SURGE_THRESHOLD_UPTIME.md` | Activation threshold vs typical spend (`arcane_surge_uptime`) | Executable check; synthetic falsifier |
| `ARCANIST_BRAND_EXPERT_STAGING.md` | Triggered staging / activation-latency hiding | Interaction law; MoE-scoped |
| `BLOOD_MAGIC_HOST_MEMORY.md` | Alternate-pool residency (`host_ram` ledger) & staging stall law | Interaction law |
| `BLOOD_MAGIC_HOST_MEMORY_LEDGER.md` | Separate `gpu_vram` vs `host_ram` accounting | Ledger specification |
| `DISCIPLINE_RESIDENT_KV_HEADROOM.md` | Resident KV headroom (`coverage >= 1.0`, no false floor) | `[measured]` (4 boundary cases, LI-02) |
| `ENLIGHTEN_BCC_RESERVATION_EFFICIENCY.md` | Same-pool vs split-pool reservation multiplier arithmetic | Interaction law; `5.96x` is `[CLAIMED-pending-receipt]` |
| `GMP_SPECULATIVE_WIDTH_MARGINAL_YIELD.md` | Marginal-yield speculative width law (refutes flat `~80%` rule) | `[measured]` (4B & 27B K-sweeps) |
| `PROXY_EXECUTION_DOCKER_AND_WORKERS.md` | Bounded proxy worker authority & compute cost | Interaction law |
| `SPELL_ECHO_CUDA_GRAPH_K.md` | Shape-static CUDA graph capture vs dynamic width `K` | Executable check; `[measured]` K=6 prod / `[synthetic-falsifier]` K=10 |
| `TRIAGE_DENSE_27B_20260802.md` | 29-row dense-27B rig triage | `[measured]` / `[reported]` / `REJECTED` receipts |
