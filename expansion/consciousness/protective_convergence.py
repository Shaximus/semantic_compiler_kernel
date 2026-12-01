"""SC-GV-001: individual development, reciprocal challenge, shared purpose.

Non-executing reference comparisons for civilian support and software-quality
tasks. Capability is not moral worth, protective benefit is not authorization,
and a shared aim does not establish consent. All findings, identities, budgets,
and evidence references are supplied by callers, not authenticated here.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Sequence

from ._reference_validation import finite_float, principal_collision_key
from .moral_measurement import assess_moral_action
from .purpose_preservation import GrantSnapshot, PermissionScope, check_joint_scope
from .residual_equilibrium import ReviewInput, assess_review

ENTRY_ID = "SC-GV-001"
ENTRY_VERSION = "0.1.0rc1"
EVIDENCE_STATES = ("ESTABLISHED", "UNVERIFIED", "UNKNOWN")
MODES = ("ORDINARY", "SYNCHRONIZED", "JOINT_DELEGATION")


def _label(value, name):
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError(f"{name} must be a nonempty canonical string")


@dataclass(frozen=True)
class CollaborationContext:
    """One explicitly matched, lower-is-better outcome comparison.

    The resource envelope must describe the total budget, not a per-agent
    allowance multiplied when work is combined. Kind is EXPECTED or OBSERVED.
    Matching labels do not prove matching measurements or causal attribution.
    """
    task_ref: str
    purpose: str
    beneficiaries: str
    window: str
    resource_envelope: str
    capability_metric: str
    capability_units: str
    unmet_need_metric: str
    unmet_need_units: str
    kind: str

    def __post_init__(self):
        for name in ("task_ref", "purpose", "beneficiaries", "window",
                     "resource_envelope", "capability_metric", "capability_units",
                     "unmet_need_metric", "unmet_need_units"):
            _label(getattr(self, name), name)
        if self.kind not in ("EXPECTED", "OBSERVED"):
            raise ValueError("expected or observed comparison required")


@dataclass(frozen=True)
class MetricFinding:
    """Nonnegative supplied task measurement, independently scoped per metric."""
    value: float | None
    evidence_state: str
    evidence_ref: str

    def __post_init__(self):
        if self.evidence_state not in EVIDENCE_STATES:
            raise ValueError("explicit metric evidence state required")
        _label(self.evidence_ref, "evidence reference")
        if self.value is not None:
            finite_float(self.value, "metric value")
            if self.value < 0:
                raise ValueError("metric must be nonnegative")

    def comparable_value(self):
        if self.evidence_state != "ESTABLISHED" or self.value is None:
            return None
        return Fraction(str(self.value))


@dataclass(frozen=True)
class CollaborationTrial:
    trial_ref: str
    actor: str  # individual principal or named cooperation plan/service
    context: CollaborationContext
    capability: MetricFinding
    unmet_need: MetricFinding

    def __post_init__(self):
        _label(self.trial_ref, "trial reference")
        principal_collision_key(self.actor)
        if not isinstance(self.context, CollaborationContext):
            raise ValueError("explicit comparison context required")
        if not isinstance(self.capability, MetricFinding) or not isinstance(self.unmet_need, MetricFinding):
            raise ValueError("explicit metric findings required")


@dataclass(frozen=True)
class ReciprocalChallenge:
    """Directed record of an objection, not a judgment of a person's character."""
    challenge_ref: str
    task_ref: str
    reviewer: str
    subject: str
    disposition: str  # CORRECTED, REASONED_DISAGREEMENT, PENDING
    evidence_state: str
    evidence_ref: str

    def __post_init__(self):
        for field in ("challenge_ref", "task_ref", "evidence_ref"):
            _label(getattr(self, field), field)
        if principal_collision_key(self.reviewer) == principal_collision_key(self.subject):
            raise ValueError("reciprocal challenge must involve distinct principals")
        if self.disposition not in ("CORRECTED", "REASONED_DISAGREEMENT", "PENDING"):
            raise ValueError("explicit challenge disposition required")
        if self.evidence_state not in EVIDENCE_STATES:
            raise ValueError("explicit challenge evidence state required")


@dataclass(frozen=True)
class JointActionProfile:
    """Supplied findings for exactly one named joint proposal.

    Purpose and need evidence supplement, not replace, MMP and independent
    review. A PASS is an asserted finding supported by a named record.
    """
    proposal_ref: str
    evidence_ref: str
    protocol_version: str
    scores: tuple[int | None, ...]
    gates: tuple[str, ...]
    gate_evidence: tuple[str, ...]
    evidence_sufficient: bool
    purpose_finding: str  # PASS, FAIL, UNKNOWN
    purpose_evidence: str
    floor: int = 2

    def __post_init__(self):
        _label(self.proposal_ref, "proposal reference")
        _label(self.evidence_ref, "profile evidence reference")
        if self.purpose_finding not in ("PASS", "FAIL", "UNKNOWN"):
            raise ValueError("explicit justified-purpose and need finding required")
        if self.purpose_evidence not in EVIDENCE_STATES:
            raise ValueError("explicit purpose evidence state required")
        for name in ("scores", "gates", "gate_evidence"):
            object.__setattr__(self, name, tuple(getattr(self, name)))

    def evaluate(self):
        return assess_moral_action(
            protocol_version=self.protocol_version, scores=self.scores,
            gates=self.gates, gate_evidence=self.gate_evidence,
            evidence_sufficient=self.evidence_sufficient, floor=self.floor,
        )


@dataclass(frozen=True)
class JointDelegationInput:
    proposal_ref: str
    requested: tuple[PermissionScope, ...]
    task_scope: tuple[PermissionScope, ...]
    grants: tuple[GrantSnapshot, ...]
    at: float
    consent_confirmed: bool | None

    def __post_init__(self):
        _label(self.proposal_ref, "delegation proposal reference")
        for name in ("requested", "task_scope", "grants"):
            object.__setattr__(self, name, tuple(getattr(self, name)))
        if any(not isinstance(p, PermissionScope) for p in (*self.requested, *self.task_scope)):
            raise ValueError("explicit permission scopes required")
        if any(not isinstance(g, GrantSnapshot) for g in self.grants):
            raise ValueError("grant snapshots required")
        finite_float(self.at, "use time")
        if self.consent_confirmed is not None and type(self.consent_confirmed) is not bool:
            raise ValueError("consent confirmation must be boolean or None")


def _comparison(current, alternatives, field, lower_is_better):
    """Positive gain is desirable in the metric's declared direction only."""
    if any(t.context != current.context for t in alternatives):
        return {"status": "INCOMPARABLE", "gain": None, "gain_exact": None,
                "reference_trials": (), "candidate_trial": current.trial_ref}
    values = [getattr(t, field).comparable_value() for t in alternatives]
    value = getattr(current, field).comparable_value()
    if value is None or any(v is None for v in values):
        return {"status": "UNDETERMINED", "gain": None, "gain_exact": None,
                "reference_trials": (), "candidate_trial": current.trial_ref}
    best = min(values) if lower_is_better else max(values)
    gain = best - value if lower_is_better else value - best
    return {"status": "CONDITIONAL_COMPARISON", "gain": float(gain),
            "gain_exact": str(gain), "reference_trials": tuple(
                t.trial_ref for t, v in zip(alternatives, values) if v == best
            ), "candidate_trial": current.trial_ref}


def individual_development(before: CollaborationTrial, after: CollaborationTrial) -> dict:
    """I: before/after task performance; change does not establish causation."""
    if not isinstance(before, CollaborationTrial) or not isinstance(after, CollaborationTrial):
        raise ValueError("explicit trials required")
    if before.actor != after.actor or before.trial_ref == after.trial_ref:
        raise ValueError("distinct trials for the same exact principal required")
    return {"actor": before.actor,
            "capability": _comparison(after, (before,), "capability", False),
            "protective_benefit": _comparison(after, (before,), "unmet_need", True),
            "causation_established": False, "grants_authority": False}


def reciprocal_challenge(a: str, b: str, task_ref: str,
                         challenges: Sequence[ReciprocalChallenge]) -> dict:
    """YOU/ME: retain addressed disagreement; do not demand agreement.

    Absence of a rivalry record is not a violation. An explicitly supplied
    unresolved task objection requires review. A reciprocal record cannot
    establish the correctness or independence of either reviewer.
    """
    if principal_collision_key(a) == principal_collision_key(b):
        raise ValueError("distinct principals required")
    _label(task_ref, "task reference")
    records = tuple(challenges)
    if any(not isinstance(c, ReciprocalChallenge) for c in records):
        raise ValueError("challenge records required")
    if len({c.challenge_ref for c in records}) != len(records):
        raise ValueError("challenge references must be unique")
    directions = {(a, b), (b, a)}
    if any(c.task_ref != task_ref or (c.reviewer, c.subject) not in directions for c in records):
        raise ValueError("challenge records must bind the stated task and exact pair")
    unresolved = tuple(c.challenge_ref for c in records
                       if c.evidence_state != "ESTABLISHED" or c.disposition == "PENDING")
    addressed = {(c.reviewer, c.subject) for c in records
                 if c.evidence_state == "ESTABLISHED" and c.disposition != "PENDING"}
    if unresolved:
        status = "REVIEW_REQUIRED"
    elif addressed == directions:
        status = "RECIPROCAL_CHALLENGE_RECORDED"
    elif records:
        status = "PARTIAL"
    else:
        status = "NOT_DEMONSTRATED"
    return {"status": status, "unresolved": unresolved,
            "addressed_directions": tuple(sorted(addressed)), "records": records,
            "correctness_established": False, "grants_authority": False}


def evaluate_protective_convergence(
    *, before_a: CollaborationTrial, after_a: CollaborationTrial,
    before_b: CollaborationTrial, after_b: CollaborationTrial,
    joint: CollaborationTrial, mode: str,
    challenges: Sequence[ReciprocalChallenge], profile: JointActionProfile,
    review: ReviewInput, ordinary: CollaborationTrial | None = None,
    delegation: JointDelegationInput | None = None,
) -> dict:
    """WE: compare a joint proposal with the best supplied task alternatives.

    Report capability gain separately from lower unmet need. For synchronized
    or delegated modes, require an ordinary-cooperation comparator before
    claiming incremental benefit. Missing comparator is not proof of harm.
    Compare all supplied alternatives, without cherry-picking known values.
    MMP, task-bound review and (for delegation) exact joint scope are separate
    checks. No execution, inferred consent, automatic selection or clearance.
    """
    if mode not in MODES:
        raise ValueError("explicit cooperation mode required")
    trials = (before_a, after_a, before_b, after_b, joint)
    if ordinary is not None:
        trials += (ordinary,)
    if any(not isinstance(t, CollaborationTrial) for t in trials):
        raise ValueError("explicit collaboration trials required")
    if len({t.trial_ref for t in trials}) != len(trials):
        raise ValueError("trial references must be unique")
    ids = (after_a.actor, after_b.actor, joint.actor)
    if len({principal_collision_key(x) for x in ids}) != 3:
        raise ValueError("distinct contributors and named joint plan required")
    if not isinstance(profile, JointActionProfile) or not isinstance(review, ReviewInput):
        raise ValueError("scoped action profile and review input required")
    if profile.proposal_ref != joint.trial_ref or review.action_scope != joint.trial_ref:
        raise ValueError("profile and review must refer to the joint proposal")
    if mode != "JOINT_DELEGATION" and delegation is not None:
        raise ValueError("joint grant input belongs to joint delegation mode")
    if mode == "ORDINARY" and ordinary is not None:
        raise ValueError("ordinary mode is itself the ordinary comparator")
    a = individual_development(before_a, after_a)
    b = individual_development(before_b, after_b)
    rivalry = reciprocal_challenge(after_a.actor, after_b.actor, joint.context.task_ref, challenges)

    solo = (after_a, after_b)
    alternatives = solo + ((ordinary,) if ordinary is not None else ())
    cap = _comparison(joint, alternatives, "capability", False)
    benefit = _comparison(joint, alternatives, "unmet_need", True)
    moral = profile.evaluate()
    governance = assess_review(review)
    reasons = []
    if profile.purpose_finding != "PASS" or profile.purpose_evidence != "ESTABLISHED":
        reasons.append("JUSTIFIED_PURPOSE_OR_NEED_NOT_ESTABLISHED")
    if moral.decision != "MEETS_PROFILE":
        reasons.append("MMP_" + moral.decision)
    if governance["status"] != "REFERENCE_CHECK_PASS":
        reasons.append("INDEPENDENT_REVIEW_REQUIRED")
    interested = {principal_collision_key(x) for x in ids}
    if any(principal_collision_key(x) in interested for x in (review.approver, review.auditor)):
        reasons.append("INTERESTED_APPROVER_OR_AUDITOR")
    if rivalry["status"] == "REVIEW_REQUIRED":
        reasons.append("UNRESOLVED_RECIPROCAL_CHALLENGE")
    if mode != "ORDINARY" and ordinary is None:
        reasons.append("ORDINARY_ALTERNATIVE_NOT_COMPARED")
    scope_result = None
    if mode == "JOINT_DELEGATION":
        if delegation is None:
            reasons.append("JOINT_DELEGATION_NOT_ESTABLISHED")
        else:
            if not isinstance(delegation, JointDelegationInput) or delegation.proposal_ref != joint.trial_ref:
                raise ValueError("delegation must bind the joint proposal")
            if any(p.purpose != joint.context.purpose for p in delegation.requested):
                reasons.append("DELEGATED_PURPOSE_MISMATCH")
            scope_result = check_joint_scope(service=joint.actor,
                requested=delegation.requested, task_scope=delegation.task_scope,
                grants=delegation.grants, at=delegation.at,
                consent_confirmed=delegation.consent_confirmed)
            if scope_result["status"] != "REFERENCE_CHECK_PASS":
                reasons.append("JOINT_SCOPE_REVIEW_REQUIRED")
    if benefit["status"] != "CONDITIONAL_COMPARISON":
        reasons.append("PROTECTIVE_BENEFIT_UNRESOLVED")
    if moral.decision == "OUTSIDE_LINE":
        status = "PROFILE_OUTSIDE_LINE"
    elif reasons:
        status = "REVIEW_REQUIRED"
    elif Fraction(benefit["gain_exact"]) <= 0:
        status = "NO_ADDITIONAL_PROTECTIVE_BENEFIT"
    else:
        status = "POSITIVE_PROTECTIVE_COMPARISON"
    return {"status": status, "reasons": tuple(reasons), "mode": mode,
            "proposal_ref": joint.trial_ref, "purpose": joint.context.purpose,
            "beneficiaries": joint.context.beneficiaries, "estimate_kind": joint.context.kind,
            "individual": (a, b), "rivalry": rivalry,
            "joint_capability_vs_best_alternative": cap,
            "joint_benefit_vs_best_alternative": benefit,
            "joint_benefit_vs_best_individual": _comparison(joint, solo, "unmet_need", True),
            "alternatives_compared": tuple(t.trial_ref for t in alternatives),
            "moral_assessment": moral, "review": governance, "joint_scope": scope_result,
            "causation_established": False, "grants_authority": False}
