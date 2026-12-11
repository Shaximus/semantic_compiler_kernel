# Gem Triage — Omni-Trigger build plan vs the dense-27B production rig (2026-08-02)

Status: WORKING TRIAGE — every row is a hypothesis run to a number, queued to one, or
marked inapplicable with the reason. Amend rows as experiments land.
Rig: Qwen3.5-27B dense hybrid-GDN, vLLM 0.24.0, RTX PRO 6000 (sm_120), 126-134 tok/s
single-stream MEASURED. Sidecar: Qwen3.5-4B(-INT8) on RTX 3080 Ti. Source plan:
`/home/shax/Downloads/omni-trigger-aurabot.md`. Receipts:
`fleet_state/INFERENCE_ENGINEER_LOG.md`.

Legend: TESTED (number exists) · ACTIVE (shipped + running in prod) · QUEUED (cheap
experiment defined) · WINDOW (needs 27B/production window) · N/A-MoE · N/A-notshipped
· RESEARCH (no cheap experiment exists).

| # | Gem → mechanism | Verdict | Number / cheapest experiment |
|---|---|---|---|
| 1 | Cyclone → continuous batching loop | ACTIVE | Substrate (vLLM continuous batching). Not separable. |
| 2 | Faster Attacks → async/overlap scheduling | QUEUED | 0.26 sidecar 4B: async-scheduling on/off, single + c=4. |
| 3 | Inc. Crit → router-confidence qualification | N/A-MoE | Dense model, no router. |
| 4 | Cast-on-Crit → confidence-gated heavy path | MERGED→27 | Same lever as dynamic speculation width. |
| 5 | Inspiration → warm-cache adaptive state | TESTED (weak lever) | Prod jit_monitor shows JIT spikes on cold shapes; warm compile cache cut sidecar boot 4+→2.5 min. Affects latency spikes, not steady tok/s. Low priority. |
| 6 | Frostbolt → hidden-state draft carrier | TESTED | The MTP/DFlash substrate itself. K-sweep: T_round=9.66+1.92K ms (4B). DFlash drafter reads target layers [1,5,...,29] — literal hidden-state carrier. |
| 7 | Ice Nova → batched verification | ACTIVE / TESTED via pilot | 0.26 adds block verification (#46781); pilot's mtp6-on-0.26 vs 0.24 K-sweep isolates the stack dividend. |
| 8 | Spell Echo → CUDA-graph replay | ACTIVE, variant QUEUED | FULL_AND_PIECEWISE live. Queued: FULL vs PIECEWISE vs F_AND_P on 4B sidecar. |
| 9 | Unleash → idle-compute speculative seals | N/A-notshipped (orchestration lane) | No serving-stack analog. Client-side pre-warm of likely next prompts requires prefix caching ON (see #13) — combination experiment, orchestrator level. |
| 10 | GMP → multi-head parallel draft | TESTED (final, 2026-08-03) | DFlash pilot COMPLETE: dflash8 287.24 tok/s = **1.362x vs best-MTP** (mtp4 210.97) — NARROWLY UNDER the pre-declared ≥1.4x gate, reported as a miss; 1.520x vs prod-style mtp6 (188.97); dflash15 adds nothing (282.25, acc 0.406→0.231/pos). Receipts: `experiments/dflash_pilot/results/pilot_*.json`. 27B window NOT auto-triggered; lane open pending gsm8k quality compare + whether z-lab's CLAIMED higher 27B acceptance transfers. Top single-stream lever per the measured 53-55% draft share. |
| 11 | Fork → entropy-triggered tree branch | RESEARCH/WINDOW | No tree spec for our stack in vLLM 0.24/0.26. SGLang EAGLE-3 tree possible via VirVen/Qwen3.5-27B-EAGLE3-v2 (27B WINDOW). No 4B EAGLE3 head known. |
| 12 | Chain → surviving-candidate continuation | RESEARCH | Component of #11 tree verify; not separable. |
| 13 | Returning Projectiles → prefix KV reuse | QUEUED (high real-world value) | Disabled in prod (single-stream tuning). Hybrid-GDN prefix caching properly lands 0.25 (#42406, MRv2). Sidecar: prefix on/off on agentic-shaped repeated prompts. 27B agentic traffic (shared-prefix loops) is where the win lives. CAUTION: DFlash+prefix acceptance collapse measured upstream (vllm#47930). |
| 14 | Blood Magic → host-RAM residency | REJECTED (measured) | KV lane: false floor — offload engagement = crash trigger on this stack (LI-02 repro). See `DISCIPLINE_RESIDENT_KV_HEADROOM.md`. Weights lane: N/A-MoE. |
| 15 | Enlighten → BCC compressed reserve | RESEARCH (blocked) | BCC receipts are stubs at preprint HEAD; no on-GPU decompress path in vLLM. No cheap experiment. Pending real BCC receipts. |
| 16 | Arcanist Brand → expert staging | N/A-MoE | Dense. |
| 17 | Brand Recall → emergency cache recall | N/A-MoE | Dense. |
| 18 | Haste → scheduler cadence tuning | QUEUED | max_num_batched_tokens sweep (2048/4096/8192) at c=4 on sidecar; prod value 8192 unvalidated for aggregate. |
| 19 | Precision → router accuracy service | N/A-MoE | Dense. |
| 20 | Clarity → KV block recycling | ACTIVE | vLLM block manager internal; no user lever. |
| 21 | Discipline → resident headroom reserve | TESTED — LAW | Executable law with 4 boundary cases. `DISCIPLINE_RESIDENT_KV_HEADROOM.md`. Drove the LI-02 decision package. |
| 22 | Generosity → draft on second GPU (3080 Ti) | REJECTED (measured, corrected mechanism) | PCIe round-trip MEASURED on our bus: 0.018 ms (5KB hidden state) / 0.268 ms (1MB) — NEGLIGIBLE vs ~3 ms draft step; the build plan's "PCIe latency" fear was the wrong reason. Real killers: (a) no shipped heterogeneous spec-decode in vLLM/SGLang (homogeneous-arch constraint), (b) compute inversion — 2.1B drafter forward ≈ 7 ms on 912 GB/s sm_86 vs ~2-3 ms locally on 1792 GB/s sm_120. Gem's own failure mode applies: the support entity has no decode rate worth donating. Side-door kept open: cheap PCIe makes the 3080 Ti viable for ASYNC off-loop services (embeddings/rerank/tool parsing), not the latency-critical draft loop. |
| 23 | Spell Totem → disaggregated prefill/decode | N/A on this hardware | Needs two 27B-capable devices; 3080 Ti cannot host 27B prefill. |
| 24 | Multiple Totems → parallel replicas on one GPU | QUEUED (aggregate lane) | 2×4B servers @ half-VRAM vs 1×4B c=4 on 3080 Ti — scaling-shape test. 27B version (2×fp8@0.43 gmu, reduced ctx) is a WINDOW candidate vs seqs=5. |
| 25 | Temporal Rift → checkpoint/rollback | N/A-throughput | Ops resilience, not speed. |
| 26 | Cospri → pre-bound trigger pipeline | ACTIVE | = cudagraph-captured spec round (with #8). |
| 27 | Dying Sun → dynamic speculation width | RESEARCH + static analog TESTED | Static optimum measured: 4B optimum K=3-4 (207 tok/s), NOT 6 (194); 27B measured optimum K=6. Dynamic-K shipped status queried (research Q5). The static-optimum insight is 80% of the gem's value. |
| 28 | Awakened → sm_120-hardened kernels | TESTED (final, 2026-08-03) | 0.26-vs-0.24 at 4B mtp K=4: 210.97 vs 207.13 — neutral-within-noise, config-confounded; CLAIMED 8-12% fused-GDN gain NOT visible at 4B. Greedy outputs CHANGE across versions (sha 16173f7c vs a0321644) → hash parity dead, statistical quality gate mandatory for any migration. Prod stays 0.24 (open regressions #36872/#47297/#46249). sm_120 gaps documented (FlashInfer #24633, #2577). |
| 29 | (derived today) truncated-vocab draft head | RESEARCH | K-sweep showed MTP step cost is lm_head-re-read dominated (248k vocab). A reduced-vocab draft head would cut the 55% draft share directly. Requires drafter training — flag for z-lab-style community or future train lane. |

## Cadence checks — recalibration from measurement
- `concurrency_vs_kv_vram_budget` — now an executable law (Discipline gem). VALIDATED.
- `draft_rate_vs_verifier_capacity` — replace abstract rates with the measured round split (draft 55% / verify 45% at K=6). VALIDATED in refined form.
- `prefetch_lead_vs_latency` — N/A-MoE on this rig.
- `flask_fanout_breakpoint` — dormant until tree speculation exists on our stack.
- `trigger_frequency_vs_recovery` — no serving-stack analog identified; dormant.

## Collapse conditions — two corrections from measurement
- **Acceptance Collapse threshold is mis-calibrated.** Plan says collapse below ~80%
  acceptance. MEASURED: production runs at 51-56% draft acceptance (per-position tail
  0.32-0.39) and is at its single-stream OPTIMUM. The correct collapse metric is
  d(λ)/d(K) vs marginal round cost — collapse is when the NEXT draft token costs more
  round time than its expected accepted yield. The K-sweep curve IS this boundary:
  4B collapses past K=4, 27B past K=6.
- **Draft Model Over-Inversion is real and now has a curve.** K=7 measured slower than
  K=6 on both scales; the 4B over-inverts from K=5. The gem survives with a measured
  boundary instead of a vibe.

## Red-line targets — status
- 550-700 tok/s single-stream: DEAD on this rig (K-sweep-calibrated parallel-drafter
  ceiling ~190-325 tok/s at 27B). Kill recorded.
- 1800-2500 aggregate: OPEN. Path: LI-02 flip (c=5) → short-context aggregate profile
  → batched-tokens cadence (#18) → replicas (#24). Each gated on measurement.
