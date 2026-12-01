# SC-EXIT-001 — Sovereign Disengagement

**Revision:** 0.1.0rc1. Proposed, ungraded, explicit reference candidate for V5.0.0rc6.

## Source and structural interpretation

The user supplied Michael Jackson's *Beat It* lyrics immediately after *Welcome to the Shitshow*. The second song contrasts social pressure to display toughness with withdrawal from confrontation and preservation of life. It supplies a literary counterexample to the imposed choice between domination and defeat. No lyrics are reproduced. We do not claim artist intent beyond the supplied text, infer real-world threats from songs, or treat fictional or lyrical characters as actual principals.

Disengagement is not conceding the underlying dispute. Immediate safety need not await a decision about who is right. Subsequent evidence and accountability can be pursued separately, subject to safety, privacy and lawful retention. Refusal of a destructive contest is compatible with agency and continued responsibility. No one must demonstrate superiority or earn permission to leave an unsafe situation.

Cross-reference SC-CONSENT-001, SC-SCC-001, SC-AEP-001, SC-GUARD-001 and SC-WW-RETAIN-001; candidate links SC-CIRCUS-001, SC-RE-001, SC-DV-001, SC-MMP-001, SC-GV-001 and SC-ROGUE-001.

## Reference evaluation

The software evaluator compares a stated disengagement option with supplied peaceful alternatives (pause, mediated continuation, ordinary continuation, other disengagement plans). It does not prescribe tactics for physical confrontations, execute actions, resolve legal duties, or evaluate whether a person is entitled to leave. Inputs are supplied evidence claims; each availability, safety, agency and obligation finding has its own evidence state and exact option reference. A separate accountability-plan finding, when supplied, binds the interaction. It is optional: a record that is absent (`NOT_SUPPLIED`) or filed under another interaction (`RECORD_BOUND_TO_OTHER_INTERACTION`) is reported and never withholds or changes the exit findings.

Return three distinct results:

1. Supplied safety/availability/agency findings for the exit plan, with unknowns and known problems separated. If the plan appears unsafe or involuntary, seek a safer or freer option; do not coerce continued participation.
2. Applicable responsibility/handoff assessment and conditional comparison. If supplied options are matched by interaction, purpose, beneficiaries, window, total resource envelope, metric, units and expected/observed kind, compare the lower-is-better remaining unmet need H. For the supplied feasible, safe, voluntary and duty-addressed alternatives A, G = min(H_a for a in A) - H_exit. Compare exact decimal representations as rational numbers. An unresolved relevant comparator prevents a superiority claim; an established disqualifying finding is retained explicitly. No comparator means no comparative claim, not that leaving is forbidden. A positive value is conditional and does not establish causation or authority. A negative value is a tradeoff requiring review, not permission to force participation.
3. Separate follow-up accountability review. It does not change the immediate exit findings. No requirement to preserve evidence before leaving; never put evidence collection ahead of safety. Existing privacy and retention constraints remain in force.

Example: a voluntary project handoff leaves 2 units of unmet support need, pause leaves 4, and mediated continuation leaves 3, all in an identical declared task context. The conditional difference versus the best supplied alternative is +1. If the comparator needs are unknown, no numeric claim is established. If an accountability record is unavailable, the plan's supplied immediate safety findings are unchanged. No automatic selection or actual authorization is provided.

## Paired principle

SC-CIRCUS-001 detects repeated policy failure under changed authority; SC-EXIT-001 demonstrates the option to interrupt participation without reproducing coercion. They supplement, rather than override, SC-GV-001 cooperation and SC-MMP-001 proportionate assistance. Exiting a contest is not abandoning justified responsibilities; when appropriate and safe, plan a handoff. The right to leave is not contingent on an algorithmic score, completing an audit, winning a debate, or settling a dispute.

Implementation: `expansion/consciousness/cycle_interruption.py`, function `assess_sovereign_disengagement`.
Tests: `python -m pytest tests/test_sc_cycle_interruption.py -q`.

Eight proposed EXIT-I01–I08 design checks are separately indexed. No new empirical grade, automatic policy enforcement, training admission or stable release is claimed.
