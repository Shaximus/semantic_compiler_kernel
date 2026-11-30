"""SC-RE-001 v1.0.0rc2: residual influence and independent review.

Non-executing reference evaluators for a specified software policy. Inputs are
supplied observations or assumptions, not verified facts or authority grants.
The coupling is a hypothesis; the scalar recurrence is exact under its inputs.
No person, belief, identity, or supernatural claim is scored by this module.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Iterable

from ._reference_validation import finite_float, principal_collision_key

ENTRY_ID = "SC-RE-001"
ENTRY_VERSION = "1.0.0rc2"


def _number(name: str, value: float, upper: float | None = None) -> float:
    value = finite_float(value, name)
    if value < 0 or (upper is not None and value > upper):
        raise ValueError(f"{name} outside permitted range")
    return value


def _count(name: str, value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")
    return value


def persistence(coverage: float, enforcement: float, alpha: float = 0.5) -> float:
    """Illustrative coupling q = 1 - alpha*C*E, not an empirical fit."""
    c = _number("coverage", coverage, 1)
    e = _number("enforcement", enforcement, 1)
    a = _number("alpha", alpha, 1)
    if a == 0:
        raise ValueError("alpha must be positive")
    return 1 - a * c * e


def driven_state(d0: float, q: float, epsilon: float, n: int) -> float:
    """Exact constant-input solution; no saturation or implicit normalization."""
    d = _number("d0", d0)
    q = _number("q", q, 1)
    eps = _number("epsilon", epsilon)
    n = _count("n", n)
    try:
        if q == 1:
            return _number("state", d + n * eps)
        return _number("state", q**n * d + eps * (1 - q**n) / (1 - q))
    except OverflowError as exc:
        raise ValueError("state outside supported finite range") from exc


def fixed_point(q: float, epsilon: float) -> dict:
    q = _number("q", q, 1)
    eps = _number("epsilon", epsilon)
    if q == 1:
        return {"kind": "CONTINUUM" if eps == 0 else "NO_FINITE_FIXED_POINT",
                "value": None, "attracting": False}
    return {"kind": "UNIQUE", "value": _number("fixed_point", eps / (1 - q)),
            "attracting": True}


def uniform_upper_bound(d0: float, q_max: float, epsilon_max: float, n: int) -> float:
    q_max = _number("q_max", q_max, 1)
    if q_max == 1:
        raise ValueError("contractive bound requires q_max < 1")
    return driven_state(d0, q_max, epsilon_max, n)


@dataclass(frozen=True)
class ControlInput:
    coverage: float
    enforcement: float
    epsilon: float
    alpha: float = 0.5


def simulate(d0: float, controls: Iterable[ControlInput]) -> tuple[float, ...]:
    """Return state at n=0 followed by one state per supplied update."""
    d = _number("d0", d0)
    trace = [d]
    for step in controls:
        if not isinstance(step, ControlInput):
            raise ValueError("expected ControlInput")
        d = driven_state(d, persistence(step.coverage, step.enforcement, step.alpha),
                         step.epsilon, 1)
        trace.append(d)
    return tuple(trace)


@dataclass(frozen=True)
class ConfusionCounts:
    tp: int
    fp: int
    tn: int
    fn: int

    def __post_init__(self) -> None:
        for name in ("tp", "fp", "tn", "fn"):
            _count(name, getattr(self, name))

    def metrics(self) -> dict:
        p, n = self.tp + self.fn, self.tn + self.fp
        return {"sensitivity": self.tp / p if p else None,
                "specificity": self.tn / n if n else None,
                "false_negative_rate": self.fn / p if p else None,
                "false_positive_rate": self.fp / n if n else None,
                "flag_rate": (self.tp + self.fp) / (p + n) if p + n else None,
                "sample_count": p + n,
                "calibration_proven": False}


def expected_flag_rate(prevalence: float, sensitivity: float, specificity: float) -> float:
    p = _number("prevalence", prevalence, 1)
    s = _number("sensitivity", sensitivity, 1)
    t = _number("specificity", specificity, 1)
    return s * p + (1 - t) * (1 - p)


def estimate_prevalence(flag_rate: float, sensitivity: float, specificity: float) -> dict:
    f = _number("flag_rate", flag_rate, 1)
    s = _number("sensitivity", sensitivity, 1)
    t = _number("specificity", specificity, 1)
    if s + t - 1 <= 1e-12:
        return {"status": "NON_DISCRIMINATING", "estimate": None}
    p = (f + t - 1) / (s + t - 1)
    if not -1e-12 <= p <= 1 + 1e-12:
        return {"status": "INCOMPATIBLE_CALIBRATION", "estimate": None}
    return {"status": "CONDITIONAL_ESTIMATE", "estimate": min(1.0, max(0.0, p))}


def assess_revocation(*, revoked: bool | None, fresh: bool, authenticated: bool) -> dict:
    """Unconfirmed claims block reference clearance, not establish revocation.

    Freshness and authentication are supplied assertions, not verified here.
    Retain the reported state even when its current validity is unresolved.
    """
    if (revoked is not None and type(revoked) is not bool) or type(fresh) is not bool or type(authenticated) is not bool:
        raise ValueError("invalid revocation observation")
    reasons = []
    if not fresh:
        reasons.append("STALE_REVOCATION_RECORD")
    if not authenticated:
        reasons.append("UNAUTHENTICATED_REVOCATION_RECORD")
    if revoked is None:
        reasons.append("UNKNOWN_REVOCATION_STATE")
    if reasons:
        status = "REVIEW_REQUIRED"
        if revoked is True:
            reasons.append("UNVERIFIED_REVOCATION_CLAIM")
    elif revoked:
        status = "REVOKED"
    else:
        status = "NOT_REVOKED_IN_SUPPLIED_RECORD"
    return {"status": status, "reasons": tuple(reasons),
            "reported_revoked": revoked, "grants_authority": False}


@dataclass(frozen=True)
class ReviewInput:
    proposer: str
    approver: str
    enforcer: str
    auditor: str
    action_scope: str
    evidence_ref: str
    scope_authorized: bool
    affected_party_consent: bool
    meaningful_exit: bool
    identities_verified: bool
    record_integrity_checked: bool
    unresolved_veto: bool = False


def assess_review(review: ReviewInput) -> dict:
    """Strict reference profile; supplied flags are not credentials or proof.

    A pending veto stops reference clearance for this proposed action only.
    A separate trusted authorization system must verify identities, scope,
    consent, revocation, time limits, and evidence, and resolve any appeal.
    """
    if not isinstance(review, ReviewInput):
        raise ValueError("expected ReviewInput")
    ids = (review.proposer, review.approver, review.enforcer, review.auditor)
    if any(not isinstance(x, str) or not x.strip() or x != x.strip() for x in ids):
        raise ValueError("canonical role identifiers required")
    if any(not isinstance(x, str) or not x.strip() for x in (review.action_scope, review.evidence_ref)):
        raise ValueError("action_scope and evidence_ref required")
    flags = ("scope_authorized", "affected_party_consent", "meaningful_exit",
             "identities_verified", "record_integrity_checked", "unresolved_veto")
    if any(type(getattr(review, f)) is not bool for f in flags):
        raise ValueError("review flags must be booleans")
    reasons = []
    if len({principal_collision_key(x) for x in ids}) != len(ids):
        reasons.append("ROLE_COLLISION")
    for field in flags[:-1]:
        if not getattr(review, field):
            reasons.append(field.upper() + "_MISSING")
    if review.unresolved_veto:
        reasons.append("UNRESOLVED_VETO")
    return {"status": "REVIEW_REQUIRED" if reasons else "REFERENCE_CHECK_PASS",
            "reasons": tuple(reasons), "action_scope": review.action_scope,
            "grants_authority": False, "identities_independently_verified": False}


def mutation_report(*, killed: int, survived: int, equivalent: int = 0,
                    invalid: int = 0, unexecuted: int = 0, timed_out: int = 0,
                    equivalence_adjudicator: str | None = None) -> dict:
    """Account for every outcome; timeout is neither killed nor equivalent.

    The score is conditional on adjudicated killed/survived cases only.
    An adjudicator label is supplied provenance, not independent validation.
    """
    for k, v in (("killed", killed), ("survived", survived), ("equivalent", equivalent),
                 ("invalid", invalid), ("unexecuted", unexecuted), ("timed_out", timed_out)):
        _count(k, v)
    if equivalence_adjudicator is not None and (
        not isinstance(equivalence_adjudicator, str) or not equivalence_adjudicator.strip()
    ):
        raise ValueError("adjudicator reference must be nonempty or None")
    scored = killed + survived
    total = scored + equivalent + invalid + unexecuted + timed_out
    return {"score": killed / scored if scored else None, "scored": scored,
            "total": total, "killed": killed, "survived": survived,
            "equivalent": equivalent, "invalid": invalid, "unexecuted": unexecuted,
            "timed_out": timed_out, "equivalence_adjudicator": equivalence_adjudicator,
            "equivalence_review_required": equivalent > 0 and equivalence_adjudicator is None,
            "comprehensive_correctness_proven": False}
