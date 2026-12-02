# CORRECTION PATCH: SC-PATCH-P35-001
## Part 35 Extension — Consent Renewal and the Dependency Flag

**Version:** 3.5.0
**Patch Date:** 2026-12-01
**Source:** Shax (Curtis Kingsley) — Reflexion Software
**Status:** AUTHORIZED — framework author (chat, 2026-12-01)
**Affects:** CURTIS_THEOLOGICAL_MAP_UNIFIED_V7.md Part 35 (The Exit and Consent Standard); SC-LU-SAO-KIRITO-001; SC-SB-001 discriminators
**Origin:** external-model reading of a Kirito track, checked against the compiler; only the two pieces not already covered are added
**Applies to originals:** not yet — record of changes, same procedure as SC-PATCH-DU-001

---

## 1. THE GAP

Part 35 grades the **quality of an exit** (Open / Conditional / Captive / Illusory). It does not say what happens to consent when the **terms of the system change** after someone joins. Aincrad is the case: players consented to a game (S₀); Kayaba changed it into a death game (S₁) and removed logout. Part 23 already rules that a counterfeit; Part 35 needs the general rule.

Already covered elsewhere and **not** repeated here: exit removal (Part 35 Captive), hidden punishment (Part 35 Illusory), administrative vs moral authority (Part 31.2), the black-coat isolation reading (SC-LU-SAO-KIRITO-001 DISPLAY / RENDERING_OVERHEAD / WASTE_REMOVAL).

---

## 2. ADDITION A — CONSENT RENEWAL

> **Consent to a system does not carry over a material change to its terms.**
> Consent(S₀) ⇏ Consent(S₁)

**Material change:** any change to the participant's risk, cost, exit, identity or the use made of them that a reasonable participant would weigh in deciding to join.

**Rule:** after a material change, the system must (a) disclose it and (b) obtain renewed agreement or offer an exit on the **original** terms. Continued presence without one of these is not consent.

| Exit type after the change | Assessment |
|---|---|
| Change disclosed, renewed agreement sought, original-terms exit available | Strong — consent renewed |
| Change disclosed, exit available but now costlier than at entry | Conditional — examine whether the new cost is proportionate |
| Change disclosed, no exit | Captive |
| Change undisclosed | Illusory, regardless of exit availability |

---

## 3. ADDITION B — THE DEPENDENCY FLAG

> **Participation is not consent when withdrawal has been made impossible or ruinous.**
> Participation ⇏ Consent

**Flag:** any system that cites a participant's continued presence, reliance or dependency as evidence of their agreement.

**Test:** *If leaving became free and safe tomorrow, would the system still claim this person agrees?* If the claim depends on the exit being blocked or costly, the flag fires.

Matches SC-SB-001's counterfeit discriminators (exit blocked; uncoupled competence falls) and gives them a one-line audit question.

---

## 4. ADDITION C — NOTATION FIX (EFUEL stage alignment)

The external reading labelled Kirito's "Solidarity" stage as *max U subject to R = 1*. In EFUEL-001 that formula is **Stage II (discipline)**. If solidarity is meant as Stage III, the others' welfare must be part of U itself, not only a constraint on it. Recorded so future Kirito annotations use EFUEL's stages consistently.

---

## 5. SPECIFIC CHANGES

### 5.1 V7 Part 35 — append after the exit-type table
> **Consent renewal (SC-PATCH-P35-001):** Consent to a system does not carry over a material change to its terms. After a material change the system must disclose it and either obtain renewed agreement or offer exit on the original terms. **Dependency flag:** a system that treats continued presence or reliance as evidence of agreement fails the test unless the claim would hold with a free, safe exit.

### 5.2 SC-LU-SAO-KIRITO-001 — add claim
> CLM-SAO-KIRITO-03 (ISOMORPHIC_INVARIANT, 0.9): Aincrad's conversion from game to death game is a material change without renewed consent. The players' continued participation is not consent because exit was removed. Preserved across AI (terms-of-service changes applied to locked-in users), human (a relationship whose terms change after dependence forms), societal (emergency powers extended without renewed mandate).

### 5.3 SC-SB-001 — add to the discriminator table
> Row **Consent after change** — Counterfeit: terms changed, presence treated as agreement. Genuine: change disclosed, renewed agreement or original-terms exit offered.

---

## 6. VALIDATION CHECKLIST
- [ ] Part 35 carries the consent-renewal rule and dependency flag
- [ ] SC-LU-SAO-KIRITO-001 has CLM-SAO-KIRITO-03; JSON still parses
- [ ] SC-SB-001 discriminator table has the new row
- [ ] No gate score changes

## 7. WHAT THIS PATCH DOES NOT CHANGE
Scores, tiers, the four existing exit types, and the SAO lineup's 8/8 exit-sovereignty result.
