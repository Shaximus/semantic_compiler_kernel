# Omni Sheet Research — Semantic Compiler Kernel

Research date: 2026-08-07. Repo: `/home/shax/Apps/semantic_compiler`
(branch `inference/gem-isomorphism-v1`, HEAD `6e10376`).

---

## 1. What the Omni sheet is

The "Omni sheet" is the **Omniscient Trigger Aurabot build sheet** — a Path of
Exile build plan whose every gem/item is translated into an LLM-inference
architecture component. It exists in three layers:

- **Source plan (the sheet itself):** `/home/shax/Downloads/omni-trigger-aurabot.md`
  (2026-07-25, 11.5 KB, NOT tracked in the repo). Titled *"Semantic Compiler
  Analysis & Build Reconciliation — Target Build: The Omniscient Trigger
  Aurabot"*. It contains: a red-line throughput projection (550–700 tok/s
  single-stream credible target, 1,800–2,500 aggregate; 82 tok/s measured
  baseline at the time), a 28-row gem→software translation table, a
  **50-component system architecture topology**, and 5 collapse conditions
  (cadence-law breakpoints). The compiler's own decode verdict on it was
  `UNRESOLVED` with archetypes: Cast-on-Crit trigger cascade (0.940),
  multi-projectile speculative throughput (0.910), Dying Sun temporary fan-out
  (0.910).
- **Executable spec in-repo:** `expansion/gem_decode/` — parser, five-layer
  ontology (71 `ComponentEntry`s), cadence `checks.py`, `measured.py`
  ground-truth registry, `throughput_law.py` calculators, and `rig_map.py`
  (every playbook gem verdicted against the real production rig).
- **Working triage:** `docs/founder_reference_gems/TRIAGE_DENSE_27B_20260802.md`
  — all 28 gems run to a verdict (ACTIVE / TESTED / QUEUED / WINDOW / N/A /
  RESEARCH / REJECTED) against the dense-27B rig.

The ontology's five layers (`expansion/gem_decode/ontology.py:1-23`):
Equipment = permanently installed hardware (GPU = weapon, motherboard = race,
case = character select); Active skill = the LLM weights payload; Support gem =
execution mechanics (CUDA/vLLM/MTP/cache); Aura = persistent modifier fields
(BCC, doctrine, KV reuse, scheduler); Anointment = certified portable doctrine
overlays; Flask = temporary bounded burst modes (Dying Sun = fan-out overdrive).

The evidence-graded matcher (HEAD commit `6e10376`) was audited directly
against the Omni sheet's 50-component inventory: slot allocation went
**41/50 → 50/50, force-fits 8 → 0** (`ontology.py:500-507`,
`benchmarks/slot_allocation_evaluation_report.json`).

## 2. How PoE gems map to inference optimizations

Core mapping (sheet §3, made executable in `rig_map.py` + triage):

| Gem | Inference concept | Status on the real rig |
|---|---|---|
| Cyclone | continuous batching loop (vLLM substrate) | ACTIVE |
| Faster Attacks | async/overlap scheduling | QUEUED |
| Cast on Crit | confidence-gated heavy path (= dynamic spec width) | MERGED |
| Frostbolt | hidden-state draft carrier (MTP/DFlash) | TESTED |
| Ice Nova | batched verification | ACTIVE/TESTED |
| Spell Echo | CUDA-graph replay | ACTIVE |
| Unleash | idle-compute speculative seals | N/A (not shipped) |
| GMP | multi-head parallel draft (DFlash) | TESTED: dflash8 287.24 tok/s = 1.362× vs best-MTP — narrowly missed the ≥1.4× gate |
| Fork / Chain | entropy-triggered tree speculation | RESEARCH/WINDOW (EAGLE-3 via SGLang possible) |
| Returning Projectiles | prefix KV reuse | QUEUED (lands vLLM 0.25; caution: DFlash+prefix acceptance collapse, vllm#47930) |
| Blood Magic | host-RAM residency | **REJECTED (measured)** — false floor, offload = crash trigger (LI-02) |
| Enlighten | BCC compressed reserve | RESEARCH (no on-GPU decompress path in vLLM) |
| Arcanist Brand / Brand Recall | expert staging / emergency cache recall | N/A (dense, no MoE) |
| Haste | scheduler cadence (`max_num_batched_tokens`) | QUEUED |
| Clarity | KV block recycling | ACTIVE (internal, no lever) |
| Discipline | resident KV headroom reserve | TESTED — executable LAW |
| Generosity | draft on second GPU | REJECTED with corrected mechanism (see §4) |
| Spell Totem | disaggregated prefill/decode | N/A on this hardware |
| Multiple Totems | parallel replicas on one GPU | QUEUED (aggregate lane) |
| Temporal Rift | checkpoint/rollback | N/A (ops, not speed) |
| Cospri's Malice | pre-bound trigger pipeline (secondary GPU trigger workload) | ACTIVE |
| Dying Sun | dynamic speculation width | static analog TESTED (4B optimum K=3-4, 27B optimum K=6) |
| Awakened variants | sm_120-hardened kernels | TESTED: vLLM 0.26 neutral-within-noise at 4B; prod stays 0.24 |

The decode entry point is `semantic_compiler.expansion.decode_build(...)`
which returns a founder-readable build sheet plus HOLDS/STRAINS/UNRESOLVED
verdict, gated by cadence checks in `checks.py` (`draft_rate_vs_verifier_capacity`,
`concurrency_vs_kv_vram_budget`, `prefetch_lead_vs_latency`,
`flask_fanout_breakpoint`, `trigger_frequency_vs_recovery`, plus speculative-width
and claimed-throughput physics checks added later).

## 3. Blood Magic and Arcane Surge specifically

**Blood Magic — two canon docs, one measured kill:**
- `docs/founder_reference_gems/BLOOD_MAGIC_HOST_MEMORY.md` (FRG_BLOOD_MAGIC_HOST_MEMORY_001):
  mana pool → GPU VRAM budget; life pool → host RAM budget; paying life instead
  of mana → charging persistent residency to page-locked host RAM instead of
  VRAM. Dual-ledger law (`V_used`/`H_used` stay separate), breakpoint law
  (`visible_stall = max(0, activation_latency - prefetch_lead)`), and five named
  failure modes: `host_oom`, `false_capacity`, `pci_exsanguination`,
  `late_lifetap`, `double_counted_enlighten`.
- `docs/founder_reference_gems/BLOOD_MAGIC_HOST_MEMORY_LEDGER.md` — canonical
  version of the same mapping.
- **Measured verdict (triage row 14):** REJECTED on the production rig. KV lane:
  host-offloaded KV is a "false floor, not Blood Magic" — engaging offload under
  vLLM 0.24 FLASHINFER + spec-decode crashes with CUDA illegal memory access
  (LI-02 repro, see `DISCIPLINE_RESIDENT_KV_HEADROOM.md`). Weights lane: N/A
  (dense model, no experts). Gem Forge classifies it under
  `CONVERTER_FAMILY:alternate_resource_payment` (`converter_families.py:251-256`).

**Arcane Surge — NOT a dedicated mapping.** It appears only inside Gem Forge's
`CONVERTER_FAMILY:named_buff_grant_and_duration` (`converter_families.py:119-124`):
a temporary modifier field granted for a duration on a trigger condition —
i.e. the compiler treats Arcane Surge as one instance of the generic
named-buff lifecycle primitive (alongside adrenaline/onslaught/fortify/etc.),
not as its own founder-reference gem. The closest dedicated burst-mode gem in
the playbook is **Dying Sun → speculative-width overdrive** (Flask layer).

## 4. Hidden interactions / "game-breaking" findings already mapped

These are the places where measurement *corrected or killed* the sheet's
assumptions — the most valuable output of the exercise:

1. **Acceptance-collapse threshold was mis-calibrated.** Sheet says collapse
   below ~80% acceptance. MEASURED: production runs at 51–56% draft acceptance
   and is at its single-stream optimum. Real collapse metric is marginal round
   cost vs accepted yield — the K-sweep curve IS the boundary (4B collapses
   past K=4, 27B past K=6). Canon law: `GMP_SPECULATIVE_WIDTH_MARGINAL_YIELD.md`
   (T_round(K) = t_fixed + t_step·K, r² 0.996).
2. **Draft Model Over-Inversion has a measured curve.** K=7 is slower than K=6
   on both scales — the vibe became a boundary.
3. **Generosity's failure mode was the wrong reason.** PCIe round-trip is
   negligible (0.018–0.268 ms vs ~3 ms draft step). Real killers: no shipped
   heterogeneous spec-decode (homogeneous-arch constraint) and compute
   inversion (2.1B drafter forward ≈7 ms on the 3080 Ti vs ~2–3 ms on the
   PRO 6000). Side-door kept open: 3080 Ti is fine for async off-loop services
   (embeddings/rerank/tool parsing), not the draft loop.
4. **Discipline → resident-KV headroom law** (first gem with measured boundary
   cases both sides): `max_num_seqs × max_model_len ≤ gpu_kv_pool_tokens`;
   host-offloaded KV does NOT count. Drove the LI-02 decision package.
5. **Red-line target killed honestly.** 550–700 tok/s single-stream is DEAD on
   this rig (K-sweep-calibrated ceiling ~190–325 tok/s at 27B); 1,800–2,500
   aggregate remains OPEN via LI-02 flip (c=5) → short-context profile →
   batched-tokens cadence → replicas.
6. **Awakened/vLLM-0.26 claim not visible.** CLAIMED 8–12% fused-GDN gain is
   neutral-within-noise at 4B; greedy outputs change across versions, so hash
   parity is dead and a statistical quality gate is mandatory for migration.
7. **Design rule:** a NO_ANALOGUE verdict is a first-class result — "an
   isomorphism map with no negative space is not a map — it is marketing"
   (`rig_map.py:18-22`).

Also mapped: Docker→Spell Totem and Workers→Trap proxy execution family
(`PROXY_EXECUTION_DOCKER_AND_WORKERS.md`), Arcanist Brand expert-staging state
machine (`ARCANIST_BRAND_EXPERT_STAGING.md`), Enlighten/BCC reservation
efficiency (`ENLIGHTEN_BCC_RESERVATION_EFFICIENCY.md`).

## 5. Git status (2026-08-07)

Working tree: **clean** on `inference/gem-isomorphism-v1` (7 ahead of `main`).
No stashes. Remote: `git@github.com:Shaximus/semantic_compiler_kernel.git`.

Branches:

- `inference/gem-isomorphism-v1` (current, local only) — the live edge:
  evidence-graded matcher, measured registry, throughput law, dense-27B rig map,
  GMP/Discipline canon docs.
- `main` (local = origin/main) — fully contained in current branch (0 behind).
- `feat/gem-forge` (local + origin) — fully merged (Gem Forge: converter
  families 30.3%→74.1% CONVERTED, composite attribution, pinned RePoE corpus).
- `origin/kestrel/build-optimizer-prototype-v1`,
  `origin/kestrel/founder-reference-enlighten-bcc-v1`,
  `origin/kestrel/founder-reference-gems-v2`,
  `origin/swarm/gem-mapper-hardening-2026-07-24` — **all fully merged** into
  current HEAD (merged at `3c322c3` and later).
- **`kestrel/lab-3cycle` (local + origin) — the ONLY branch with unmerged
  work:** 7 commits not in HEAD. Content: a three-cycle stress harness
  (`Kestrel_Lab_3_Cycle_Report.md`, `compat.py` post-decision consistency/
  privacy hardening wrapper, CI workflow `kestrel-lab.yml`, regression tests).
  Nothing about connectors or web browsing.

**Connectors / web browser work: NOT FOUND.** No branch, commit message, or
file in this repo mentions connectors or a web browser component (the only
"connector" hit is an unrelated term in `translation/structural_resolver.py`).
If that work exists, it lives in a different repo. Note also that the ontology
cites a `moe-precognition/docs/BUILD_SHEET_OMNI_TRIGGER_AURABOT.md` and the
triage cites `fleet_state/INFERENCE_ENGINEER_LOG.md` and receipts under
`/home/shax/Projects/pentarchy/local-inference/` — those repos/paths are the
likely homes for any connector/browser work.

## 6. Connections to inference speed goals

- The sheet's credible targets are re-based on measurement: single-stream
  550–700 tok/s **killed** (real ceiling ~190–325 at 27B; current prod
  126–134 tok/s MEASURED); aggregate 1,800–2,500 **open**, with a gated path
  (LI-02 concurrency flip → short-context profile → Haste cadence sweep →
  Multiple-Totems replicas).
- Biggest single-stream lever per the measured 53–55% draft-time share:
  GMP/DFlash parallel drafting (1.362× achieved, gate 1.4× narrowly missed;
  27B window pending gsm8k quality compare) and the derived **truncated-vocab
  draft head** (triage row 29 — MTP step cost is lm_head-re-read dominated at
  248k vocab; needs drafter training, flagged for a future train lane).
- Prefix KV reuse (Returning Projectiles) is QUEUED as the high-real-world-value
  aggregate win for agentic shared-prefix traffic, landing with vLLM 0.25 —
  with a measured caution (DFlash+prefix acceptance collapse upstream).
- Every lever is gated by the compiler's own hard rule: CLAIMED never silently
  upgrades to MEASURED (`measured.py`), and projections that contradict a
  MEASURED receipt are defects in the projection.
