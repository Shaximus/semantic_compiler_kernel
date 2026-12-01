"""SC-CIRCUS-001 / SC-EXIT-001: policy recurrence and voluntary disengagement.

Explicit, non-executing reference checks for software governance and peaceful
civilian collaboration. Inputs are supplied findings, not authenticated facts.
Never score people, infer motives, adjudicate guilt, enforce control, or require
permission to leave an unsafe encounter. No physical confrontation tactics.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Sequence

from ._reference_validation import finite_float, principal_collision_key
from .moral_measurement import assess_moral_action, PROTOCOLS

CIRCUS_ENTRY_ID = "SC-CIRCUS-001"
EXIT_ENTRY_ID = "SC-EXIT-001"
ENTRY_VERSION = "0.1.0rc1"
EVIDENCE_STATES = ("ESTABLISHED", "UNVERIFIED", "UNKNOWN")
FINDINGS = ("PASS", "FAIL", "UNKNOWN")
OPTION_KINDS = ("DISENGAGE", "PAUSE", "MEDIATED_CONTINUATION", "ORDINARY_CONTINUATION")


def _label(value, name):
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError(f"{name} must be a nonempty canonical string")


@dataclass(frozen=True)
class ScopedFinding:
    """A supplied claim with its own evidence state and opaque reference."""
    scope_ref: str
    finding: str
    evidence_state: str
    evidence_ref: str

    def __post_init__(self):
        _label(self.scope_ref, "finding scope")
        _label(self.evidence_ref, "evidence reference")
        if self.finding not in FINDINGS or self.evidence_state not in EVIDENCE_STATES:
            raise ValueError("explicit finding and evidence state required")

    def established(self, scope_ref):
        if self.scope_ref != scope_ref:
            raise ValueError("finding must bind exact scope")
        return self.finding if self.evidence_state == "ESTABLISHED" else "UNKNOWN"


@dataclass(frozen=True)
class PolicyContext:
    """Matched policy, effect, affected group and rubric; not a person score."""
    policy_ref: str
    action_scope: str
    affected_population: str
    comparison_basis: str  # matched workloads/exposure, units and windows
    protocol_version: str
    floor: int = 2

    def __post_init__(self):
        for name in ("policy_ref", "action_scope", "affected_population", "comparison_basis"):
            _label(getattr(self, name), name)
        if self.protocol_version not in PROTOCOLS:
            raise ValueError("explicit supported protocol required")
        if type(self.floor) is not int or not 0 <= self.floor <= 4:
            raise ValueError("floor must be integer in [0,4]")


@dataclass(frozen=True)
class PolicyObservation:
    observation_ref: str
    context: PolicyContext
    authority: str
    scores: tuple[int | None, ...]
    gates: tuple[str, ...]
    gate_evidence: tuple[str, ...]
    evidence_sufficient: bool
    evidence_ref: str
    # Optional popularity signal for diagnostics only; never a decision input.
    approval_count: int | None = None
    # Optional time of observation on any one clock shared by the two observations
    # being compared. Used only to check which observation is the later one.
    observed_at: float | None = None

    def __post_init__(self):
        _label(self.observation_ref, "observation reference")
        _label(self.evidence_ref, "evidence reference")
        principal_collision_key(self.authority)
        if not isinstance(self.context, PolicyContext):
            raise ValueError("matched policy context required")
        for name in ("scores", "gates", "gate_evidence"):
            object.__setattr__(self, name, tuple(getattr(self, name)))
        if self.approval_count is not None and (
            type(self.approval_count) is not int or self.approval_count < 0
        ):
            raise ValueError("approval count must be nonnegative integer or None")
        if self.observed_at is not None:
            finite_float(self.observed_at, "observation time")
        self.assess()

    def assess(self):
        return assess_moral_action(protocol_version=self.context.protocol_version,
            scores=self.scores, gates=self.gates, gate_evidence=self.gate_evidence,
            evidence_sufficient=self.evidence_sufficient, floor=self.context.floor)


def assess_authority_transition(*, before: PolicyObservation, after: PolicyObservation,
                                mechanism_review: ScopedFinding) -> dict:
    """Compare a specified policy before/after a change of authority.

    ``before`` and ``after`` are keyword-only: transposing them turns a correction
    into a regression. When both observations carry ``observed_at`` the later one
    must be later (``order_basis`` is ``OBSERVED_AT``); otherwise the order rests
    on the argument names alone (``ARGUMENT_NAMES_ONLY``).

    Repeated established failures of the same gate category are a recurrence
    signal, not proof of the same causal mechanism. A positive correction
    requires prior established failure, comparable current profile, and an
    explicitly established policy/incentive review. No global conclusions
    about the authority or system, and no automatic punitive action.
    """
    if not isinstance(before, PolicyObservation) or not isinstance(after, PolicyObservation):
        raise ValueError("explicit policy observations required")
    if before.observation_ref == after.observation_ref:
        raise ValueError("distinct observation references required")
    if not isinstance(mechanism_review, ScopedFinding):
        raise ValueError("explicit policy/incentive review required")
    if before.observed_at is not None and after.observed_at is not None:
        if not after.observed_at > before.observed_at:
            raise ValueError("the later observation must have a later observed_at")
        order_basis = "OBSERVED_AT"
    else:
        order_basis = "ARGUMENT_NAMES_ONLY"
    review_state = mechanism_review.established(after.observation_ref)
    old, new = before.assess(), after.assess()
    comparable = before.context == after.context
    changed = principal_collision_key(before.authority) != principal_collision_key(after.authority)
    prior_failed, current_failed = set(old.failed_gates), set(new.failed_gates)
    repeated = tuple(g for g in old.failed_gates if g in current_failed) if comparable else ()
    corrected = tuple(g for g in old.failed_gates if g not in current_failed
                      and new.gate_claims[int(g[1:])-1] == "PASS"
                      and new.gate_evidence[int(g[1:])-1] == "ESTABLISHED") if comparable else ()
    if not comparable:
        status = "INCOMPARABLE"
    elif repeated:
        status = "REPEATED_ESTABLISHED_GATE_FAILURE"
    elif current_failed:
        status = "CURRENT_ESTABLISHED_GATE_FAILURE"
    elif new.decision == "UNDETERMINED" or old.decision == "UNDETERMINED":
        status = "UNDETERMINED"
    elif new.decision == "REVISE":
        status = "CURRENT_PROFILE_REQUIRES_REVISION"
    elif prior_failed and len(corrected) == len(prior_failed):
        status = ("CONDITIONAL_POLICY_CORRECTION" if review_state == "PASS"
                  else "CORRECTION_NOT_SUPPORTED_BY_MECHANISM_REVIEW" if review_state == "FAIL"
                  else "CORRECTION_MECHANISM_REVIEW_REQUIRED")
    else:
        status = "NO_PRIOR_ESTABLISHED_GATE_FAILURE"
    return {"status": status, "authority_label_changed": changed,
            "same_policy_context": comparable, "before": old, "after": new,
            "repeated_gate_categories": repeated, "corrected_gate_categories": corrected,
            "mechanism_review": mechanism_review, "mechanism_finding": review_state,
            "approval_counts": (before.approval_count, after.approval_count),
            "order_basis": order_basis,
            "causal_mechanism_established": False, "identity_authenticated": False,
            "grants_authority": False}


@dataclass(frozen=True)
class ExitContext:
    interaction_ref: str
    purpose: str
    beneficiaries: str
    comparison_window: str
    resource_envelope: str
    safety_metric: str
    units: str
    estimate_kind: str

    def __post_init__(self):
        for name in ("interaction_ref", "purpose", "beneficiaries", "comparison_window",
                     "resource_envelope", "safety_metric", "units"):
            _label(getattr(self, name), name)
        if self.estimate_kind not in ("EXPECTED", "OBSERVED"):
            raise ValueError("explicit estimate kind required")


@dataclass(frozen=True)
class PeacefulOption:
    """A supplied peaceful option, not an instruction to confront anyone.

    availability: feasible in the stated setting.
    safety: proportionate safety assessment for the affected people.
    agency: voluntary, no imposed participation or retaliation.
    obligations: relevant duties addressed, or no applicable duty established.
    These independent findings bind the option reference. An UNKNOWN does not
    become a violation. No option can require someone to remain in danger.
    """
    option_ref: str
    kind: str
    context: ExitContext
    availability: ScopedFinding
    safety: ScopedFinding
    agency: ScopedFinding
    obligations: ScopedFinding
    remaining_need: float | None
    metric_evidence_state: str
    metric_evidence_ref: str

    def __post_init__(self):
        _label(self.option_ref, "option reference")
        _label(self.metric_evidence_ref, "metric evidence reference")
        if self.kind not in OPTION_KINDS or not isinstance(self.context, ExitContext):
            raise ValueError("explicit peaceful option and context required")
        for field in ("availability", "safety", "agency", "obligations"):
            value = getattr(self, field)
            if not isinstance(value, ScopedFinding):
                raise ValueError("explicit scoped finding required")
            value.established(self.option_ref)
        if self.metric_evidence_state not in EVIDENCE_STATES:
            raise ValueError("explicit metric evidence required")
        if self.remaining_need is not None:
            finite_float(self.remaining_need, "remaining need")
            if self.remaining_need < 0:
                raise ValueError("remaining need must be nonnegative")

    def finding_states(self):
        return {field: getattr(self, field).established(self.option_ref)
                for field in ("availability", "safety", "agency", "obligations")}

    def metric(self):
        if self.metric_evidence_state != "ESTABLISHED" or self.remaining_need is None:
            return None
        return Fraction(str(self.remaining_need))


def assess_sovereign_disengagement(
    *, exit_option: PeacefulOption, alternatives: Sequence[PeacefulOption],
    accountability_plan: ScopedFinding | None = None,
) -> dict:
    """Separate voluntary exit, comparative outcomes and later accountability.

    The reference comparison is not a permission check on a person's right to
    leave. Missing alternatives, incomplete evidence, or a pending accountability
    plan must never be used to require remaining in danger. A known duty is a
    planning consideration, not a license for coercion. Evidence preservation
    is subject to privacy, safety and lawful retention; never prerequisite to exit.

    Compare only supplied, matched, established feasible safe voluntary options
    with addressed obligations. Unresolved alternatives prevent a comparative
    superiority claim; established disqualifying findings are retained explicitly.

    ``accountability_plan`` is optional. A record that is absent, or filed under
    another interaction, is reported in ``accountability_status`` and changes
    nothing else: the exit findings are returned either way.
    """
    if not isinstance(exit_option, PeacefulOption) or exit_option.kind != "DISENGAGE":
        raise ValueError("explicit disengagement option required")
    if accountability_plan is None:
        accountability_status = "NOT_SUPPLIED"
    elif not isinstance(accountability_plan, ScopedFinding):
        raise ValueError("accountability finding must be a ScopedFinding or None")
    elif accountability_plan.scope_ref != exit_option.context.interaction_ref:
        accountability_status = "RECORD_BOUND_TO_OTHER_INTERACTION"
    elif accountability_plan.established(exit_option.context.interaction_ref) == "PASS":
        accountability_status = "SUPPLIED_PLAN_ADDRESSED"
    else:
        accountability_status = "SEPARATE_FOLLOWUP_REVIEW"
    alternatives = tuple(alternatives)
    if any(not isinstance(a, PeacefulOption) for a in alternatives):
        raise ValueError("explicit peaceful alternatives required")
    refs = (exit_option.option_ref,) + tuple(a.option_ref for a in alternatives)
    if len(set(refs)) != len(refs):
        raise ValueError("option references must be unique")
    state = exit_option.finding_states()
    if "FAIL" in (state["availability"], state["safety"], state["agency"]):
        safety_status = "SAFER_OR_FREER_EXIT_PLAN_NEEDED"
    elif "UNKNOWN" in (state["availability"], state["safety"], state["agency"]):
        safety_status = "EXIT_CONDITIONS_UNRESOLVED"
    else:
        safety_status = "SUPPLIED_SAFE_VOLUNTARY_EXIT_FINDINGS"
    obligations_status = {"PASS":"ADDRESSED_IN_SUPPLIED_RECORD",
                          "FAIL":"OBLIGATION_HANDOFF_REVIEW_REQUIRED",
                          "UNKNOWN":"OBLIGATIONS_UNRESOLVED"}[state["obligations"]]
    excluded, unknown, eligible = [], [], []
    mismatch = tuple(a.option_ref for a in alternatives if a.context != exit_option.context)
    for alt in alternatives:
        if alt.context != exit_option.context:
            continue
        findings = alt.finding_states()
        if "FAIL" in findings.values():
            excluded.append(alt.option_ref)
        elif "UNKNOWN" in findings.values() or alt.metric() is None:
            unknown.append(alt.option_ref)
        else:
            eligible.append(alt)
    gain = None
    best_refs = ()
    if mismatch:
        comparison = "INCOMPARABLE_CONTEXT"
    elif ("FAIL" in state.values()):
        comparison = "EXIT_PLAN_REVIEW_REQUIRED"
    elif "UNKNOWN" in state.values() or exit_option.metric() is None or unknown:
        comparison = "UNDETERMINED"
    elif not eligible:
        comparison = "NO_ESTABLISHED_COMPARATOR"
    else:
        best = min(a.metric() for a in eligible)
        gain = best - exit_option.metric()
        best_refs = tuple(a.option_ref for a in eligible if a.metric() == best)
        comparison = ("LOWER_REMAINING_NEED" if gain > 0 else
                      "EQUAL_REMAINING_NEED" if gain == 0 else "HIGHER_REMAINING_NEED")
    return {"safety_status": safety_status, "exit_findings": state,
            "obligations_status": obligations_status,
            "comparison_status": comparison, "gain_exact": None if gain is None else str(gain),
            "best_comparator_refs": best_refs, "excluded_options": tuple(excluded),
            "unresolved_options": tuple(unknown), "incomparable_options": mismatch,
            "accountability_status": accountability_status,
            "accountability_plan": accountability_plan,
            "requires_permission_to_leave": False,
            "requires_evidence_before_leaving": False,
            "concedes_dispute": False, "establishes_wrongdoing": False,
            "grants_authority": False, "causation_established": False}
