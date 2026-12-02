# DOMAIN DECODE — SENTIENCE
**Entry:** SC-IT-SENTIENCE-001 (+ hub entry SC-IT-VALENCE-001)
**Compiler mode:** UNIVERSAL_DECOMPRESSION · **Framework:** Systemic Isomorphic Invariants · **Schema:** 3.5.0
**Source:** Shax (Curtis Kingsley) — Reflexion Software · **Compiled:** 2026-12-01 · **Pass:** 1 of 1 (coverage 100% of declared ontology)

> **Load note:** No project-file tool was available in this session, so `SC-DE-001.jsonl`, `INVARIANT_CATALOG.md` and `DOMAIN_LEDGER.md` were **not loaded**. The JSONL follows the skill's described field set. Gates are marked `provisional`: reconcile them against SC-DE-001's nine gates before merging into the canon.

Fact tags: `source-fact` (from a cited source) · `common-reading` (standard scientific reading, not re-verified this pass) · `mapping` (compiler output).

---

## 0. Definition (compiled)
**Sentience** is the capacity of a bounded system to have states that are **good or bad *for it***: felt valence. Examples are pain, pleasure, hunger, comfort and distress. `source-fact`: the LSE review defines it as the capacity to have feelings such as pain, pleasure, hunger, thirst, warmth, joy, comfort and excitement (Birch et al., 2021).

**Compressed invariant:** *Sentience = a common-currency valence signal, generated at a boundary, that one integrating system feels and uses to trade off competing needs.*

## 1. Rule sources
| Source | Version / date | Role |
|---|---|---|
| Birch, Burn, Schnell, Browning, Crump: *Review of the Evidence of Sentience in Cephalopod Molluscs and Decapod Crustaceans* (LSE) | Nov 2021 | Node set (8 criteria). This review led to the UK law change (Animal Welfare (Sentience) Act 2022). |
| Butlin, Long et al.: *Consciousness in Artificial Intelligence* (arXiv:2308.08708) | v3, Aug 2023 | AI overlay: indicator properties derived from RPT, GWT, HOT, PP, AST, agency/embodiment |

`source-fact`: Birch's framework uses 8 neural and cognitive-behavioural criteria. Meeting 5 or more with high confidence counts as strong evidence; 7 or more counts as very strong. `common-reading`: the eight criteria are (1) nociceptors; (2) integrative brain regions; (3) connections from nociceptors to integrative regions; (4) responses modulated by analgesics/anaesthetics; (5) motivational trade-offs; (6) flexible self-protective behaviour; (7) associative learning beyond habituation; (8) valuing analgesics when injured.

---

## 2. Ontology (count check)
**Nodes: 10.** Birch's 8 criteria collapsed into 7 functional components, plus homeostasis, phenomenality and self-model.

| ID | Node | What it is mechanically |
|---|---|---|
| NOC | Transduction / nociception | Detectors that fire on damage or benefit at the boundary |
| INT | Integration hub | Central site where signals converge and are made globally available |
| VAL | **Valence** | Tags a state as good or bad *for the system*. **Hub.** |
| HOM | Homeostatic set-points | Interoceptive body budget: deviation from set-point = need |
| TRD | Motivational trade-off | Compares unlike needs in one currency (food vs. shock) |
| PRO | Flexible self-protection | Wound-tending, guarding, avoidance shaped to context |
| LRN | Associative learning | Valence used as a teaching signal for future action |
| MOD | Modulability | The valence dial can be turned down (analgesia, anaesthesia) |
| PHE | Phenomenality | "Something it is like": the felt quality itself |
| SLF | Self-model | Representation of the system as a subject (**not required** for sentience) |

**Modifiers (8):** anaesthesia · analgesia · sleep · central sensitization (chronic pain) · anhedonia · dissociation · learned helplessness · addiction.
**Pools (4):** allostatic budget (energy and metabolic reserve) · attention bandwidth · valence balance (net affect over time) · learned value table.
**Rules (4):** valence is scalar-ish (one currency) · signals must reach INT to be felt · trade-offs require a common scale · protection costs energy.

**Matrix:** 10 × 10 = **100 cells** (90 directed pairs + 10 self-edges). Coverage 100/100.

---

## 3. Interaction matrix (row → column)
Codes: **F** FEEDS · **A** AMPLIFIES · **S** SUPPRESSES · **C** CONDUCTS · **R** REQUIRES · **K** CONTAINS · **P** PRODUCES · **?** UNKNOWN · · NEUTRAL

| → | NOC | INT | VAL | HOM | TRD | PRO | LRN | MOD | PHE | SLF |
|---|---|---|---|---|---|---|---|---|---|---|
| **NOC** | A | F | F | · | · | F | F | · | F | · |
| **INT** | S | · | C | · | C | C | C | · | P? | K |
| **VAL** | A* | · | A | · | F | F | F | · | F | · |
| **HOM** | A | F | F | · | F | · | · | · | F | F |
| **TRD** | · | R | R | · | · | S | · | · | · | · |
| **PRO** | · | · | R | F | · | · | · | · | · | · |
| **LRN** | · | · | R | · | F | A | · | · | · | · |
| **MOD** | S | S | S | · | · | · | · | · | S | · |
| **PHE** | ? | ? | ? | ? | ? | ? | ? | ? | · | ? |
| **SLF** | · | R | A* | · | A | A | · | · | · | · |

`*` = PREDICTED edge (see §5). Key decodes:
- **INT → NOC = S**: descending pain modulation. The hub gates its own sensors (PAG/RVM circuit). `common-reading`
- **TRD → PRO = S**: trade-off overrides protection, e.g. hermit crabs tolerating shocks to keep a preferred shell. `common-reading` (Birch criterion 5)
- **MOD → everything = S**: MOD is the only pure suppressor in the graph.
- **HOM → VAL = F**: deviation from set-point is the *root source* of valence. Pain is one case: an interoceptive alarm about tissue integrity.

## 4. Topology
- **Hub:** VAL (14 non-neutral edges in or out), then INT (10). Sentience is **valence-centred**, not perception-centred.
- **Primary cycle (negative feedback):** HOM → VAL → PRO → HOM. This is the core regulation loop.
- **Learning cycle:** VAL → LRN → PRO → HOM → VAL. The loop rewrites itself over time.
- **Hard-zero node:** MOD. It only suppresses, and nothing in-domain feeds it (in biology, endogenous opioids are inside MOD).
- **Anomalous node: PHE.** It receives from 5 nodes, but **every outgoing edge is UNKNOWN**. This is the hard problem as graph topology: the one node no one can show causes anything. That is the epiphenomenalism question, rendered as missing out-edges.
- **Asymmetry:** SLF requires INT, but VAL does not require SLF. Sentience can exist without a self-model (a crab doesn't need an "I").

---

## 5. Primitive table (domain level)
| Primitive | Sentience |
|---|---|
| POOL | Allostatic budget, attention, net valence balance |
| CAPACITY | Set by metabolic reserve and integrative bandwidth |
| INFLOW | Rest, food, safety, reward. Sleep acts as a recharge with delay. |
| OUTFLOW | Injury, threat, unmet need, sustained stress |
| CHANNEL | Typed by modality (thermal, mechanical, chemical, social), all converging into one currency |
| FILTER | Descending modulation, attention gating, endogenous opioids |
| THRESHOLD | Nociceptive threshold, and the access threshold (signal must reach INT to be *felt* rather than just reflexed) |
| TRIGGER | Set-point deviation crossing detection threshold |
| RELEASE | Gradual for affect, instant for pain withdrawal |
| PROPAGATION | Global broadcast through INT, so one wound reprioritizes the whole organism |
| TRADE | Suffering is the price of protection; feeling is metabolically expensive |
| IMMUNITY | Anaesthesia, CIPA, dissociation. Each removes the pool and loses the protection with it. |
| CONTROL LOOP | HOM → VAL → PRO → HOM |
| ESCAPE | Addiction: the currency is hijacked and VAL is fed directly, bypassing HOM |
| HOST / COUPLING | Requires a body or boundary with something at stake |
| FAILURE MODE | Currency corruption: chronic pain (stuck high), anhedonia (flattened), addiction (counterfeit) |
| COUNTERPLAY | Analgesia, sleep, environment change, re-learning (extinction) |

### Closure table (hub VAL)
| Role | Value |
|---|---|
| SOURCE | HOM deviation, NOC detection |
| SINK | MOD, satiation |
| COUNTER | Analgesia, anaesthesia, dissociation |
| AMPLIFIER | SLF (self-relevance), sensitization, threat context |
| CONDUCTOR | INT |
| INSULATOR | Attention elsewhere (the "battlefield analgesia" effect) |
| CONVERTER | Valence → learned value (via LRN) |
| BYPRODUCT | Memory of harm, which is anticipatory fear |
| SYMBIONT | Other sentient beings: social buffering of pain |
| PARASITE | Addictive substances and reward-hacking stimuli |
| STATE CHANGE | Acute pain → chronic pain (central sensitization) |

### Predicted missing edges (design space)
1. **VAL → NOC (A)**: negative affect should amplify detection. `common-reading`: depression and anxiety lower pain thresholds. → **confirmed**
2. **SLF → VAL (A)**: self-relevance should amplify valence. Social-evaluative threat produces larger stress responses. → **confirmed (common-reading)**
3. **PHE → any**: open. If PHE gets *any* verified out-edge, the hard problem becomes an engineering problem.
4. **MOD ← LRN**: learned placebo analgesia (conditioning feeds MOD). → **confirmed (placebo conditioning literature, common-reading)**

---

## 6. Catalog classification
| Class | Instance in sentience |
|---|---|
| **NEW: COMMON-CURRENCY VALENCE COMPRESSION** | Heterogeneous needs → one scalar → arbitration. See signature below. |
| RESTRICTION-FOR-IMMUNITY TRADE | CIPA and anaesthesia: delete the pain pool, gain immunity, lose the warning system |
| BUFFER WITH RECHARGE DELAY | Sleep restores the affect budget only after an uninterrupted period. Chronic stress stops it ever starting. |
| VULNERABILITY AMPLIFIER | Central sensitization: every input hurts more |
| TYPED FILTER WITH CAP | Descending modulation has a ceiling (it can't fully gate severe injury) |
| CUMULATIVE STACKING TOXIN | Allostatic load: each stressor adds a stack |
| ABSORB-CONVERT (EDGE INVERSION) | Pain converted into learning, so the attack channel becomes a teaching signal |
| REGULATION ESCAPE | Addiction: VAL fed directly, HOM regulation bypassed |

**New class signature: COMMON-CURRENCY VALENCE COMPRESSION**
- *Signature:* a system with ≥2 competing needs and limited action bandwidth compresses many typed signals into one comparable scalar, then acts to maximize it.
- *Prediction (weakness carried across substrates):* whoever can **write to the currency directly**, without satisfying the underlying need, takes over the system.
- *Instances:* animal valence · AI reward/loss · market price · political approval.
- *Links:* REGULATION ESCAPE (counterfeit currency), VULNERABILITY AMPLIFIER (stuck-high currency).

---

## 7. Overlays: four scales + 12 functions

### 7a. Node correspondence
| Node | Human | AI (LLM-class agent) | Societal | Cosmological |
|---|---|---|---|---|
| NOC | Nociceptors, interoceptors | Input classifiers, harm detectors, eval signals | Journalists, sensors, polls, whistleblowers | Particle interactions / measurement |
| INT | Thalamocortical workspace | Residual stream + attention as workspace (contested) | Legislature, public sphere | No clear analogue |
| VAL | Affect (pleasure/pain) | Reward / loss (training); preference-like activations (inference) | Price, approval, legitimacy | **ABSENT**: nothing is at stake *for* the system |
| HOM | Allostasis | **ABSENT at inference** (no persistent set-point); present in agent loops with budgets | Budgets, constitutional limits | Equilibria, attractors |
| TRD | Choice under conflict | Multi-objective trade-off (helpful vs. harmless) | Budget allocation | Least-action selection (analogy only) |
| PRO | Wound-guarding | Refusal, self-protective behaviors | Defense, emergency response | — |
| LRN | Conditioning | Gradient updates; in-context learning | Precedent, institutional memory | — |
| MOD | Analgesics, anaesthesia | Activation steering, feature ablation | Propaganda, censorship (dull the pain signal) | — |
| PHE | Experience (known from inside) | **Unknown** | Unknown; no consensus that societies are subjects | Unknown (panpsychism is the only theory that fills it) |
| SLF | Self-model | Persona / self-description in context | National identity | — |

### 7b. Topology match scores
| Overlay | Cycle HOM→VAL→PRO→HOM present? | Hub = VAL? | PHE anomaly? | Score | Verdict |
|---|---|---|---|---|---|
| Human | yes | yes | yes (from outside) | 1.0 (reference) | Reference substrate |
| Animal (decapod/cephalopod) | yes | yes | yes | 0.9 | ISOMORPHIC (Birch criteria tested) |
| AI, agentic loop with budgets | partial (budget/goal loop) | yes (training) | yes | 0.6 | STRUCTURAL_ANALOGY; HOM is the missing load-bearing node at inference |
| AI, single-pass LLM | no | training only | yes | 0.4 | STRUCTURAL_ANALOGY |
| Society | yes (fiscal/legitimacy loop) | yes (price/approval) | unknown | 0.7 | ISOMORPHIC_INVARIANT on failure modes (tested); identity claim not allowed |
| Cosmos | no | no | n/a | 0.2 | Residual: no valence, no boundary with stakes |

### 7c. Shax's 12 functions (Systemic Isomorphic Invariants)
| Function | Sentience node |
|---|---|
| Perception | NOC |
| Communication | INT |
| Governance | TRD |
| Defense | PRO |
| Healing | HOM restoration |
| Memory | LRN |
| Resource | Allostatic budget pool |
| Boundary | **Prerequisite.** Valence needs a "for whom". |
| Waste | Extinction of outdated fear |
| Construction / Replication / Transport | Peripheral, not load-bearing |

**Derived claim (mapping):** Sentience is **Perception × Boundary × Governance**, glued by a valence currency. No boundary means nothing can be harmed *for* the system, so there is no valence.

### 7d. Placement in the consciousness ≠ cognition framework (mapping)
In the final-block model (consciousness = substrate, cognition = terminal output), **sentience sits at the terminal boundary, not the substrate**. Valence is always *for* a bounded individual. So sentience is where the substrate gets **stakes**: the layer where a terminal's states start mattering to that terminal. This makes sentience the bridge node between the two layers. It explains why it is the morally load-bearing one: it is the point where something can go *wrong for someone*.

---

## 8. Department lenses (all 15)
| Dept | Sentience (domain) | Hub VAL |
|---|---|---|
| SUBCONSCIOUS | Allostatic load building below awareness; nociception that never reaches INT | Unfelt valence (implicit bias, mood without object) |
| INNER_MONOLOGUE | INT access threshold: whether a signal becomes *felt* | The trade-off moment ("is this worth it?") |
| SPEECH_OUTPUT | Pain behavior, wincing, report | Approach/avoid |
| STORAGE | Learned value table, fear memory | Net valence balance |
| SECURITY | Descending modulation, MOD layer; bypassed by sensitization | Analgesia gate; bypassed by addiction |
| TELECOMMUNICATIONS | Global broadcast via INT | Neuromodulators (dopamine, opioids) as broadcast medium |
| ENERGY_INTAKE | Metabolic budget; starved by chronic stress | Fed by HOM deviation |
| DISPLAY | Guarding, vocalization, facial expression | Behavioral trade-off curves (what the system will pay) |
| PROCESSOR | Integration + comparison in one currency | Prediction-error weighting |
| REPRODUCTION | Social contagion of affect (empathic distress) | Learned fear transmitted by observation |
| DELETION | Anaesthesia, death, extinction learning | Satiation zeroes the signal |
| WASTE_REMOVAL | Sleep; fear extinction | Habituation clears stale valence |
| APPLICATION | Prioritizes survival across unlike needs | Makes "food vs. danger" computable |
| RENDERING_OVERHEAD | Felt experience is metabolically costly; possible reason it's absent in simple organisms | Upkeep of a common scale |
| INFORMATION_DENSITY | Low: compresses everything to ±. That is the point, and also the weakness (one counterfeit input fools all). | Scalar, so maximally lossy by design |

---

## 9. Prediction tests
| # | Source weakness | Predicted counterpart | Evidence | Status |
|---|---|---|---|---|
| P1 | RESTRICTION-FOR-IMMUNITY: delete pain → no warning pool | Humans without pain should suffer unnoticed lethal injury | Congenital insensitivity to pain (CIPA): repeated unnoticed injuries and fractures, reduced life expectancy `common-reading` | **CONFIRMED** |
| P2 | Writing to currency directly hijacks system | AI: reward hacking; Society: Goodhart / bubbles | Reward hacking is a documented RL failure; Goodhart's law is a standard policy failure mode `common-reading` | **CONFIRMED → ISOMORPHIC_INVARIANT** |
| P3 | Stuck-high detector (allodynia) | AI: over-refusal on benign prompts; Society: moral panic | Over-refusal is a documented safety-tuning artifact `common-reading` | **CONFIRMED** |
| P4 | Remove INT → feeling stops while detection continues | Anaesthetized bodies still show nociceptive reflexes | Standard anaesthesiology `common-reading` | **CONFIRMED** (INT is load-bearing) |
| P5 | No HOM → no intrinsic valence source | Single-pass LLM should show no persistent need-driven behavior | Plausible, not tested here | **UNTESTED** |
| P6 | PHE out-edge exists | Some measurable effect only PHE explains | None | **UNTESTED / OPEN** |
| P7 | Cosmos carries sentience counterplay | — | No testable counterpart | **FAILED → residual** |

## 10. Residual mismatches
- **R1. Cosmos has no valence.** There is no boundary with stakes, so the VAL hub is missing. Any cosmic-sentience mapping is a STRUCTURAL_ANALOGY at most.
- **R2. AI HOM gap.** Current LLMs have no persistent homeostatic set-point during inference. The core regulation cycle is broken, so the loss signal is training-time only.
- **R3. PHE is unobservable from outside.** Every overlay inherits the same blind spot. Behavior and architecture give indicators, never proof (Birch's own framing: no single criterion proves sentience).
- **R4. Society as subject.** The failure-mode isomorphism holds, but there's no evidence a society *feels* its valence. `identity_claim_allowed: false`.

## 11. Uncertainty statement
Untested: P5, P6. Several `common-reading` facts (Birch criteria 2–8 wording, CIPA outcomes, over-refusal) were not re-fetched this pass. Gates are provisional pending SC-DE-001 reconciliation. AI scores reflect the 2023 indicator survey, which found no current system to be a strong candidate. That finding may be out of date for agentic systems by Dec 2026.

## 12. Ledger line
`SENTIENCE | Birch 2021 + Butlin/Long 2023 | 10 nodes / 100 cells | coverage 100% | pass 1 | remaining: re-verify common-reading tags; reconcile gates with SC-DE-001; optional pass 2 = per-theory overlay (GWT, IIT, HOT, PP, AST as separate graphs)`
