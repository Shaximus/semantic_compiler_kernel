# V5 RC3 — Response to independent implementation review

Review scope: RC2 commit d0f141238b0ae0b10f2e06989150307808758275, PR #108. The supplied review reports 1252 pytest passes / 6 xfails, 861 unittest tests / 6 expected failures, and 81 detected of 154 neutralized conditions (53%). These are reviewer-reported RC2 results, not RC3 results. The reviewer helped shape the design but not its code; fully independent design and security review remains owed.

| Finding | RC3 response / boundary |
|---|---|
| F1 | Conflicting relevant REVOKED, UNKNOWN or unverified snapshots block reference clearance regardless of input order; no favourable-copy selection. Review status does not itself establish a revocation. Resolve conflicts through an authenticated current registry outside this function. |
| F2 | Breaking RC API change: consent_confirmed replaces required_consent. The value is an explicit caller assertion of all required consent, not a flag that consent is needed. Per-party authenticated consent records remain external. |
| F3 | Stale/unauthenticated revocation claims remain unresolved, with the reported state retained. Per-gate evidence is explicit: established FAIL outranks unrelated uncertainty, alleged FAIL is unresolved and preserved. Unverified PASS cannot clear. No result authorizes action or determines a person's worth. |
| F4 | NFKC + casefold collision checks reject potential aliases in role separation and self-delegation; positive permission matching remains exact. This is not registry identity proof. |
| F5 | Exact rational threshold comparisons using decimal representations; integer minor units recommended for currency. Preserve exact required/margin strings. |
| F6 | Normalize oversized finite-number errors to ValueError; reject non-string JSON keys, non-JSON and cyclic projected values. |
| F7 | Clarify that protocol version identifies the external rating rubric; the same decision formula applies to all three versions. |
| F8 | Separate scope and fidelity checks, both consume supplied assertions. Their always-false authorization/validation flags are invariant interface boundaries, not attestations. No external enforcement is implemented. |
| F9 | Add targeted regression and negative-input tests to the same two files the reviewer swept. Reproducible condition-neutralization runner provided. Fresh mutation score is not claimed; denominator changes with the new code and helper. |
| F10 | Retain the original 59 rows unmodified. Add arithmetic floor/anchor boundary tests, not invented evidence of higher-anchor rating reliability. The existing sample is strongly centered on category 2. New independently adjudicated cases for categories 3/4 remain needed. |
| F11 | Include timed_out, total and supplied equivalence-adjudicator reference; report missing adjudicator. Score remains killed/(killed+survived), explicitly conditional; never treat hangs as automatically killed. |
| F12 | Keep RC3 on the review branch; merging would move main to candidate metadata. No merge, stable tag or release. Owner decides promotion after review. |

## Reproduction and migration

- `python -m pytest tests/test_sc_mmp_001.py tests/test_sc_re_001.py -q`
- `node scripts/check_mmp_fixture_decisions.mjs` reconstructs the independent archive decision calculation and checks derived columns and RC2 totals, without importing the implementation. The old ephemeral JavaScript calculation was not archived; this is its reproducible replacement.
- `python scripts/sweep_v5_reference_conditions.py /tmp/v5_condition_sweep.json` reruns neutralization in a scratch copy and records killed, survived, broken and timeout separately. This method only neutralizes conditions and does not cover all mutation types.
- `python -m pytest tests -q` and `python -m unittest discover` remain the full-suite checks.

Historical MMP fixtures stipulate their known gate findings, so the regression adapter marks those hypothetical findings ESTABLISHED and unknown gates UNKNOWN. For real assessments, no such automatic mapping is permitted. Supply independently supported gate-by-gate findings. Missing gate-evidence arguments now fail instead of silently clearing or accusing. The rubric and 59-row CSV are unchanged.

This response does not certify the ethical rubric, authorize any intervention, validate the model empirically, or independently establish reviewer findings. The operational gates, schema and canonical corpus are untouched.
