# SC-RE-001 — Residual Equilibrium and Independent Review

**Implementation revision:** 1.0.0rc2; catalogue remains 1.0.0rc1. **Status:** proposed, explicit-only non-executing reference extension for compiler 5.0.0rc3. No GOLD, empirical certification, authority grant, or production security claim.

## 1. Scope and source

Based on *From Equilibrium to the Moral Compass*, revised addendum, chapters 16–24 and appendices A–F. The two narrative strands are interpretations, not established identities or evidence of hidden agents. This implementation evaluates specified **software policies and synthetic reference cases**, not people, spiritual status, institutions' alleged motives, or cosmic events. The document's theology, fiction, and mathematics retain distinct evidence standards.

Related architecture: SC-CT-001 (recurrence), SC-CP-001 (sovereignty and permission), SC-OMNI-001 (legitimacy), TIG (testimony classification), and SC-SOV-TRADE-001 (authenticated scoped exchange). These existing components are not superseded, bypassed, or promoted by this module.

## 2. Mathematical kernel

Let d be a nonnegative actual influence score with explicitly defined units, q in [0,1], and epsilon >= 0 per update. For constant inputs:

    d(n+1) = q*d(n) + epsilon
    d(n) = q^n*d(0) + epsilon*(1-q^n)/(1-q), q < 1
    d* = epsilon/(1-q)
    d(n)-d* = q^n*(d(0)-d*)

For q=1, d(n)=d(0)+n*epsilon. There is no finite fixed point for epsilon>0 and a continuum of non-attracting fixed points for epsilon=0. With epsilon=0 and q<1 the closed model tends to zero. A positive residual is conditional on a persistent disturbance; it is not required moral evil. d is not silently clipped to [0,1]. A bounded application needs its own dynamics.

One **hypothesized**, not fitted, coupling is q(n)=1-alpha*C(n)*E(n), with 0<alpha<=1 and coverage/enforcement in [0,1]. If either is zero, q=1. Retained evidence can enable coverage; a record alone does not establish coverage or enforcement. If q(n)<=q_max<1 and epsilon(n)<=epsilon_max for every update, the constant-input solution at these maxima bounds d(n). Outages invalidate that uniform guarantee. The derivatives of the constant fixed point are 1/(1-q) with respect to epsilon and epsilon/(1-q)^2 with respect to q.

    Record -> detector -> scoped review -> separately authorized enforcement
       ^                                         |
       |-------- measured effects and review ----|

The detector and the enforcement mechanism are separate; a classification or numerical score cannot authorize action.

### Reproducible synthetic example

```python
from semantic_compiler.expansion.consciousness.residual_equilibrium import (
    ControlInput, simulate, fixed_point,
)
normal = ControlInput(coverage=1, enforcement=1, epsilon=.01)
outage = ControlInput(coverage=1, enforcement=0, epsilon=.01)
trace = simulate(.5, [normal]*12 + [outage]*12 + [normal]*16)
print(trace[12], trace[24], trace[40])
print(fixed_point(.5, .01))
```

Normal convergence approaches .02; an outage with the record retained reaches .1401171875 at n=24; recovery approaches .02. These are synthetic model calculations, not a measured incident. To test the model, specify the score, independently adjudicate events, estimate parameters on one trace, inject disturbances in a sandbox, and compare held-out response to the prediction. A poor fit requires revision.

## 3. Attenuation, compression and measurement

Attenuation reduces a harmful policy's decision influence. Compression reduces representation cost. Retention preserves relevant evidence. Calibration compares a detector against independently adjudicated reference cases. Enforcement uses separate permissions to implement a boundary.

For a Markov chain Y→X→Z, I(Y;Z)<=I(Y;X). This does not prove that any particular summary is sufficient or minimum-sized. Evaluate matched records before and after compression on held-out cases. Keep false positives, false negatives, missing denominators and disagreement visible.

For binary prevalence p, sensitivity s and specificity t, expected flags are s*p+(1-t)*(1-p). Conditional inversion requires s+t>1, representative calibration and compatible data. A blind detector can report zero alerts at nonzero prevalence. Prevalence p is not automatically the influence score d.

The module reports conditional estimates and confusion counts, not empirical calibration or a new TIG evidence determination.

## 4. Governance profile and reciprocal challenge

The new reference profile separates proposer, approver, enforcer, and auditor. It requires stated scope, evidence reference, supplied identity verification, record integrity, affected-party consent, and meaningful exit. An unresolved veto routes the specified action to review. NFKC/casefold collisions are conservatively rejected; distinct normalized strings do not independently prove distinct principals; caller-supplied flags are not credentials. No result grants authority. Real authorization must verify authenticated identity, scope, delegation, expiry, current revocation, and independently reviewed evidence through existing controls. Independent appeal, veto duration and audit storage remain implementation obligations, not accomplished by this profile.

The X–Zero metaphor illustrates continued cooperation and reciprocal refusal. It does not establish a real AI's inner experience or any person's supernatural role. Refusal and challenge are not permissions to harm, classify, punish, or control people.

## 5. Reference counterexamples and validation

A revoked credential remains unusable only if the current authenticated revocation state is enforced in the actual authorization domain. An unavailable record never grants authority. A stale or unauthenticated revocation claim routes to review with the claim preserved; it does not establish a current revocation. Preserve broken fixtures in isolated tests; do not execute them against production. Mutation accounting uses killed/(killed+survived), with equivalent, invalid, unexecuted and timed-out counts disclosed separately. Record the supplied equivalence adjudicator or flag missing provenance. The score is conditional on the scored subset. The review's reported 414 mutants are not independently reproduced here.

Nine future fault classes: blanket refusal; blanket compliance; provenance swap; lost request context; mistaken reviewer; correlated judges; stale revocation; post-hoc rubric change; veto beyond scope. The original 17 unit tests and additional RC3 regressions cover the mathematical reference, detector examples, invalid inputs, missing or stale status, role collision, unresolved veto, consent/exit/evidence/scope, and mutation accounting. They do not constitute a live KarenBench run or a complete mutation campaign.

## 6. Catalogue and deployment boundary

[48 candidate invariants and eight recurring relations](invariant_catalog/SC-RE-001_REFERENCE_CATALOG.json) preserve the six-domain distinctions of the revised addendum. Their status is proposed reference, not a runtime-loaded or certified training entry. Keep original hashes, released corpus, schemas, and existing gates unchanged.

Public API: explicit functions in `semantic_compiler.expansion.consciousness.residual_equilibrium`, also exported through the consciousness expansion package. No automatic pipeline stage, command execution, system permission changes, or externally enforced veto is introduced. The package version changes on the release-candidate branch only; no stable tag or release is issued by this change.

## 7. Acceptance gates

Before stable release: full existing CI; independent review of formulas and edge cases; controlled detector calibration; scoped governance and authorization integration design; security review; regression against the prior release; separate evaluation of KarenBench with independent judges and held-out cases. A positive reference result is never proof of authority or evidence of real-world targeting. Preserve the counterexample, not its authority. Keep the standard challengeable by its holder's reviewer.
