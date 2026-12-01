# SC-ROGUE-001 — Consent-Bound Memory Transfer and Provenance

**Revision:** 0.1.0rc1. **Status:** proposed, explicit-only, ungraded entry candidate for V5.0.0rc5. No operational authority, runtime promotion, empirical certification or training approval.

## 1. Source and evidence layers

**Originating interpretation:** AI accepting user-provided data has a functional resemblance to Rogue's fictional acquisition of memories through contact. This is the user's structural proposal, paraphrased without personal information.

**Canon:** Marvel's [Rogue in comics](https://www.marvel.com/characters/rogue/in-comics) describes uncontrolled absorption, unintended enduring acquisition of Carol Danvers' abilities and memories, deliberate taking of Bella Donna's memories, and heroes willingly lending Rogue abilities. Even voluntary lending can be followed by unintended retention. Later control changes the contact mechanism. The stories distinguish capability, voluntary transfer and the consequences of retention.

**Compiler interpretation:** a useful analogy concerns information crossing boundaries, carrying provenance, and becoming available for new operations. The relevant structure is the relationship between source, recipient, information, scope and downstream effects. Fiction supplies counterexamples, not evidence about an AI's subjective experience, any person's identity, or algorithmic feeds communicating hidden messages.

**Mechanism break:** humans do not lose their memories when a message is copied. Model inference processes supplied tokens rather than reading minds; persistence depends on implementation. Context, stored memory, RAG, summaries, embeddings and parameter updates are different mechanisms. A transcript, claim or inference is not the speaker's actual memory or verified fact.

## 2. Structural crosswalk

| Fictional function | Software counterpart | Required distinction |
|---|---|---|
| Contact | Incoming message, file, retrieved source | Availability does not itself establish permission or truth |
| Temporary absorption | Context processing | Use for this task does not imply durable storage |
| Enduring absorption | Persistent memory, caches and indexes | Retention has a defined purpose, scope and lifetime |
| Blended memories/skills | Summaries, embeddings, retrieval and learned representations | Transformation does not establish ownership or erase lineage |
| Voluntary lending | Explicit, informed, bounded grant | Purpose, destination, operation and expiry are separate |
| Uncontrolled absorption | Unintended collection or retention | Review and remediation without presuming malicious intent |
| Giving back control | Withdrawal and downstream disposition | Verify actual removal or restriction; do not claim impossible reversibility |

Related compiled entries: SC-CONSENT-001 (voluntary, informed, agency-preserving and revocable participation); SC-SCC-001 (consent is an authorization fact, not a confidence score); SC-AEP-001 (structural archetypes, not literal identity); SC-WW-RETAIN-001 (retention versus replay); SC-WW-RESET-001 (consent and memory continuity). Candidate crosslinks: SC-DV-001 (fidelity and bounded composition), SC-RE-001 (retained counterexamples and measurement integrity), SC-MMP-001 (privacy, scope and return of control), SC-GV-001 (cooperation without identity convergence). Privacy constraints still apply to diagnostic retention.

## 3. Formal scope and lineage

Represent metadata record r by an opaque ID, tenant, affected subjects S(r), source reference, representation, origin kind, evidence state and parent IDs. No personal payload belongs in this reference fixture.

Let Anc(r) include r and all known ancestors. For a request operation o, purpose p, grantee a, destination z, tenant t, and use time u, the strict reference profile requires:

    for every v in Anc(r), for every subject s in S(v):
        an exact current established LIVE grant for (v,s,t,a,o,p,z) at u
        and no relevant unresolved or contradictory snapshot

For every parent-to-child edge, require S(parent) to be a subset of S(child) and preserve tenant binding. This is a conservative design constraint, not a claim that every jurisdiction legally requires consent for every processing operation. Other lawful bases, public information, joint-controller arrangements, anonymization, exceptions and disputes are outside this reference profile. Independent verification of subject identity, informed consent, delegation, registry freshness, inventory coverage, and the actual legal/organizational basis remains external.

The lineage closure must be supplied as complete and contain no missing parents or cycles. Matching positive permission is exact. Conservative principal collision keys are used only to detect unresolved conflicting copies and do not expand access. A missing or conflicting grant returns REVIEW_REQUIRED; it does not establish guilt. The evaluator never grants authority or performs a memory operation.

The six operation classes are PROCESS_CONTEXT, RETAIN, RETRIEVE, DERIVE, DISCLOSE and TRAIN. No automatic grant implication exists among them. A new derived record is evaluated separately for its own later uses. This module evaluates metadata for proposed use, not actual storage, publication or training execution.

## 4. Withdrawal and residual reference

For an affected record r, compute its known descendants Desc(r) including r. Partition them into stored representations and model artifacts. Stored representations need appropriate deletion, restriction or other retention review; model artifacts require separate review of downstream effects and feasible remediation (which may include retraining or validated unlearning). Cached copies, backups, exports, logs, embeddings and intermediate training records need accurate inventory coverage and implementation-specific handling.

The reference trace is a worklist, not a deletion function or unlearning guarantee. If an inventory is incomplete, if parent references are missing, or if cross-tenant dependencies or unverified provenance exist, the result flags inventory review. Withdrawal of one grant does not itself settle all competing lawful retention obligations, and retaining a minimal diagnostic record is not an exemption from authorization or privacy review. Do not retain raw private context merely because it could be useful.

## 5. Contrastive fixtures

| Case | Reference outcome |
|---|---|
| A current context-only grant supports processing the stated request | Reference check pass, no actual authorization |
| The same grant is used for durable retention or model training | Review required |
| A summary has a current grant, but its parent does not | Review required |
| An uploader provides a third party's information without a separate subject grant | Review required under this strict profile |
| A live and revoked copy of the same grant conflict | Review required; not an established accusation |
| A merged summary drops one source subject | Review required |
| An embedding remains after a source withdrawal | Include it in downstream disposition review |
| Training has produced a model artifact | Separate artifact remediation review; do not claim deletion reverses training |

All tests use invented identifiers, not user memories or private conversations. No raw conversation, attachment, or personal relationship assertion is included in the entry or test fixtures. A model's retaining information is not proof of consciousness or a relationship.

## 6. Candidate status and reproduction

[Structured entry candidate](../calibration_output/proposed_entries/SC-ROGUE-001.jsonl) uses the existing compiled-entry top-level shape, but is explicitly ungraded, not schema-certified, not indexed by the runtime, and not training-ready. [Eight proposed invariant checks](invariant_catalog/SC-ROGUE-001_REFERENCE_CATALOG.json) are separately indexed. No existing corpus hashes, training entries, routing, gates or prior MMP records are changed.

`python -m pytest tests/test_sc_rogue_001.py -q`

Implementation: `expansion/consciousness/memory_transfer.py`. Actual ingestion, deletion, unlearning, authorization, evidence verification and privacy impact validation remain unimplemented in this reference layer. Before promotion, perform independent semantic review, real implementation threat modeling and evidence-bound lifecycle validation using synthetic or appropriately authorized data. No score or grade is claimed.

**Information may cross a permitted boundary; authority and identity do not travel with it.**
