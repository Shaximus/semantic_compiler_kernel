# Founder Reference Gem — Arcane Surge / Threshold-Triggered Width

Status: PROPOSED FOUNDER-REFERENCE CANON — executable check landed 2026-08-19
Compiler target: `gem_decode.checks._arcane_surge_uptime_check`
Source: buildcraft-translator lexicon + omni-trigger aurabot trigger table

## Canonical identity

**PoE:** Arcane Surge — spend N mana, gain a cast-speed (and related) buff for a duration.
**Compute:** a threshold-triggered multiplier on speculative width / issue rate.

## Invariant

The trigger threshold MUST sit below typical spend. If typical round spend (accepted tokens, or mana-analogue) is below the threshold, the buff **never uptimes** and any claimed K/width change is fiction.

Falsifier: `typical_spend=4`, `surge_threshold=10` → check `arcane_surge_uptime` FAIL.

## Pair with GMP / MTP

GMP/MTP is more projectiles (K) at decaying per-projectile acceptance. Arcane Surge is the *conditional extra projectile*. Composing them without the uptime law is the same class of error as multiplying Enlighten across the wrong pool.

## Residual

PoE spend is deterministic mana. Inference "spend" is measured per-round tokens or joules. Use MEASURED typical_spend from a receipt, never a hoped-for average.
