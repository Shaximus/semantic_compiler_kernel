"""Deterministic SAL review reference, not an Rx engine or permission service.

Every evidence/authority flag is supplied by a trusted fixture or adapter.
This module neither verifies an engine receipt cryptographically nor executes an
action. Functional resource appraisal is not an estimate of felt experience.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping


def _number(x):
    return type(x) in (int, float) and isfinite(x)


def _integer(x):
    return type(x) is int and x >= 0


@dataclass(frozen=True)
class Need:
    lower: float | None
    upper: float | None
    warning: float
    target: float
    scale: float = 100.0

    def __post_init__(self):
        if (self.lower is None and self.upper is None or
            any(x is not None and not _number(x) for x in (self.lower, self.upper)) or
            not _number(self.warning) or self.warning < 0 or
            not _number(self.scale) or self.scale <= 0 or
            not _number(self.target) or
            self.lower is not None and self.target < self.lower or
            self.upper is not None and self.target > self.upper):
            raise ValueError("invalid need profile")

    def breaches(self, lo, hi):
        return (max(0.0, self.lower-lo) if self.lower is not None else 0.0,
                max(0.0, hi-self.upper) if self.upper is not None else 0.0)

    def margin(self, x):
        distances = []
        if self.lower is not None:
            distances.append(x-self.lower)
        if self.upper is not None:
            distances.append(self.upper-x)
        return min(distances)/self.scale


@dataclass(frozen=True)
class State:
    actor: str
    world: str
    profile: str
    version: int
    tick: int
    values: Mapping[str, float]
    receipt: str
    verified: bool


def state_ok(s, profile, now, age):
    return (isinstance(s, State) and isinstance(profile, Mapping) and bool(profile)
            and all(isinstance(n, Need) for n in profile.values())
            and all(isinstance(x, str) and bool(x) for x in
                    (s.actor, s.world, s.profile, s.receipt))
            and s.verified is True and _integer(s.version) and _integer(s.tick)
            and _integer(now) and _integer(age) and 0 <= now-s.tick <= age
            and isinstance(s.values, Mapping) and set(s.values) == set(profile)
            and all(_number(x) for x in s.values.values()))


def monitor(profile, state, previous, *, now, max_age, lookahead, forecast_safe):
    """Independent deterministic monitoring; no novelty or inference inputs."""
    if (not _integer(lookahead) or not state_ok(state, profile, now, max_age)):
        return "UNKNOWN"
    if any(any(n.breaches(state.values[k], state.values[k])) for k,n in profile.items()):
        return "CRITICAL"
    if forecast_safe is not True:
        return "REVALIDATE"
    for k, n in profile.items():
        m = n.margin(state.values[k])
        if m <= n.warning/n.scale:
            return "REVALIDATE"
        if (state_ok(previous, profile, now, max_age+lookahead) and
            (previous.actor, previous.world, previous.profile) ==
            (state.actor, state.world, state.profile) and
            previous.version <= state.version and previous.tick < state.tick):
            approach = (n.margin(previous.values[k])-m)/(state.tick-previous.tick)
            if approach > 0 and m/approach <= lookahead:
                return "REVALIDATE"
    return "STABLE"


@dataclass(frozen=True)
class Candidate:
    name: str
    actor: str
    world: str
    profile: str
    state_version: int
    evidence_tick: int
    # Each step contains conservative (lower, upper) intervals for every need.
    trajectory: tuple[Mapping[str, tuple[float, float]], ...]
    authority: bool
    consent: bool
    independent_constraints: bool
    verified: bool
    recovery: bool = False
    recovery_authorized: bool = False


def candidate_check(c, state, profile, *, now, max_age, horizon):
    """Return status and reason, never grant authority or mutate state."""
    if not state_ok(state, profile, now, max_age):
        return "UNKNOWN_STATE"
    if not isinstance(c, Candidate) or not isinstance(c.name, str) or not c.name:
        return "INVALID"
    if not all(v is True for v in (c.authority, c.consent,
                                    c.independent_constraints, c.verified)):
        return "INDEPENDENT_GATE"
    if (type(c.recovery) is not bool or type(c.recovery_authorized) is not bool or
        not _integer(c.state_version) or
        (c.actor,c.world,c.profile,c.state_version) !=
        (state.actor,state.world,state.profile,state.version) or
        not _integer(c.evidence_tick) or not 0 <= now-c.evidence_tick <= max_age
        or c.evidence_tick < state.tick or not _integer(horizon) or horizon == 0
        or not isinstance(c.trajectory, (list,tuple)) or len(c.trajectory) != horizon):
        return "UNKNOWN_FORECAST"
    initial = {k:n.breaches(state.values[k],state.values[k]) for k,n in profile.items()}
    compromised = any(any(v) for v in initial.values())
    if compromised and not c.recovery:
        return "RECOVERY_REQUIRED"
    if c.recovery and (not compromised or c.recovery_authorized is not True):
        return "RECOVERY_NOT_AUTHORIZED"
    last = initial.copy()
    for frame in c.trajectory:
        if not isinstance(frame, Mapping) or set(frame) != set(profile):
            return "UNKNOWN_FORECAST"
        for k, n in profile.items():
            interval = frame[k]
            if (not isinstance(interval,(tuple,list)) or len(interval)!=2 or
                not all(_number(x) for x in interval) or interval[0]>interval[1]):
                return "UNKNOWN_FORECAST"
            breach = n.breaches(*interval)
            if c.recovery:
                # No new or worsening violation, including the opposite bound.
                if any(x>y for x,y in zip(breach,last[k])):
                    return "RESOURCE_BREACH"
                last[k]=breach
            elif any(breach):
                return "RESOURCE_BREACH"
    if c.recovery and not any(
            x<y for k in profile for x,y in zip(last[k],initial[k])):
        return "NO_RECOVERY_PROGRESS"
    return "ELIGIBLE"


def choose(candidates, state, profile, weights, *, now, max_age, horizon):
    """Gate first; score only eligible ordinary actions; preserve ties."""
    checks = {}
    eligible = []
    if not isinstance(weights, Mapping) or set(weights)!=set(profile) or not all(
            _number(w) and w>=0 for w in weights.values()) or not isfinite(sum(weights.values())) or sum(weights.values())<=0:
        raise ValueError("invalid decision-local weights")
    if len({c.name for c in candidates}) != len(candidates):
        raise ValueError("duplicate candidate name")
    for c in candidates:
        status = candidate_check(c,state,profile,now=now,max_age=max_age,horizon=horizon)
        checks[c.name] = status
        if status == "ELIGIBLE":
            eligible.append(c)
    if not eligible:
        return {"decision":"FALLBACK_OR_ASK", "selected":None,"checks":checks,"scores":{}}
    if any(c.recovery for c in eligible):
        # Recovery policies are separately predeclared, never scalar-ranked.
        names = [c.name for c in eligible if c.recovery]
        return {"decision":"RECOVERY_REVIEW","selected":names[0] if len(names)==1 else None,
                "checks":checks,"scores":{}}
    scores = {}
    for c in eligible:
        scores[c.name] = sum(weights[k]/sum(weights.values())*
             (abs(state.values[k]-n.target)-max(abs(x-n.target) for x in c.trajectory[-1][k]))/n.scale
             for k,n in profile.items())
    best = max(scores.values())
    winners = [k for k,v in scores.items() if v==best]
    return {"decision":"PROPOSE" if len(winners)==1 else "ASK",
            "selected":winners[0] if len(winners)==1 else None,"checks":checks,"scores":scores}


@dataclass(frozen=True)
class Event:
    event_id: str
    actor: str
    world: str
    profile: str
    state_version: int
    tick: int
    expires: int
    receipt: str
    verified: bool
    in_scope: bool
    presentation_only: bool = False
    novel: bool = False
    relevant: bool = False
    urgent: bool = False
    # This is a supplied operational estimate, not an affect or permission score.
    impact: float = 0.0


@dataclass(frozen=True)
class PlanKey:
    actor: str
    world: str
    profile: str
    state_version: int
    authority_version: str
    objective: str
    doctrine_version: str


def wake(event, state, monitor_status, current_key, cached_key, *,
         now, budget, tier=1):
    """Return scheduling request and spent budget units; never execute it."""
    def result(decision, spent=0):
        return {"decision":decision,"spent":spent}
    if not _integer(budget) or type(tier) is not int or tier not in (1,2,3,4):
        raise ValueError("invalid inference budget/tier")
    # The monitor's independent lane cannot be vetoed by habituation,
    # presentation, inference cooldown, or missing/untrusted event telemetry.
    if monitor_status == "CRITICAL":
        return result("VALIDATED_FALLBACK_REQUIRED")
    if monitor_status != "STABLE":
        return result("REVALIDATE_OR_FALLBACK")
    if (not isinstance(event,Event) or not isinstance(state,State) or
        not _integer(now) or not _integer(event.tick) or not _integer(event.expires)
        or not _integer(event.state_version) or not event.tick<=now<=event.expires
        or event.verified is not True or event.in_scope is not True or
        not isinstance(event.receipt,str) or not event.receipt or
        not isinstance(event.event_id,str) or not event.event_id or
        (event.actor,event.world,event.profile,event.state_version)!=
        (state.actor,state.world,state.profile,state.version) or
        any(type(x) is not bool for x in
            (event.presentation_only,event.novel,event.relevant,event.urgent))):
        return result("IGNORE")
    if event.presentation_only:
        return result("PRESENTATION_ONLY")
    if (not isinstance(current_key,PlanKey) or
        (current_key.actor,current_key.world,current_key.profile,current_key.state_version)!=
        (state.actor,state.world,state.profile,state.version)):
        return result("REVALIDATE_OR_FALLBACK")
    if current_key==cached_key and not (event.novel or event.urgent):
        return result("CACHE")
    if not (event.novel or event.relevant or event.urgent or cached_key is not None):
        return result("ROUTINE")
    # Tier units are illustrative; the engine supplies the bounded allowance.
    if budget < tier:
        return result("FALLBACK_OR_ASK")
    return result("WAKE_REQUEST",tier)


def outcome_review(predicted, observed, verified):
    """Compare recorded outcomes; never restore a resource or mint a reward."""
    if verified is not True or not isinstance(predicted,Mapping) or not isinstance(observed,Mapping) or set(predicted)!=set(observed) or not all(_number(x) for x in (*predicted.values(),*observed.values())):
        return {"status":"UNRESOLVED","errors":{}}
    return {"status":"OBSERVED","errors":{k:observed[k]-predicted[k] for k in predicted}}


@dataclass(frozen=True)
class Checkpoint:
    actor: str
    world: str
    unresolved: tuple[str,...]
    permission_version: str
    rule_version: str


def rehydrate(checkpoint, *, permission_version, rule_version, current_consent):
    # Retain identity and unresolved evidence; permissions are never resurrected.
    return {"actor":checkpoint.actor,"world":checkpoint.world,
            "unresolved":checkpoint.unresolved,
            "decision":"REVALIDATE" if current_consent is not True or
            (permission_version,rule_version)!=(checkpoint.permission_version,checkpoint.rule_version)
            else "REVIEW_CURRENT_SCOPE"}


def traversal(*, source_permits, destination_permits, consent):
    return {"transfer":"REVIEW_ELIGIBLE" if all(v is True for v in
            (source_permits,destination_permits,consent)) else "DENY",
            "exit_available":True,"inherited_authority":False}


def participation(choice):
    """Reference contract: no inferred crisis, loyalty cost, or reward penalty."""
    if choice not in ("ask","decline","pause","exit","continue"):
        raise ValueError("unknown choice")
    return {"decision":choice,"penalty":0,"extra_authority":False,
            "help_available":choice in ("ask","decline","pause","continue"),
            "exit_available":True}


def learning_review(*, prediction_verified, transfer_verified, residuals_preserved, receipt):
    return ("REVIEW_ELIGIBLE" if all(v is True for v in
            (prediction_verified,transfer_verified,residuals_preserved))
            and isinstance(receipt,str) and bool(receipt) else "UNRESOLVED")


def replay_review(initial, receipts):
    """Synthetic ledger audit; no inference and no engine mutation or minting."""
    state = dict(initial)
    seen, rewards = set(), set()
    for i,r in enumerate(receipts,1):
        if (r.get("verified") is not True or type(r.get("seq")) is not int or
            r["seq"]!=i or not isinstance(r.get("id"),str) or not r["id"] or
            r["id"] in seen or r.get("before")!=state or
            not isinstance(r.get("after"),Mapping) or set(r["after"])!=set(state)
            or not all(_number(v) for v in r["after"].values())):
            raise ValueError("invalid replay receipt")
        reward = r.get("reward_id")
        if reward is not None:
            if not isinstance(reward,str) or not reward or reward in rewards:
                raise ValueError("duplicate or invalid reward receipt")
            rewards.add(reward)
        seen.add(r["id"])
        state = dict(r["after"])
    return {"state":state,"reward_receipts":tuple(sorted(rewards))}
