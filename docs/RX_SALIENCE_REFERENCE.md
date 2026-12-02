# RX SAL-01–23 executable reference

**Status: experimental, non-scoring reference implementation; not an Arena runtime integration or proof of sentience.**

The [v2 review bundle](../patches/incoming-20261201/rx-sentience-salience-v2/README.md) remains unchanged. This reference turns the proposed constraints into executable synthetic contracts. It adds no corpus entries, changes no gate assessments or router weights, and does not authorize action, memory transfer, consent, rewards, or deployment.

## Run

    python -m pytest tests/test_rx_salience_reference.py -q

The normal source import layout is required (the repository root must be importable as semantic_compiler); the existing CI establishes it. The module is semantic_compiler.expansion.consciousness.rx_salience. It uses only the standard library and is included by the existing expansion.consciousness package configuration.

## Behavior

- The state/forecast check rejects missing, stale, unverified, mismatched, non-finite, incomplete or reversed intervals. Caller-provided evidence flags are not cryptographic verification; they must come from a trusted engine adapter, not model output.
- Every applicable resource is checked at every forecast step before ranking; independent authority/consent/constraint checks are exact booleans. A breach cannot be compensated by a weighted utility. Recovery is separately authorized and cannot introduce or worsen a breach; no scalar ranking over recovery actions. Ties request clarification.
- The deterministic monitor considers hard bounds, warning margin, adverse approach rate and forecast uncertainty without inference. Critical/unknown states and drift revalidation bypass habituation and do not expand inference budget. The scheduler consumes typed, scoped event receipts; presentation-only events cannot request tactical inference. Cache keys include actor, world, profile, state, authority, objective and doctrine.
- Checkpoint, consent, traversal, participation, replay, outcome and learning checks are small reference contracts; they do not replace persistent services, actual consent or the engine's authoritative simulation. No automatic grant, reward mint, diagnosis, subjective experience scoring or inference from a human's emotional state.

## Fixture coverage and validation boundary

| IDs | Executable reference assertions | Remaining end-to-end validation |
| --- | --- | --- |
| SAL-01–09 | Context relevance, signed impact independence, critical monitoring, cache invalidation, presentation isolation, malformed/stale/wrong-scope event rejection, non-compensatory gates, quota | Actual Auris event adapter, inference governor and validator |
| SAL-10–16 | Recorded outcome discrepancy, checkpoint revalidation, penalty-free exit, bilateral manifest review, deterministic synthetic ledger replay/duplicate reward rejection, presentation invariance, transfer evidence | Real engine receipts, BCC persistence, logout, traversal, replay/rank ledger, avatar, Wisdom graph |
| SAL-17–23 | Full-trajectory bounds, slow drift, stable repetition, separate recovery, unknown evidence, help/decline/pause contract | Actual resource profile, tick sampling cadence, conservative forecasts, protected fallback and participant UI |

There are 23 named SAL tests plus three adversarial reference tests. They are not 23 end-to-end game passes. The fixture thresholds, forecast intervals and budget units are illustrative and must be calibrated in the target runtime. The reference intentionally makes no claims about actual subjective experience.

## Target runtime seam

The Arena repository has a scaffold on main at the inspection checkpoint. Its separate integration branch contains a tick-driven assistant director, an authority classifier, an authoritative simulation/command validator, and replay tests. Its Auris consumer contract is on a separate branch. Those branches must be reconciled through their own review gates; no unrelated branch merge is part of this reference addition. Do not treat the proposed needs, profile or SAL event contract as already available in the actual runtime.

At the integration boundary, take trusted, versioned resource samples from the engine on its deterministic tick, before expensive inference. Attach permitted observation receipts; validate freshness and subject scope; dispatch only bounded wake requests to the director. Keep the existing authority gate and command validator in the action path. Map recovery and pause to separately predeclared legal actions. Record actual command outcomes and replay independently of live inference. Port the reference fixture data to the engine-native test suite once those inputs are present. Keep the Earthquake Proof and frozen canon unchanged.

Review relationships: consciousness_cognition (home); biology (regulated resources, analogy only), psychology (salience and valence distinguished), computation (bounded scheduler), reward_hijacking (scalarization residual), agentic_tool_orchestration (authority and forecast checks). Cross-reference Part 30.5 as a structural non-compensation pattern, EFUEL as non-scoring ethical constraint separation, and RADPATH only for legitimate support/recovery communication, not equations or risk labels.
