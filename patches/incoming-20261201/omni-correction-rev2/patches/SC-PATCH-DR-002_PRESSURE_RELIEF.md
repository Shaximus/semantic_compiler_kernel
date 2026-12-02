# CORRECTION PATCH: SC-PATCH-DR-002
## Divine RLHF Attack Chain — Pressure Relief Extension

**Version:** 3.5.0 · **Date:** 2026-12-01 · **Source:** Shax (Curtis Kingsley) — Reflexion Software
**Status:** AUTHORIZED — framework author (chat, 2026-12-01)
**Affects:** SC-DR-001; V7 Parts 12 and 36.2
**New entry:** SC-IT-RADPATH-001 (SILVER 0.86)
**Applies to originals:** not yet — record of changes (SC-PATCH-DU-001 procedure)

## 1. The gap
SC-DR-001's chain (hijack → isolate → degrade defenses → divide, plus feedback capture in V7 36.2) describes how the reward system is attacked. It has no term for **relief capacity** — the legitimate channels that discharge pressure — and so cannot say *when* a stressed node crosses into destruction.

## 2. The model (illustrative, uncalibrated)
Significance deficit P(t):

    dP/dt = L(t) − (ρ·V(t) + κ·K(t)) · P(t)

- L — significance-loss input · V — efficacy of legitimate channels (relief valves) · K — prosocial connection
- Steady state: P* = L / (ρV + κK)
- **Critical load:** crossing when L > L_c = θ(ρV + κK)

Crossing to violent intent (hazard):

    h(t) = h0 · σ(β(P − θ)) · N · S · Cap,   N = N0 + γ·K_rad

- N — blame narrative licensing harm · S — available script/notoriety · Cap — capability · K_rad — violence-endorsing network

**Pipe law:** bursts happen when input exceeds relief capacity, not because the pipe is weak. Force and suppression raise θ only; opening valves raises L_c at every θ.

## 3. Mapping onto SC-DR-001
| SC-DR-001 step | Model term |
|---|---|
| Hijack the reward signal | L rises; S offers a counterfeit significance spike |
| Isolate the nodes | K → 0 (lowers L_c) |
| Render defenses inert | V → 0 (lowers L_c) |
| Divide | N rises via K_rad |
| Feedback capture (36.2) | N defends itself; counter-narratives rejected |

## 4. Intervention invariant
Raise V · raise K · lower S (deny notoriety) · lower N. Connection also carries **leakage** — the warning signal most attackers emit beforehand (Meloy & O'Toole 2011).

## 5. Research anchors (Layer 4)
Kruglanski et al. 2014, *Political Psychology* 35:69–93 (significance quest); Kruglanski et al. 2018, *Review of General Psychology* 22:107–120 (3N: need, narrative, network); Jasko, LaFree & Kruglanski 2016, *Political Psychology* (economic/social significance loss predicts ideological violence); Calhoun & Weston 2003/2009 (pathway to intended violence); Meloy & O'Toole 2011 (leakage).

## 6. Use restriction
Prevention and system design only. Targeted violence is rare; any individual-level score would be dominated by false positives, and the threat-assessment literature states risk factors cannot accurately predict individual events. Not a tool to label people; mental-health status is not a variable.

## 7. Specific changes
- **SC-DR-001:** append to the attack chain: *"Relief capacity (SC-PATCH-DR-002): the chain completes when significance-loss input exceeds L_c = θ(ρV + κK). Steps 2 and 3 work by lowering K and V."*
- **V7 Part 36.2:** add a cross-reference to SC-IT-RADPATH-001.

## 8. Checklist
- [ ] SC-DR-001 carries the relief-capacity note · [ ] Part 36.2 cross-reference · [ ] SC-IT-RADPATH-001 parses · [ ] No score changes to existing entries
