# SC-PATCH-SCC-001 — Attribution corollary addendum

**Date:** 2026-12-02  
**Status:** Framework-author clarification; record only, non-scoring.  
**Source:** Author's subsequent conversation correction: "No, its not always identifiable if you have a bad actor injecting or slightly changing instructions/signal or impersonating with a good profile of the owner/actual trusted party."

This addendum supersedes the absolute operation-class claim in section 5 of [the original incoming patch](SC-PATCH-SCC-001_ATTRIBUTION_TIERS.md) and qualifies the attribution language in sections 2–4 and 6. The original delivery and SHA256SUMS remain byte-for-byte intact. The original checksum manifest covers the original delivery, not this subsequent addendum.

## Corrected unattributability corollary

Neither operation class nor operator identity is necessarily identifiable from effects alone. Authentic instructions, altered signals and impersonated instructions can be consistent with the same observed result. A behavioral signature, even one matching a trusted party's established profile, does not by itself establish authentic origin, instruction integrity or current authorization.

Let H(E) be the set of relevant candidate histories consistent with available evidence E under the stated threat model and trust assumptions. For an attribution property q (operator identity, operation class, or authorization), identification requires nonempty H(E) and agreement of q across the remaining histories, supported by evidence that discriminates the property. When materially different values remain possible, report UNKNOWN or NEEDS_VERIFICATION. An empty candidate set indicates an inconsistent or inadequate model, not successful attribution. This is a conceptual identifiability criterion, not a calibrated likelihood model.

Unknown attribution does not establish that tampering, impersonation or any other particular mechanism occurred.

## Refined tiers

- T1: verified, scoped provenance can establish the particular origin, content or event it actually authenticates, under explicit trust assumptions. Witnessing a prior transfer does not establish the identity of every subsequent operator. Authentication of an actor or record does not automatically establish authorization for its current use.
- T2: knowledge that a mechanism exists informs the hypothesis set; it is not evidence of its occurrence in a particular case and does not justify an uncalibrated numerical prior.
- T3: behavior and continuity indicators remain advisory. Presence-only indicators cannot classify consent; even presence may be uncertain if the indicator is nonspecific or spoofable. Class-discriminating evidence needs independent validation. No detected drift is not affirmative consent.

Lower-tier indicators cannot create authority or override valid scoped grants. If their findings raise a material unresolved question about grant validity, identity, or integrity, route the affected action for independent verification rather than treating either the grant or the advisory result as conclusive beyond its evidence scope.

## Distinct review objects

Track separately: purported principal, authenticated provenance, instruction integrity, operation class, applicable authorization, observed effect, and consent status. Do not substitute one for another. The original CLM-SCC-ATTR-01 is a proposed structural analogy; its suggested 0.8 is not awarded or recalibrated here. Presence evidence does not automatically establish actual presence, and pattern classification is not proof of consent.

## Additional implementation acceptance cases (proposed; not executed)

1. Two fixture histories with different operation classes and the same observed evidence remain UNKNOWN/NEEDS_VERIFICATION absent independent discriminating evidence.
2. A behaviorally consistent instruction without verified origin and scope cannot create a grant or positive consent decision.
3. An integrity finding with unresolved origin does not identify a specific operator.
4. A verified historical event alone cannot establish a later actor's identity or authority.
5. Where verified current evidence genuinely distinguishes the relevant property, report only that scoped conclusion.
6. Missing or ambiguous evidence is neither proof of malicious activity nor affirmative consent. Keep presence-only features non-scoring for consent classification.

The original implementation checklist remains open. This addendum does not change SCC code, the canonical corpus, numerical scores or the absent source paper. Reconcile its section 2 when the paper is available. No claim about actual individuals or current communications follows from this hypothetical threat model.
