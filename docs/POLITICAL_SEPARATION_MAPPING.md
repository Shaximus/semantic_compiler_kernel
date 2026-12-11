# Geophysics ↔ Political-Structure Mapping Family (POLI_001..POLI_005)

**Author of the mapping (translator):** Curtis Kingsley
**Compiler pass:** Hannah arm, 2026-08-24
**Registry:** `registry/political_separation.py` (POLI_001..POLI_005, COL_006..COL_008,
gated disanalogies), `registry/negative_samples.py` (NEG_016)
**Tests:** `tests/test_political_separation_isomorphism.py`
**Source research:** `research/nature_ontology/03_fault_mechanics.md`
(divergent-margin finding inherited via COL_001 → `01_divergent_boundaries.md`)
**Status:** additive. Nothing pre-existing (COSMO_\*, COL_001..005, NEG_015) is modified.

---

## 1. Political-neutrality statement

**This family maps structure only.** No mapping endorses or condemns any secession
movement, past or present. No mapping predicts any outcome — occurrence, timing,
success, failure — for any real polity. The contemporary movements named in the
translator's brief (Alberta's grievance, Quebec's sovereignty movement) appear in
this document and in the module docstring **as attribution of the brief only**, and
appear in **no mapping field**; a test enforces this. The single named polity inside
a mapping — Czechoslovakia, 1993 — is a completed historical event used as an
anchor, in the house style of COSMO_017's 1915/1974 anchor. An anchor is not a
forecast. A mapping that reads as a political forecast fails
`validate_political_mapping()` and is recorded as a negative sample (NEG_016, §6).

---

## 2. The translated claim, and what the source domain actually supports

> Tectonic plate separation and political secession are the same mechanism. Build
> enough pressure and it happens.

The source research splits this into two claims with opposite fates:

| half | content | fate in the source domain |
|---|---|---|
| **Budget** | locked interfaces under continuous forcing accumulate deficit linearly; eventual release is bounded by the deficit | **ESTABLISHED** — elastic rebound (Reid 1910); Carrizo has banked ~5.7 m since 1857, matching the 5.3 ± 1.4 m that 1857 released |
| **Schedule** | therefore the longer the quiet, the more imminent the event | **REFUTED** — seismic gap hypothesis failed prospective tests (Kagan & Jackson 1991; Rong et al. 2003); Parkfield missed its 95% window by eleven years (Bakun et al. 2005); time-predictable model failed direct measurement (Murray & Segall 2002) |

So the family carries the budget structure only. "And it happens" — the occurrence
claim — is **COL_006**, an open collision for the translator (§5). The schedule
refutation travels as the **mandatory companion POLI_005**: `get_political_mapping_with_companions()`
will not hand out POLI_001 or POLI_003 without it, so the family cannot be
cherry-picked down to the half that flatters an argument. This mirrors SEIS_006's
role in the source research: *the falsification travels with the claim or neither ships.*

One more correction imported from the source (§0, §6 there): creeping faults are
not safe because they "vent often" — small events are energetically irrelevant
(a factor ~32 budget shortfall per three magnitude units). They are safe because
**aseismic creep accommodates the motion so strain is never stored**. The
transferable insight is *"stay in motion so there is nothing to vent"*, and
POLI_002 carries exactly that corrected form.

---

## 3. The accepted members, each confidence justified

Classification is conservative throughout: **four of five members are
HEURISTIC_METAPHOR**, one is STRUCTURAL_ANALOGY, nothing is near
MATERIAL_IDENTITY, and the family ceiling is 0.60 (below the COSMO family's 0.65
ceiling — this family's target quantity is not even conserved).

### POLI_001 — Locked interface = federation with no autonomy mechanism
**HEURISTIC_METAPHOR · 0.45**

Accumulation under continued forcing with no release path. Preserved: forcing
continues regardless of interface response; a no-release-path interface stores
what it refuses to accommodate; silence at a loaded interface is storage, not
resolution; telling quiet-because-accommodating from quiet-because-locked
requires measuring the forcing, not counting events.

*Why 0.45 and not more:* the accumulation structure is the ESTABLISHED half of
the source, but the target store is unmeasurable, non-conserved, and
actor-constructed, so the shared structure cannot be load-bearing — it survives
as a prompt to check whether a quiet system is quiet because unloaded or quiet
because locked. Compare SEIS_001 (AGENT target) at 0.6: the NATIONAL target adds
constructed stress and organised demobilisation, which cut deeper.

### POLI_002 — Aseismic creep = devolution / asymmetric federalism
**HEURISTIC_METAPHOR · 0.45**

Continuous small accommodation instead of a single rupture event. Preserved:
same drive, different constitutive response — accommodation *prevents*
accumulation rather than releasing it; small visible adjustments are tracers of
the safe regime, not its mechanism; accommodation is conditional, not immunity
(locked patches persist inside accommodating systems).

*Why 0.45:* carries the most transfer-worthy content in the family (the
corrected "stay in motion" lesson), but the accommodation mechanisms are
disjoint — imposed mineralogy vs negotiated, revocable, contested institutional
design — and the target adds a feedback the source lacks entirely: accommodation
that is resented can generate new grievance. Rock does not resent creep.

### POLI_003 — Rupture = secession event
**HEURISTIC_METAPHOR · 0.35 — the weakest member, deliberately**

Preserved: release, where it occurs, is discontinuous relative to the
accumulation timescale; the scale of what *can* be expressed at rupture reflects
what accumulated — an upper-bound accounting claim only, conditional on the
store still existing; release is partial in both domains ("pays it all out in
one event" overstates even earthquakes — seismic efficiency is well under ~10%,
and afterslip recovers deficit aseismically).

*Why 0.35:* the specified component was "magnitude as a function of accumulated
unreleased differential" — and that function does not exist on the target side,
because there is no conservation law (COL_007, §5). Only the
discontinuity-of-expression and partial-release shapes survive. A shape
observation, not a mechanism, and the confidence says so.

### POLI_004 — Divergent margin = new-institution formation at the separation boundary
**HEURISTIC_METAPHOR · 0.45**

Czechoslovakia 1993 produced two functioning states; separation as a site of
construction, not only loss. Preserved: separation is a locus of construction in
both domains; the **site/engine distinction** holds in both domains —
construction is visible at the margin while the force budget driving separation
lies elsewhere (COL_001's finding, inherited as COL_008); what forms at the
margin is functioning structure, generative as a *phase* of a circulation, not
as its driver.

*Why 0.45:* the 1993 anchor is checkable history, but the construction
mechanisms are disjoint — mantle upwelling makes genuinely new material, while
successor-state institutions are predominantly *partitioned inheritance* (the
1993 successors already ran republic-level institutions). One anchor is not a
scaling law: the mapping may not be quoted as evidence about any other
separation.

### POLI_005 — The mandatory companion: the "overdue rupture" fallacy
**STRUCTURAL_ANALOGY · 0.60 — the family's one structural member**

Storage accounting does not license timing prediction. The family may carry
"pressure accumulates" and may **not** carry "therefore rupture is imminent" or
any timing prediction for any polity. Preserved: budget and schedule are
separate claims with separate evidence standards; the schedule claim failed
*where statistical power was greatest* (40+ M≥7 events per decade against a
well-defined Poisson null) — importing it into a weaker-statistics domain is
strictly less defensible; a mapping family must travel with its own refutation.

*Why STRUCTURAL_ANALOGY at 0.60:* what transfers is epistemic structure, not
physical mechanism — the separation of a budget claim from a schedule claim, and
the empirical failure of the schedule half, is the same argument shape in both
domains. Mirrors SEIS_006 (0.65), shaved to 0.60 because the target-side
statistics cannot even state the null the source-side refutation used. Its own
residuals note the protective inversion also overclaims: "no rupture is ever
foreseeable" is itself a schedule claim.

---

## 4. The severe residuals, stated plainly

Every member carries populated `residual_mismatches` (tests require ≥3 each).
The family-level mismatches, as required, verbatim in spirit:

- **Plates have no preferences, elites, media, or identity entrepreneurs.**
  Political grievance is constructed, amplified, and contested by interested
  actors; strain is not. A strain gauge does not change strain by reporting it.
- **Political stress is not measured in MPa.** No instrument, no unit, no
  approximately constant forcing rate analogous to 34 mm/yr.
- **There is no conservation law and no forcing constant.** Stored grievance is
  not a conserved quantity; the budget cross-check that validates the source
  claim (banked deficit vs released slip) has no political analog.
- **Actors can DEMOBILISE, which rock cannot — the sharpest mismatch.** The
  target store can be dismantled from inside without any release event.
  Elastic strain persists until slip; grievance can simply be stood down.
- **Locking vs creeping is constitutive, not chosen** (imposed mineralogy);
  a federation's accommodation regime is chosen, contested, and reversible —
  the single most important disanalogy for any agentic transfer.

### The correspondence gate was used (requirement 2)

Each residual that functions as a disanalogy is backed by a `Disanalogy` record
in `POLITICAL_SEPARATION_DISANALOGIES`, with **both elements named and actually
corresponding**, and each passes `validate_disanalogy()` with zero warnings
(test-enforced, with negative controls confirming the gate can fail). The
pairings, to make the NEG_015 discipline visible:

| mapping | property | source element | target element |
|---|---|---|---|
| POLI_001 | conservation of the stored quantity | elastic strain energy (the store) | accumulated grievance (the store) |
| POLI_001 | constant, measurable loading rate | plate-motion forcing (~34 mm/yr) | structural forcing on the federation |
| POLI_002 | regime fixed by material constitution | fault-zone frictional constitution | the federation's accommodation regime |
| POLI_003 | magnitude determined by the deficit | coseismic slip (checkable release) | scale of the secession event |
| POLI_004 | creation of genuinely new material | new crust from mantle upwelling | successor-state institutions |

Store is compared to store, forcing to forcing, release to release. No
disanalogy compares the target's container against the source's actor — the
NEG_015 error (a rejection resting on a defective premise is itself a defect)
is not repeated here.

---

## 5. Collisions — everything that does not hold, recorded, not silently rejected

All three are **OPEN**, resolution authority: **translator**. Ids continue from
the shipped defaults (COL_001..005, untouched). Registry access:
`political_collision_registry()` returns defaults + family, assembled through
the registry's own `add()` path.

### COL_006 (POLI_001) — "Build enough pressure and it happens."
**Contact point:** *"and it happens" — occurrence is not entailed by accumulation
in either domain.* The source supports only the accounting half; the
occurrence/schedule half was refuted in the source domain itself, and the
target-side store is not even conserved. **Repair route:** re-scope to "build
enough pressure and the *scale* of any eventual rupture grows — whether and when
remain unentailed, and the store may be dismantled before any rupture." The
family encodes that scoping as POLI_001 + mandatory POLI_005.

### COL_007 (POLI_003) — "Rupture magnitude is a function of accumulated unreleased differential."
**Contact point:** *the stored quantity is conserved in rock but annihilable and
manufacturable in polities — magnitude-from-accounting needs a conservation law
the target lacks.* Even in the source, release is partial (efficiency <~10%,
afterslip). **Repair route:** upper-bound, conditional form only — accumulated
differential bounds what *can* be expressed *if* rupture occurs while the store
persists; it neither guarantees rupture nor fixes its size. The stronger
functional claim stays out of the registry unless the translator supplies a
target-side conservation argument.

### COL_008 (POLI_004) — "Separation itself is the generative force."
**Contact point:** *the separation boundary is the construction SITE, not the
construction ENGINE — in both domains the driver lies elsewhere.* Inherited from
COL_001 (ridges are largely passive; slab pull dominates the driving-force
budget ~10x; area created balances area destroyed), and it transfers in full:
successor institutions are largely partitioned inheritance, and the forces
driving separation lie outside the margin. **Repair route:** carry COL_001's
repair across — separation is the generative *phase* of a larger circulation.

---

## 6. Rejected outright — the negative sample

**NEG_016 — `political_forecast_overclaim`.** The forecast form: *"pressure has
been building in \<polity\> for decades; by the tectonic mapping, secession is now
imminent."* Rejected on two independent grounds: (1) the timing inference is
refuted **in the source domain** — storage gives the size of the eventual
invoice, not the due date, even for rock — and importing it into a domain with
weaker statistics and a non-conserved store is strictly less defensible; (2)
attaching the mapping to a named real polity converts a structural analogy into
a political forecast, violating the neutrality requirement. Violated law:
`calibrated_uncertainty`. Positive alternative: quote the budget structure only,
retrieved with its companion via `get_political_mapping_with_companions()`.

Per the compiler's own standard, a rejected component recorded as a collision or
negative sample is a **successful outcome**, not a loss: three collisions and
one negative sample is this family working as designed.

---

## 7. Enforcement machinery

- `validate_political_mapping()` — `validate_mapping()` plus two family-specific
  gates: `TIMING_CLAIM_FORBIDDEN` (unnegated "imminent / overdue / inevitable /
  will secede…" anywhere in a mapping's fields) and `NEUTRALITY_VIOLATION`
  (endorsement/condemnation vocabulary). Negative controls in the tests confirm
  both gates actually fire.
- `MANDATORY_COMPANIONS` + `get_political_mapping_with_companions()` — POLI_001
  and POLI_003 are never handed out without POLI_005.
- Tests (41): validation clean for all members; residuals populated (≥3 each) and
  containing the required severe mismatches verbatim (demobilise, conservation,
  constructed, MPa, preferences/elites/media, constitutive); id uniqueness within
  the family and against the COSMO table; conservative classing (≥4
  HEURISTIC_METAPHOR, no MATERIAL_IDENTITY, ceiling 0.60, POLI_003 the floor);
  no member encodes a timing claim; all disanalogies pass the correspondence
  gate; collisions OPEN with named contact points and repair routes; COL_001..005
  and NEG_015 untouched; no live movement named in any mapping field.

## 8. Test counts

Run from the repo root (`/home/shax/Apps/semantic_compiler`) with the project
venv — from there the whole suite collects cleanly and no `--ignore` was needed.
(The known `tests/expansion/` import-root failures — `from expansion.…` instead
of `semantic_compiler.expansion.…` — reproduce only when pytest runs from the
parent directory; they are pre-existing and were not touched.)

- **Before:** 364 passed, 0 failed.
- **After:** 405 passed, 0 failed (+41 family tests).
- TDD order observed: tests written first and observed failing
  (`ModuleNotFoundError: semantic_compiler.registry.political_separation`),
  then implementation, then green. One intermediate red (POLI_004/POLI_005
  citations lacked the literal word "confidence") was fixed in the
  implementation, not by weakening the test.
