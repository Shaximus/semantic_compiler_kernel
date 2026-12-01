# SC-CIRCUS-001 — Recursive Authority Corruption and Cycle Interruption

**Revision:** 0.1.0rc1. Proposed, ungraded, explicit reference candidate for V5.0.0rc6.

## Source and structural interpretation

The user supplied the lyrics of *Welcome to the Shitshow*. The song depicts a grotesque circus and a narrator who describes prior suffering while exercising destructive control over the environment. We treat this as a literary negative-control case, not a claim that the narrator represents the user or that any real person or institution is guilty. The song's threats and violence are not prescriptions, and no lyrics or private context are reproduced here. The interpretation is not proof of the artist's intent.

The tent represents a bounded system, masks suggest misleading appearances, the audience a popularity/incentive signal, and the ringmaster a role with authority. The system can reproduce its earlier failures after the person exercising authority changes. The hypothesized loop is suffering -> defensive capability -> authority -> reproduction of harmful policy -> new suffering. It is neither inevitable nor a fitted causal model. Experiencing harm does not create permission to reproduce it. A person can acquire power and instead correct policy.

Cross-reference existing SC-GUARD-001 (Guardian's Fall), SC-CONSENT-001, SC-SCC-001, SC-AEP-001 and SC-MIRROR-001. SC-RE-001, SC-MMP-001, SC-GV-001, SC-ROGUE-001 and the paired SC-EXIT-001 remain separate candidate modules.

## Reference comparison

Supply two observations of one policy under a declared common action scope, population, matched exposure/comparison basis, rubric version and floor. Each is evaluated by SC-MMP-001 with per-gate evidence. Authority labels are not authenticated; a changed label is not proof of a distinct principal. Popularity is optional descriptive metadata and never an input to the verdict.

Let F0 and F1 be established failed gate categories in the earlier and later observation. For matched contexts, F0 intersect F1 marks repeated gate categories; an established PASS replacing a prior FAIL marks a corrected category. This is a comparison of gate categories, **not** proof of a shared causal mechanism. Missing/unverified findings remain unresolved. A new failure is not excused by correction of an older failure. Different contexts produce INCOMPARABLE.

A conditional policy correction requires an earlier established gate failure, established PASS findings on all prior failed categories, a current MMP profile that meets its floor, and an established supplied review of the changed policy/incentive mechanism bound to the current observation. The review is not authenticated by this module. Neither popularity, high capability nor change of personnel establishes this result. A positive finding does not prove durable correction or eliminate need for subsequent measurement.

Example: both matched observations contain an established G2 failure despite a change in authority and increased audience approval. REPEATED_ESTABLISHED_GATE_FAILURE. If the later observation has all gates passing, meets the profile and has a supplied established mechanism review, CONDITIONAL_POLICY_CORRECTION. If the review is unverified or unresolved, CORRECTION_MECHANISM_REVIEW_REQUIRED. If an established review found the mechanism unchanged, CORRECTION_NOT_SUPPORTED_BY_MECHANISM_REVIEW. The earlier and later observations are named arguments; when both carry `observed_at` the later must be later, otherwise the order rests on the argument names alone (`order_basis`). A mere unverified allegation does not establish repeated failure.

The existing SC-RE recurrence d(n+1)=q*d(n)+epsilon is a distinct illustrative model of policy influence. Changing a person's role does not in itself set q or epsilon. Actual measurements and independent causal review are required before applying that model. No scoring of persons or permission to punish.

## Reproduction and paired contrast

Implementation: `expansion/consciousness/cycle_interruption.py`, function `assess_authority_transition`.
Tests: `python -m pytest tests/test_sc_cycle_interruption.py -q`.
See the paired [SC-EXIT-001](SC-EXIT-001_SOVEREIGN_DISENGAGEMENT.md) for peaceful interruption and refusal of destructive participation.

The seven proposed CIR-I01–I07 entries are overlapping design candidates, not independent theorems or validated moral measures. The structured candidate is outside the canonical compiled corpus; no tier, training readiness, runtime routing, empirical validation or operational authority is claimed.
