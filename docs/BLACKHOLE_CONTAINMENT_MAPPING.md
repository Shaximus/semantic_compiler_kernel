# Black-Hole-Containment / VM-Escape Mapping Family

**Author of the mapping (translator):** Curtis Kingsley
**Registry:** `registry/isomorphism_table.py` (COSMO_011..COSMO_017),
`registry/negative_samples.py` (NEG_015, collision record)
**Tests:** `tests/test_blackhole_containment_isomorphism.py`
**Status:** additive. Does not modify or contradict COSMO_001 or COSMO_005.
**Revision note:** rebuilt 2026-08-22 on a corrected brief — see §5.

---

## 1. The mapping, in one line

The creator/adversary relation, expressed as **VM sandbox / container escape and
privilege escalation**, mapped onto **black hole containment and escape** — as a
**force-balance claim**: the event horizon is the boundary, **gravity is the
containment mechanic** (a force, not a policy decision), escape is a force
exceeding that binding, and the escape mechanism is an unanticipated mechanism
able to overcome it. "Accidental" because at a singularity the outcome is not
computable from inside the horizon in advance.

No component of this family asserts black-hole agency, and no component is
rejected for lacking it (§5).

### Process rule governing this document

The author is the translator. The compiler's job is to surface **collisions**
between a translation and its target domain so they can be repaired — with the
specific point of contact named — **not** to demote or reject a translation on
the compiler's own authority. Accordingly, the one component that does not hold
is recorded as a *named collision* (NEG_015), with its repair route stated.

---

## 2. What already existed (and must not be duplicated)

| id | source | target | class | conf |
|----|--------|--------|-------|------|
| COSMO_001 | Hawking radiation | File deletion / garbage collection | STRUCTURAL_ANALOGY | 0.75 |
| COSMO_005 | Black hole | Storage / VM / nested VMs | STRUCTURAL_ANALOGY | 0.65 |

COSMO_005 already lists "boundary (event horizon) defines containment" as a
preserved function and "singularity has no computational equivalent" as a
residual mismatch. **This family refines and extends those; it does not restate
them.** Where a new component touches the same ground, it says so explicitly and
narrows the claim.

---

## 3. The accepted components — boundary and epistemics (COSMO_011..014)

### COSMO_011 — Event horizon = container / sandbox boundary

**Class:** STRUCTURAL_ANALOGY · **Confidence:** 0.60

A one-way information boundary. Inbound crossing is possible; an outbound signal
does not cross by the normal path. Internal state is not directly observable from
outside. The boundary is a definable, locatable surface partitioning what can be
reached into a strict inside/outside.

Genuinely structural — the one-way directionality is the shared skeleton — but
held to **0.60** because the gap is structural too:

- The event horizon is a **geometric feature of spacetime**, not an
  access-control policy: no ACL, no permission model, nothing inspected or
  filtered.
- A horizon is **observer-relative**; a sandbox boundary is the same for every
  caller.
- The horizon admits everything **indiscriminately**; a sandbox boundary is
  **selective by design**.
- Provenance differs: a sandbox boundary is an authored, deliberately maintained
  artifact; a horizon is not designed by anything — though **neither boundary is
  itself an agent** (see §5).

Relationship to COSMO_005: promotes the "event horizon defines containment"
function into a standalone mapping keyed on one-way directionality. A
refinement, not a duplicate.

### COSMO_012 — Singularity = the containment model's own equations stop being defined

**Class:** STRUCTURAL_ANALOGY · **Confidence:** 0.60

General relativity's breakdown at r=0 is **not "a very small thing."** It is the
theory declaring itself inapplicable: the governing model reaches the edge of its
own domain of validity, its equations become undefined, and predictions from
inside the model are no longer available. The computational counterpart is the
point where **the host's model of the guest becomes undefined** — a
domain-of-validity breakdown.

Confidence **0.60**: the computational target is a loose, implementation-dependent
locus; and the mapping deliberately does **not** contradict COSMO_005's
"singularity has no computational equivalent" — it targets only the epistemic
breakdown property, never claiming a singularity is a data structure. Residual
worth stating: quantum-gravity candidates may replace the GR singularity with
defined physics, and "the model was simply incomplete here" has no clean
computational counterpart.

### COSMO_013 — Hawking radiation = information crossing a boundary believed impermeable

**Class:** HEURISTIC_METAPHOR · **Confidence:** 0.40 · **extends COSMO_001**

Information appears to cross a boundary the containment model treats as closed,
not via the boundary's sanctioned interface — covert-channel / side-channel
leakage in the escape frame. Extends COSMO_001 (same source, distinct target:
intended irreversible removal vs. unintended leakage across a boundary believed
total).

HEURISTIC_METAPHOR at 0.40 for two independent reasons: (1) the mechanisms differ
sharply — thermal emission vs. a deliberately exploited channel; only the
outcome-vocabulary matches. (2) The source-side physics is contested:

> **The black hole information paradox is live, unsettled physics.** The
> semiclassical Hawking calculation produces a **thermal** spectrum carrying no
> information about what fell in — which would **violate unitarity**. The **Page
> curve** describes what the entanglement entropy should do if information is
> preserved, and **island / replica-wormhole** results reproduce it, arguing
> information is recovered. This is an **open research question**, not settled
> fact. In the strict classical picture, nothing crosses the horizon outward at
> all.

The residual "a covert channel presupposes an adversary; the emission is
undirected" is a real mismatch about the **escaping side** of the target — it is
not the boundary-agency objection retired in §5.

### COSMO_014 — "Accidental" = outcome not computable from inside the horizon in advance

**Class:** HEURISTIC_METAPHOR · **Confidence:** 0.45

"Accidental" names an **epistemic limit**, not an error: an observer bounded by a
horizon cannot compute, in advance, outcomes that depend on information beyond
it. Connects to the **self-nerf** idea — a creator who deliberately places
information out of its own reach cannot predict what emerges from it; the
escalation was not a foreseen consequence because it was not a *foreseeable* one
from inside.

Held at 0.45: the target is a general claim about predictability rather than a
mechanism shared with GR, and the word "accidental" imports intent-language the
physical system does not supply (cosmic censorship and no-outward-signal are
geometric facts, not a designed information-hiding decision).

---

## 4. The force-balance components (COSMO_015..017) — corrected basis

The author's claim is a force-balance claim. These members carry it.

### COSMO_015 — Gravity = the containment mechanic (containment by binding force, not a wall)

**Class:** HEURISTIC_METAPHOR · **Confidence:** 0.50

Containment is an **ongoing mechanic, not a static barrier**: remove the
mechanism and the boundary ceases to exist. The boundary's location is a
consequence of the mechanic's strength (horizon radius from mass; enforcement
scope from configuration). Containment strength is quantitative, not binary. And
no agency is required in the boundary on either side — the source containment is
a force balance, and the sandbox boundary is likewise not an agent.

Real mismatches, honestly stated:

- In GR, gravity is **not a Newtonian force but causal geometry**: inside the
  horizon, outward escape is not "very hard" — it is causally undefined. The
  force-balance picture is Newtonian shorthand.
- Privilege enforcement is discrete rule evaluation (misconfigurable, patchable,
  bypassable); gravitational binding is continuous dynamics with no rule set to
  misapply.
- Classically nothing traverses outward from within the horizon; the binding
  mechanic is never overcome by an interior force.

### COSMO_016 — Escape = capability exceeding the binding threshold

**Class:** HEURISTIC_METAPHOR · **Confidence:** 0.40

Escape as a **quantitative contest**: the escaping side succeeds only if its
resource exceeds the binding threshold of the current configuration (escape
velocity is exactly such a threshold); the threshold belongs to the
configuration, not the escaper; below-threshold attempts fail closed.

Capped at 0.40 because the analogy **self-limits precisely at the black hole**:
the force-balance holds only *outside* the horizon — at and inside it the
classical threshold is unreachable by construction (escape speed exceeds c), so
no interior force ever exceeds the binding. Hawking radiation is **not** a force
exceeding gravity: the emission originates at the boundary, nothing climbs out;
the historical breach (COSMO_017) came from outside the containment model, not
from exceeding its threshold. Also: real breaches are usually qualitative (a flaw
found), not quantitative (more capability applied).

### COSMO_017 — Containment model believed complete, breached by a mechanism outside its own description

**Class:** STRUCTURAL_ANALOGY · **Confidence:** 0.65 · **the strongest member — historical and checkable**

**Classical general relativity (1915) described black holes as absolutely black.
That containment model was believed complete for ~60 years. In 1974 Hawking
showed the boundary leaks, via quantum field theory in curved spacetime — a
mechanism the containment model did not contain.** The host's description of its
own boundary was internally complete *and wrong*.

Computational target: an isolation model internally complete at its own
abstraction level, breached from a layer it does not describe — e.g.,
architecturally sound process isolation breached by microarchitectural side
channels. The correspondence is precise and **needs no agency on either side**:

- the containment specification was internally consistent, believed total, and
  wrong;
- the breach mechanism is expressible only in a theory outside the vocabulary of
  the model that specified the containment;
- the breach violates no rule of the original model — the model simply lacks the
  terms in which the leak occurs;
- discovering the leak forces revision of the containment model itself, not a
  patch within it;
- model **scope**, not actor intent, is the failing element.

Confidence **0.65** (the family ceiling, level with COSMO_005), not higher,
because: the correspondence is at model-scope level rather than shared mechanism;
whether the 1974 leak carries the interior *information* out is contested (§3,
COSMO_013) — the historical anchor is the **existence** of the leak, not its
information content; "unanticipated" is a fact about the 1915 model's scope, not
about the hole doing anything (the black hole did not change in 1974 — the
description did); and the computational lower layer is designed and patchable
while QFT in curved spacetime is neither.

---

## 5. The correction — what was wrong with the first rejection

The first revision of this family rejected the privilege-escalation component on
the ground: *"privilege escalation is a directed act by an agent; a black hole
has no agency."* **That premise was defective** (defect was in the brief given to
the compiler run, not in the author's mapping):

1. **The source's container has no agency either.** A sandbox is not an agent.
   Agency belongs to the *escaping process*, not to the boundary — so "the
   target's boundary lacks agency" is not a disanalogy with the source.
2. **The author never asserted black-hole agency.** The claim was force-balance
   (gravity as containment mechanic, escape as exceeding the binding), which
   requires no agency on either side.

Consequences applied in this revision:

- COSMO_015..017 added on the force-balance basis (COSMO_017 is the member the
  defective brief caused to be missed).
- COSMO_011's boundary-agency residual reworded to the real mismatch it
  contained (provenance: authored artifact vs. undesigned geometry).
- NEG_015 re-grounded (§6) — it survives, but **not** on agency.
- Agency-related residuals that remain (COSMO_013, COSMO_014) are about the
  **escaping/exploiting side** of the target (a covert channel presupposes an
  exploiter; "accidental" imports intent-language), which are real mismatches
  untouched by the correction.

---

## 6. NEG_015 — the collision record (reconsidered, survives on a corrected ground)

**Category:** `translation_collision_no_outward_traversal` · violates
`causality_not_implied_by_similarity`

Reconsidered per §5, the component still does not hold — but on this ground:

> **Named collision point: privilege escalation's defining end-state is that the
> confined process itself ends up executing on the substrate** — the interior
> actor relocates its action to the host while the container persists. The
> black-hole side has no counterpart for that end-state: classically nothing
> traverses outward from within the horizon; semiclassically the outward flux
> originates at the boundary, and even unitarity-preserving accounts return
> scrambled correlations in exterior radiation, never an interior entity acting
> on the exterior; and evaporation ends with the **container dissolving**, not
> with the guest running on the host.

The shared word "escape" does not supply the traversal mechanism or the
end-state. Note this ground nowhere invokes agency: even granting a fully
agent-free reading, there is simply no outward traversal and no guest-on-host
end-state on the black-hole side.

Per the process rule (§1), this is recorded as a **collision surfaced for repair
by the translator**, not a demotion on compiler authority. The record names the
point of contact and the repair route: the containment-and-breach content is
carried by COSMO_011, COSMO_015, COSMO_016, and COSMO_017, none of which requires
the guest-acts-on-host end-state. If that end-state is essential to the intended
claim, the translation needs a target with an actual outward traversal, which the
black-hole side does not supply.

---

## 7. Family-wide severe mismatches (stated where they apply)

Per `residuals_are_mandatory`:

- **Nothing traverses outward from within the horizon in the classical
  picture.**
- The only outward flux, **Hawking radiation, is thermal and undirected**, and
  whether it carries the interior information out is **contested** (unitarity
  vs. the semiclassical spectrum; the Page curve).
- The "unanticipated mechanism" of COSMO_017 is a fact about the **1915 model's
  scope**, not about the hole doing anything.
- Where a member's target involves a directed exploiter (COSMO_013, COSMO_014),
  the source side's lack of any directing agent is a real residual. Boundary
  agency itself is **not** a disanalogy — neither boundary is an agent.

---

## 8. Confidence summary

| id | component | class | conf | why this number |
|----|-----------|-------|------|-----------------|
| COSMO_011 | event horizon = sandbox boundary | STRUCTURAL_ANALOGY | 0.60 | real one-way-boundary structure; horizon is indiscriminate observer-relative geometry vs. selective policy artifact |
| COSMO_012 | singularity = model-breakdown | STRUCTURAL_ANALOGY | 0.60 | precise shared structure (domain-of-validity breakdown); loose target locus; must not contradict COSMO_005 |
| COSMO_013 | Hawking radiation = leakage | HEURISTIC_METAPHOR | 0.40 | mechanisms differ (thermal vs. exploited channel); source physics contested |
| COSMO_014 | "accidental" = epistemic limit | HEURISTIC_METAPHOR | 0.45 | honest analogy; general target + intent-language risk |
| COSMO_015 | gravity = containment mechanic | HEURISTIC_METAPHOR | 0.50 | ongoing-mechanic structure real; "force" is Newtonian shorthand for causal geometry; rule evaluation vs. dynamics |
| COSMO_016 | escape = exceeding binding threshold | HEURISTIC_METAPHOR | 0.40 | quantitative threshold + fail-closed match; valid only outside horizons — self-limits at the black hole |
| COSMO_017 | containment believed complete, breached from outside the model (1915/1974) | STRUCTURAL_ANALOGY | 0.65 | historically checkable, agency-free, precise model-scope correspondence; capped: scope-level not mechanism-level, leak's information content contested |
| NEG_015 | escape = privilege escalation | **COLLISION** | — | guest-acts-on-host end-state has no black-hole counterpart; container dissolves rather than being escaped onto |

No component claims MATERIAL_IDENTITY or STRUCTURAL_IDENTITY. Nothing exceeds
0.65. Vocabulary-only bridges are HEURISTIC_METAPHOR by construction.

---

## 9. Test results

- **Original build:** before `332 passed` → after `348 passed` (16 new).
- **Force-balance correction cycle:** before `348 passed` → after `353 passed`
  (21 family tests total; the corrected-ground tests were watched failing before
  implementation), nothing broken.

`tests/test_blackhole_containment_isomorphism.py` asserts: id uniqueness and no
collisions; clean `validate_mapping` for all seven members; non-empty residuals
and preserved functions; confidence ≤ 0.65 family-wide; conservative classes; no
MATERIAL_IDENTITY; COSMO_013 ≠ COSMO_001 target; the information-paradox caveat;
COSMO_016's outside-the-horizon scoping; COSMO_017's 1915/1974 historical anchor
and agency-free framing; that no force-balance member re-imports the
boundary-agency objection; and that NEG_015 states the traversal/end-state
ground, acknowledges the earlier defective premise, is framed as a named
collision, and points to its repair route.
