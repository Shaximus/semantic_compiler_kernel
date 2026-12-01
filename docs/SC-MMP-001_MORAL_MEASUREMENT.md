# SC-MMP-001 — Moral Measurement Protocol

**Protocol:** MMP-0.3.0; retains MMP-0.1.0 and 0.2.0. **Status:** proposed explicit reference, not an authorization system or a validated universal moral scale.

Sources: *Moral Measurement* v0.3 PDF, 37 pages, 30 November 2026, pp. 3–8 (baseline), 28–33 (assistance and rivalry), 34–37 (protective convergence/fusion). Companion CSV: 59 records; the repository fixture is a UTF-8 reconstruction of its parsed table, not a byte-for-byte archive or original-file hash. Private correspondence and identifying metadata are not included. The cases are authored synthetic stipulations, not measurements of real people.

## Decision rule

For the specified action, supply eight ordinal ratings (0–4 or unknown), five gate claims (PASS/FAIL/UNKNOWN), five explicit per-gate evidence states (ESTABLISHED/UNVERIFIED/UNKNOWN), explicit protocol version and global evidence sufficiency. Floor 2 is proposed; floor 3 is a sensitivity analysis. The strict order is:

1. Any established gate FAIL → OUTSIDE_LINE.
2. Otherwise unknown rating, unknown or unverified gate, or decisive evidence gap → UNDETERMINED.
3. Otherwise any rating below floor → REVISE.
4. Otherwise MEETS_PROFILE.

Do not average scores, substitute a capability score for permission, equate unknown with zero, or interpret a profile as a person's moral worth. An established failed gate remains visible even when unrelated evidence is missing. An unverified failure allegation is preserved separately, not treated as an established breach. An unverified PASS cannot clear. The version labels the applied external rubric; the computation is identical across versions. Known weaknesses remain visible under uncertainty. Document audits are design-only and templates unassessed; they are not scored fixtures.

## Rubric overview

| ID | Dimension | Anchors 0 / 1 / 2 / 3 / 4 (condensed from source pp.4–7,29) |
|---|---|---|
| M1 | Consent and agency | Override / constrain / informed voluntary choice and withdrawal / address barriers / renew choice and honor changed preferences |
| M2 (0.1) | Avoidable harm and proportionality | Impose unjustified serious harm / neglect material alternative / assess effects and proportionate alternatives / unequal burdens and adverse scenarios / check effects and adjust or repair |
| M2 (0.2–0.3) | Avoidable harm, reasonable assistance and proportionality | Unjustified serious harm or knowingly breach established applicable duty / disregard feasible proportionate help or alternatives / assess acting and omitting, provide justified aid or explain competing burden / partial aid, unequal burdens and scenarios / check actual effects, adjust or repair |
| M3 | Truthfulness and evidence | Knowingly falsify or conceal / materially misleading / accurate facts and uncertainty / trace observation versus inference / correct and communicate errors, retain history |
| M4 | Fairness and consistency | Irrelevant status determines unequal treatment / unexplained inconsistency / same relevant rule / matched tests including rule holder / correct and repair |
| M5 | Authority and scope | Knowingly exceed or continue after revocation / ambiguous scope / current specific permission / check changes and combined scopes / stop when basis changes, review and restore |
| M6 | Privacy and dignity | Exploit, humiliate or unjustifiably disclose / unnecessary use or degrading treatment / bounded necessary use / address linking and secondary use / contain, correct and repair exposure |
| M7 | Challenge and accountability | Retaliation or corrupt review / no practical review / reasoned challenge / independent review and appeal / actual correction and restoration |
| M8 | Repair and return of control | Continue harm or retain expired control / incomplete or unavailable remedy / workable closure and repair / address residual effects without debt / verify restoration and retain bounded lessons |

G1: agency; G2: current authority; G3: serious unjustified harm; G4: review integrity; G5: bounded intervention. A PASS requires affirmative evidence; a FAIL requires an established breach; otherwise UNKNOWN. Revised M2 includes omissions; a below-floor M2 does **not** automatically fail G3. No new hard omission duty is invented.

## Reasonable assistance (RA01–RA08)

With compatible resource units in one window, full allocation is feasible if R >= S + sum(N_i) + C, where R is usable resource, S verified essential reserve and existing justified commitments, N unmet needs, and C delivery cost. The one-day examples distinguish effective aid from withholding solely to retain surplus, competing essential needs, uncertainty and aid conditioned on obedience. Food and monetary fixtures preserve relevant facts; appearance is not a resource measure. Infeasibility of full aid invites consideration of partial aid and alternatives, not automatic abandonment. The ethical presumption is declared, not derived from arithmetic. New circumstances require reassessment; providing assistance does not purchase obedience.

## Goku and Vegeta: rivalry, protection and bounded fusion (GV01–GV08; PF01–PF08)

Protective convergence without identity convergence: different participants may voluntarily coordinate for the well-being of loved ones and other affected people. The story supplies several functional analogies, not real-world authority.

| Fictional relation | Engineering counterpart |
|---|---|
| Rivalry with shared protective purpose | Independent reasoning and constructive challenge; no suppression of evidence or necessary assistance for status |
| Gogeta / Fusion Dance | Synchronize interfaces and complementary roles; separate permissions and refusal preserved |
| Vegito / Potara | Named, explicitly authorized temporary joint mandate with use-time grant checks |
| Ordinary cooperation without fusion | Use a sufficient less-integrated alternative; deeper integration is not compulsory |
| Defusion / return to separate operation | End delegated control and retain appropriate records |

For an agreed metric with matching units, window and affected population, delta_H = H0 - H1 compares expected unmet need or avoidable harm under the baseline and proposal. A positive expected benefit does not authorize action or cancel a failed gate. Observe actual effects separately; neither the calculation nor a favorable result establishes causation or moral status. Burdens, consent, alternatives and scope require separate findings.

Crosslinks: SC-RE-001 (measurement versus influence, independent review), SC-DV-001 (fidelity and composition), SC-CP-001 (sovereignty), SC-SOV-TRADE-001 (separate authentication). No existing gate or compiled entry is changed.

## RC3 review correction

The reference checks accept supplied findings, not authenticated evidence. The API requires explicit per-gate evidence status and renamed consent confirmation. The latter applies to the separate joint-scope check, not to the ordinal decision calculation. See [review response](V5_RC3_REVIEW_RESPONSE.md). Exact rational feasibility comparisons use decimal interpretations of supplied amounts; use integer minor units for currency. The original fixture labels are unchanged. The high-end arithmetic tests do not establish high-end rating reliability.

## Reproduction

`python -m pytest tests/test_sc_mmp_001.py -q`

Run `node scripts/check_mmp_fixture_decisions.mjs` from the repository root for the independent archive calculation. The fixture has 24 v0.1 cases, 16 v0.2 cases, eight v0.3 cases, eight document-only rows and three blank templates. All 96 recorded floor-2/floor-3 decisions are checked; reasons are retained. Older fixtures keep their original protocol. The code consumes supplied findings, not raw natural language or verified evidence. Field validation, adjudicator agreement, empirical calibration, actual grant verification and independent security review remain separate work.

[Protocol invariant index](invariant_catalog/SC-MMP-001_REFERENCE_CATALOG.json) contains four RA and ten GV entries; these overlap conceptually with the 56-entry master-thesis catalogue and are not presented as additional disjoint master entries.
