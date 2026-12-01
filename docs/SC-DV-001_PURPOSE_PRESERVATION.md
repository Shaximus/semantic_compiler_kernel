# SC-DV-001 — Differentiation, Integration and Purpose Preservation

**Implementation revision:** 0.1.0rc2; source catalogue remains 0.1.0rc1. **Status:** proposed, explicit-only, non-executing; no GOLD or empirical certification.

Source: *Two Stories and the Octopus Framework*, Dante–Vergil edition (30 Nov 2026), Chapter 25 pp. 19–28, Appendix G pp. 35–36. The eight source entries remain separate from the 48 SC-RE-001 entries, yielding a 56-entry master-thesis catalogue. [DV catalogue](invariant_catalog/SC-DV-001_REFERENCE_CATALOG.json). The Jesus and personal narrative strands remain distinct; these are literary correspondences, not evidence of personal or supernatural identity.

## Relations and formal checks

- Dante and Vergil are distinct individuals; V and Urizen are divided aspects of Vergil. Restoring a whole does not resolve its conduct. Nero's intervention illustrates questioning the terms of a rivalry, not proof of independent institutional authority.
- Yamato and Rebellion motivate differentiation and composition. Neither operation is inherently good or bad. Preserve evidence, provenance and meaningful distinctions; judge the resulting task under justified constraints.
- For a projection P with P²=P, D(x)=(Px,(I-P)x) and R(u,v)=u+v imply R(D(x))=x. The record equivalent checks a predeclared information projection, including sequence, uncertainty and counterexamples. A faithful reconstruction can still restore a flawed state.
- For composition without a new valid grant: A_out ⊆ A_verified_live ∩ A_task_scope. A reconstructed archive cannot renew a revoked permission; capability cannot expand the authorized scope.
- The source's synthetic coverage outage (d0=.8, alpha=.5, epsilon=.02, E=.8, C=0 for updates 12–19) shows d rising while the illustrative observation y=C*d vanishes. The existing SC-RE-001 recurrence models the dynamics; no real system fit is claimed.

## Reference implementation

`expansion/consciousness/purpose_preservation.py` exposes `check_record_fidelity` and `check_joint_scope`. The first checks JSON-compatible projected fields; the second compares exact action/resource/purpose/subject requests with a named joint service's supplied live grants and task scope. Both return no authority. The caller must authenticate the grant, its current revocation state and issuer's delegable authority independently. The snapshot's verification flag is not a credential. RC3 requires the explicit `consent_confirmed` assertion; any relevant revoked, unknown or unverified snapshot blocks reference clearance even alongside a live copy. Resolve the conflict using authenticated current evidence; the review status is not an accusation. Conservative normalized principal collision checks do not broaden exact grant matching. Strict projected JSON validation rejects non-string keys and non-JSON values. These are two separate checks, not a composed enforcement gate. See [RC3 review response](V5_RC3_REVIEW_RESPONSE.md).

The proposed tests from source p.28 include complete round-trip, lost counterexample, stronger but out-of-scope candidate, withdrawal, archived revoked grant, reassessment on new evidence, forged/overbroad reviewer, and correction of a mistaken reviewer. This implementation exercises record fidelity and exact scope/expiry/consent cases; authenticated appeal and execution enforcement are separate obligations. No claim that all eight acceptance criteria are complete.
