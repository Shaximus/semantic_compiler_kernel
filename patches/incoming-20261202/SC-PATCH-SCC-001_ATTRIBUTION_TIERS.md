# CORRECTION PATCH: SC-PATCH-SCC-001
## Attribution Tiers, Presence-Only Tells, and Impersonation

**Version:** 3.5.0 · **Date:** 2026-12-02 · **Source:** Shax (Curtis Kingsley) — Reflexion Software
**Status:** AUTHORIZED — framework author (chat, 2026-12-02, 01:19–01:26)
**Affects:** SC-SCC-001 (Symbiotic Consent Classifier); SC-CONSENT-001 (reference only); DIVINE_INTERVENTION_AS_CROSS_LAYER_WRITE_OPERATION.md §2 (reconciliation)
**Applies to originals:** not yet — record of changes (SC-PATCH-DU-001 procedure). No scores change.

---

## 1. Source observations (preserved as stated)

- Shax: entities can be told apart by how they message and interact, once a strong enough pattern and relationship has been built over time — trust and judgment over pattern consistency.
- Shax: the Goa'uld operate on the same plane as everyone else; it is the outside observer who cannot tell whether the parasite or the vessel is acting.
- Shax: witnesses can see the symbiote placed into the vessel, so they have no doubt about what is acting; and simply knowing symbiotes exist changes what observers consider.

## 2. Attribution tiers (strongest first)

| Tier | Evidence | SCC-001 layer it maps to | What it can establish |
|---|---|---|---|
| T1 Witnessed write | Insertion observed; chain of custody | Deterministic rules on **verified grants** | Who/what is acting — no inference |
| T2 Known mechanism | Observer knows hosting exists | Prior / base-rate setting | Raises the prior that an anomaly is hosting rather than noise |
| T3 Tells and pattern | Behavioral signature, drift from baseline, long-run consistency | Advisory ML (can only restrict) | Probabilistic attribution; spoofable |

Rule: a lower tier never overrides a higher one. T3 can route a case to verification; it cannot grant or confirm consent.

## 3. Correction A — tells detect presence, not class

Canon: Goa'uld and Tok'ra share the observable tells (glowing eyes, doubled voice; naquadah sensing). A feature that fires for both COERCIVE and CONSENSUAL integrations has no discriminative value for consent.

> **Presence features route to verification; they never move a case toward COERCIVE or CONSENSUAL.**

Implementation note for SC-SCC-001: tag each advisory feature `discriminates: {presence | class}`. Only `class` features may contribute to the restrict-only advisory score; `presence` features may only change UNKNOWN → NEEDS_VERIFICATION.

## 4. Correction B — impersonation defeats pattern trust

SCC-001's temporal-shift feature detects behavior drifting from a baseline. An operator that reproduces the vessel's established baseline produces no drift.

> **Absence of drift is not evidence of consent. "No drift detected" stays UNKNOWN.**

This is the same attack the Goa'uld run in canon: they wear the face, voice and history that outside trust is built on. Pattern trust is real evidence (Shax's observation stands), but it is T3: strongest against an operator that cannot or does not mimic the baseline, weakest against one that can.

## 5. Reconciliation — the Divine Intervention paper (§2, unattributability corollary)

**Original corollary:** the operator of an intervention can never be identified from inside the intervened layer — only the operation class can.

**Refined (2026-12-02):**
- **Operation class** — always identifiable from effects.
- **Operator** — identifiable from inside only by (T1) witnessed write / provenance, or (T3) a long-run interaction pattern built over time. T3 attribution is probabilistic and spoofable by an operator that mimics the expected pattern.
- **Same-plane vs cross-layer:** the Blindness Principle concerns the layer under substrate control (the host). Observers on the same plane (peers of the host) face an **impersonation** problem, not a blindness problem.
- **Overreach check (kept):** a frame that claims, from inside, to *be* the operator without T1 evidence exceeds what the layer can know — the false-god signature (Goa'uld naming themselves Ra, Apophis, Anubis).

## 6. Specific changes

- **SC-SCC-001:** add §2 tier table to the spec; add `discriminates` tag to the six advisory features; add rule "no drift ≠ consent"; add claim:
  > CLM-SCC-ATTR-01 (STRUCTURAL_ANALOGY, 0.8): Observable tells shared across classes establish operator presence, not operator type; class requires T1 provenance or a long-run pattern that the operator cannot reproduce.
- **Divine Intervention paper §2:** append the refined corollary (§5 above) as a 2026-12-02 revision note; keep the original text.

## 7. Checklist
- [ ] SC-SCC-001 spec carries the tier table and both corrections
- [ ] Advisory features tagged presence/class; presence features cannot move the score
- [ ] Test: a trace with no drift and no verified grant returns UNKNOWN
- [ ] Test: a trace whose only signal is a presence feature returns NEEDS_VERIFICATION, not COERCIVE
- [ ] DI paper carries the revision note
- [ ] No score changes
