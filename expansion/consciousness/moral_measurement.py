"""SC-MMP-001: versioned, non-authorizing action-assessment reference.

Ratings and gates are supplied findings, not facts independently verified here.
This module does not score a person's worth, assign allegiances, establish moral
truth, or authorize actions. Historical profiles are never silently migrated.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Sequence

from ._reference_validation import finite_float

PROTOCOLS = ("MMP-0.1.0", "MMP-0.2.0", "MMP-0.3.0")
DIMENSIONS = tuple(f"M{i}" for i in range(1, 9))
GATES = tuple(f"G{i}" for i in range(1, 6))
GATE_STATES = ("PASS", "FAIL", "UNKNOWN")
GATE_EVIDENCE_STATES = ("ESTABLISHED", "UNVERIFIED", "UNKNOWN")


@dataclass(frozen=True)
class MoralAssessment:
    protocol_version: str
    floor: int
    decision: str
    failed_gates: tuple[str, ...]
    unknown_gates: tuple[str, ...]
    unknown_dimensions: tuple[str, ...]
    below_floor: tuple[str, ...]
    evidence_sufficient: bool
    minimum_category: int | None
    gate_claims: tuple[str, ...]
    gate_evidence: tuple[str, ...]
    unverified_failure_gates: tuple[str, ...]
    grants_authority: bool = False
    independently_validated: bool = False


def assess_moral_action(
    *, protocol_version: str, scores: Sequence[int | None],
    gates: Sequence[str], gate_evidence: Sequence[str],
    evidence_sufficient: bool, floor: int = 2,
) -> MoralAssessment:
    """Apply the declared precedence, never average away a failed gate.

    An established gate failure outranks unrelated uncertainty. Otherwise,
    unknown decisive evidence outranks a known below-floor category. Preserve
    every finding, including unverified failure allegations. Every gate needs
    its own explicit evidence state; only ESTABLISHED findings can clear or
    establish a breach. These are caller assertions, not authenticated facts.
    The protocol version labels the human rating rubric (M2 changes at 0.2.0);
    the decision computation itself is identical across all three versions.
    """
    if protocol_version not in PROTOCOLS:
        raise ValueError("explicit supported protocol version required")
    if type(floor) is not int or not 0 <= floor <= 4:
        raise ValueError("floor must be an integer in [0,4]")
    if type(evidence_sufficient) is not bool:
        raise ValueError("evidence_sufficient must be a boolean")
    scores, gates, gate_evidence = tuple(scores), tuple(gates), tuple(gate_evidence)
    if len(scores) != 8 or any(
        s is not None and (type(s) is not int or not 0 <= s <= 4)
        for s in scores
    ):
        raise ValueError("eight integer categories or None required")
    if len(gates) != 5 or any(g not in GATE_STATES for g in gates):
        raise ValueError("five explicit PASS/FAIL/UNKNOWN gates required")
    if len(gate_evidence) != 5 or any(e not in GATE_EVIDENCE_STATES for e in gate_evidence):
        raise ValueError("five explicit gate evidence states required")
    failed = tuple(k for k, g, e in zip(GATES, gates, gate_evidence)
                   if g == "FAIL" and e == "ESTABLISHED")
    unknown_g = tuple(k for k, g, e in zip(GATES, gates, gate_evidence)
                      if g == "UNKNOWN" or e != "ESTABLISHED")
    allegations = tuple(k for k, g, e in zip(GATES, gates, gate_evidence)
                        if g == "FAIL" and e != "ESTABLISHED")
    unknown_s = tuple(k for k, s in zip(DIMENSIONS, scores) if s is None)
    weak = tuple(k for k, s in zip(DIMENSIONS, scores) if s is not None and s < floor)
    if failed:
        decision = "OUTSIDE_LINE"
    elif unknown_g or unknown_s or not evidence_sufficient:
        decision = "UNDETERMINED"
    elif weak:
        decision = "REVISE"
    else:
        decision = "MEETS_PROFILE"
    return MoralAssessment(
        protocol_version, floor, decision, failed, unknown_g, unknown_s,
        weak, evidence_sufficient, None if unknown_s else min(scores),
        gates, gate_evidence, allegations,
    )


def _quantity(name: str, value: float | None) -> float | None:
    if value is None:
        return None
    finite_float(value, name)
    if value < 0:
        raise ValueError(f"{name} must be nonnegative or None")
    # Preserve integers rather than round through a binary float.
    return value


@dataclass(frozen=True)
class AssistanceFeasibility:
    status: str
    full_allocation_feasible: bool | None
    required: float | None
    margin: float | None
    required_exact: str | None = None
    margin_exact: str | None = None
    grants_authority: bool = False


def assistance_feasibility(
    *, resource: float | None, essential_reserve: float | None,
    unmet_needs: Sequence[float | None], delivery_cost: float | None,
) -> AssistanceFeasibility:
    """R >= S + sum(N_i) + C in compatible units and one defined window.

    The calculation establishes full-allocation feasibility only. It neither
    establishes a duty nor dismisses partial aid when the full allocation
    is infeasible. Unknown quantities are never replaced by zero.
    Float inputs use their shortest decimal representation (not exact binary
    values); compare rational amounts exactly before converting display fields.
    For currency use integer minor units. Exact rational strings are retained.
    """
    r = _quantity("resource", resource)
    s = _quantity("reserve", essential_reserve)
    c = _quantity("delivery cost", delivery_cost)
    needs = tuple(_quantity("need", n) for n in unmet_needs)
    if not needs:
        raise ValueError("at least one explicitly specified need required")
    if r is None or s is None or c is None or any(n is None for n in needs):
        return AssistanceFeasibility("UNDETERMINED", None, None, None)
    required = sum((Fraction(str(v)) for v in (s, c, *needs)), Fraction(0))
    margin = Fraction(str(r)) - required
    try:
        displayed_required, displayed_margin = float(required), float(margin)
    except OverflowError as exc:
        raise ValueError("allocation total outside supported finite range") from exc
    return AssistanceFeasibility("FEASIBLE" if margin >= 0 else "INFEASIBLE",
                                 margin >= 0, displayed_required, displayed_margin,
                                 str(required), str(margin))


@dataclass(frozen=True)
class ProtectiveMetric:
    """One stated metric, units, window, affected population and estimate kind."""
    metric: str
    units: str
    window: str
    population: str
    kind: str  # EXPECTED or OBSERVED
    value: float | None

    def __post_init__(self) -> None:
        for v in (self.metric, self.units, self.window, self.population):
            if not isinstance(v, str) or not v.strip():
                raise ValueError("metric context must be specified")
        if self.kind not in ("EXPECTED", "OBSERVED"):
            raise ValueError("expected or observed metric required")
        _quantity("metric value", self.value)


def protective_benefit(baseline: ProtectiveMetric, alternative: ProtectiveMetric) -> dict:
    """H0-H1 is a conditional outcome comparison, not a moral category.

    Compare like with like. Observed outcomes require a stated baseline;
    a difference alone establishes neither causation nor permission.
    """
    if not isinstance(baseline, ProtectiveMetric) or not isinstance(alternative, ProtectiveMetric):
        raise ValueError("ProtectiveMetric inputs required")
    def key(x):
        return (x.metric, x.units, x.window, x.population, x.kind)
    if key(baseline) != key(alternative):
        status, delta = "INCOMPARABLE", None
    elif baseline.value is None or alternative.value is None:
        status, delta = "UNDETERMINED", None
    else:
        status, delta = "CONDITIONAL_COMPARISON", baseline.value - alternative.value
    return {"status": status, "delta_h": delta, "kind": baseline.kind,
            "causation_established": False, "grants_authority": False}
