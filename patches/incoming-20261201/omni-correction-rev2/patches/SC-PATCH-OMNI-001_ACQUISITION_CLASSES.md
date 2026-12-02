# CORRECTION PATCH: SC-PATCH-OMNI-001
## Acquisition Classes — Forced, Donated, and Non-Rivalrous Copy

**Version:** 3.5.0
**Patch Date:** 2026-12-01
**Source:** Shax (Curtis Kingsley) — Reflexion Software
**Status:** AUTHORIZED — framework author correction (chat, 2026-12-01)
**Affects:** SC-OMNI-001, SC-IT-POE-SOUL-EATER-001, SC-LU-GOKU-001, INVARIANT_CATALOG.md
**Applies to originals:** not yet — this patch records the changes; the entries themselves are unchanged until the patch is applied (same procedure as SC-PATCH-DU-001)

---

## 1. THE ERROR

The compiler had two acquisition classes:

- **Forced absorption** — Cell, Buu, Moro, Soul Eater kills. Counterfeit signature (SC-OMNI-001 CLM-OM-005).
- **Donated aggregation** — the Spirit Bomb. Genuine signature.

That split left out a third class, and the gap caused two misclassifications in the 2026-12-01 session:

1. "Mega Man absorption" was read as forced absorption, so Mega Man was filed with Cell and Buu.
2. Persistent learning was read as a Soul Eater stack, as if the game's buff duration and the 3.24 cap were part of the invariant.

Both are wrong. The game's decay timer, buff duration and stack cap are **balance implementations**, not invariants. And acquiring *information* is a different operation from acquiring *power or people*, because information is non-rivalrous: copying it does not remove it from the source.

---

## 2. THE CORRECTED CLASSES

| Class | What moves | Rivalrous? | Source after transfer | Signature | Canon anchor |
|---|---|---|---|---|---|
| **A. Forced absorption** | power / persons | Yes | consumed or captured | Counterfeit (exit blocked) | Cell absorbing 17/18; Buu's absorptions; Soul Eater stacks per kill |
| **B. Donated aggregation** | energy, given by consent | Yes (donor gives a portion) | keeps living, keeps the rest | Genuine (exit open) | Spirit Bomb, Buu saga |
| **C. Non-rivalrous copy** | structure / technique / information | **No** | **keeps everything** | Genuine — nothing is taken | Goku copies the Kamehameha after seeing Master Roshi use it once; Roshi developed it over **50 years** and still has it |

**Test (one line):** *After the transfer, does the source have less?* Yes → A or B (then check consent). No → C.

**Mega Man reclassified:** what Mega Man keeps is the boss's *technique* — information. Under this patch the copy is class C. The way he obtains it in the games (defeating the boss) is a game implementation; the invariant is structure-learning from an opponent, which is the same operation as Goku learning from every opponent (SC-LU-GOKU-001, canon mechanic 3).

---

## 3. PERSISTENCE

Class C acquisitions **persist**. A learned mapping is not a buff with a timer. The Soul Eater timer, decay rate and stack cap (SC-IT-POE-SOUL-EATER-001, nodes 8, 10, 11) belong to the game's balance layer, not to the invariant of learning.

**What the patch does not claim:** that learning is free to the learner. Class C costs the *source* nothing; it still costs the *learner's* substrate — attention, sleep, recovery (RENDERING_OVERHEAD; V7 Part 36.4, Sustainable Output = f(Capacity, Recovery, Environment)). Non-rivalrous to the source ≠ costless to the vessel.

---

## 4. SPECIFIC CHANGES

### 4.1 SC-OMNI-001
- **CLM-OM-005** — append: *"A third class exists: non-rivalrous copy (SC-PATCH-OMNI-001, class C). Copying a technique leaves the source whole and is genuine by construction."*
- **CLM-OM-004** — append: *"A 'Mega Man' reading of the reflection is permitted as class C (information imprint, consistent with CLM-OM-009), not as class A (forced absorption). The payload's source was donated (class B), so the reflection reads as B delivered → C retained."*

### 4.2 SC-IT-POE-SOUL-EATER-001
- In the core thesis, after "NO CAP on stacks", add: *"The stack duration, decay and the 3.24 cap are balance-layer regulators. The SUBSTRATE_TRANSCENDENCE_FAILURE class requires consumption of a **rivalrous** resource (kills, souls, energy, market share). Non-rivalrous acquisition (learning) does not instantiate this class (SC-PATCH-OMNI-001)."*
- Add a residual to the Human scale: *"Persistent learning is not a Soul Eater stack. The human-scale mapping of SOUL → dopamine hit applies to reward-chasing, not to retained knowledge."*

### 4.3 SC-LU-GOKU-001
- **Canon mechanic 4 (Kamehameha)** — add canon precision: *"Roshi developed the Kamehameha over 50 years; Goku reproduced it after seeing it once, as a child."*
- **CLM-GOKU-002** — add: *"Voluntary contribution (class B) and non-rivalrous copy (class C) are both genuine; Goku runs both."*

### 4.4 INVARIANT_CATALOG.md
- Add class **NON_RIVALROUS_ACQUISITION**: *"Structure copied from a source leaves the source whole. Genuine by construction. Persists without a timer. Costs the learner's substrate (Part 36.4), not the source. Distinguished from EXTRACTIVE_COUPLING and SUBSTRATE_TRANSCENDENCE_FAILURE by rivalry: those require a resource the source loses."*

---

## 5. VALIDATION CHECKLIST

- [ ] SC-OMNI-001 CLM-OM-004 and CLM-OM-005 carry the class-C notes
- [ ] SC-IT-POE-SOUL-EATER-001 separates balance-layer regulators from the invariant
- [ ] SC-LU-GOKU-001 says 50 years (not any other figure)
- [ ] INVARIANT_CATALOG.md has NON_RIVALROUS_ACQUISITION
- [ ] Every modified .jsonl still parses as JSON
- [ ] No gate score changes (see §6)

## 6. WHAT THIS PATCH DOES NOT CHANGE

- Gate scores and tiers — unchanged. The classes sharpen definitions; they do not move scores.
- The forced-vs-donated distinction in CLM-OM-005 — kept; class C is added beside it, not in place of it.
- The Soul Eater entry's core finding — uncapped rivalrous consumption with self-replenishing feed still ends in substrate failure.

## 7. CASE NOTE AND CORRECTION — GOKU BLACK (2026-12-01, 23:44)

**Corrected by:** Shax (framework author).

**Withdrawn mapping:** "Black can invade Vegeta's mind and body but not his pride" — misattributed. Black never targeted Vegeta's body; that line is from Vegeta's Majin arc (Babidi), spliced into the source track. The derived claim "what you build yourself can't be stolen (class C in reverse)" is withdrawn as this case's failure mechanism.

**Corrected failure mechanism: operator–vessel mismatch.**
- Zamasu seized Goku's body (class A). The **substrate transferred**: Saiyan cells, combat-hardened physiology, growth potential.
- The **drive did not**. Goku's body never carried pride; it ran on the joy of fighting. Black's pride is Zamasu's divine contempt, imported by the operator. The vessel and the operator run on incompatible drives.
- Goku's growth mechanics were coupled to Goku's drive (openness, learning from opponents — SC-LU-GOKU-001). The seized body keeps the capacity but the new operator cannot run the drive that unlocked it. Vegeta's charge — Black will never think like Goku — names exactly this.

**Invariant (replaces the withdrawn one):**
> **Seizing a substrate transfers capacity, not the drive that built and unlocks it.** Realized capability depends on operator–substrate compatibility; a mismatched operator runs borrowed hardware on a foreign drive, and the seam is observable.

| Scale | Substrate seized | Drive that doesn't transfer | Observable seam |
|---|---|---|---|
| AI | Another model's weights | The training objective/data that shaped them | Behavior off-distribution from the weights' strengths |
| Human | An inherited position or a stolen identity | The experience and motives that earned it | Competence in form, not in judgment |
| Societal | A captured institution | The founding mission that made it work | Institution keeps its machinery, loses its purpose |

**Contrast (built, not seized):** Vegeta's pride and body were built together over a lifetime — no seam between operator and vessel.
**Contrast (Part 23.6 — judge the operation):** Yuta in Gojo's body is the same operation class (A). The sources differ (Gojo already dead; protective purpose) and Gojo's prior consent is unverified, so the case stays open.

## 8. RELATED, SAME SESSION

- **SC-LU-ASHBORN-001** (new, 2026-12-01): Ashborn mapped onto the Lucifer thesis. Its `outputs.correction` field records the correction to an earlier chat summary of Ashborn's canon.
