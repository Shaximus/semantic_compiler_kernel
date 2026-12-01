"""SC-ROGUE-001: consent-bound memory transfer, provenance and withdrawal.

Reference-only metadata checks. No user content is read, stored, transferred,
trained on, or erased by this module. Supplied observations and grants are not
authenticated here. Privacy, consent and authorization are separate from
semantic truth, model capability, and any claim of subjective experience.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from ._reference_validation import finite_float, principal_collision_key

ENTRY_ID = "SC-ROGUE-001"
ENTRY_VERSION = "0.1.0rc1"
OPERATIONS = ("PROCESS_CONTEXT", "RETAIN", "RETRIEVE", "DERIVE", "DISCLOSE", "TRAIN")
REPRESENTATIONS = ("CONTEXT", "PERSISTENT", "SUMMARY", "EMBEDDING",
                   "TRAINING_EXAMPLE", "MODEL_ARTIFACT")
ORIGIN_KINDS = ("USER_SUPPLIED", "IMPORTED", "INFERRED", "GENERATED", "TRANSFORMED")
EVIDENCE_STATES = ("ESTABLISHED", "UNVERIFIED", "UNKNOWN")


def _label(value, name):
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError(f"{name} must be a nonempty canonical string")


def _labels(values, name, *, nonempty=False, principals=False):
    if isinstance(values, (str, bytes)):
        raise ValueError(f"{name} requires a sequence, not a string")
    values = tuple(values)
    if nonempty and not values:
        raise ValueError(f"{name} cannot be empty")
    for v in values:
        _label(v, name)
    keys = [principal_collision_key(v) if principals else v for v in values]
    if len(set(keys)) != len(keys):
        raise ValueError(f"{name} cannot contain duplicate or colliding labels")
    return values


@dataclass(frozen=True)
class MemoryRecord:
    """Metadata only; source reference is opaque, not source content.

    subjects are the supplied affected data principals, not just the uploader.
    Descendants must preserve every parent's subject and tenant binding.
    A real inventory must establish completeness and lineage externally.
    """
    record_id: str
    tenant: str
    subjects: tuple[str, ...]
    source_ref: str
    representation: str
    origin_kind: str
    evidence_state: str
    parents: tuple[str, ...] = ()

    def __post_init__(self):
        for name in ("record_id", "tenant", "source_ref"):
            _label(getattr(self, name), name)
        object.__setattr__(self, "subjects", _labels(self.subjects, "subject", nonempty=True, principals=True))
        object.__setattr__(self, "parents", _labels(self.parents, "parent"))
        if self.representation not in REPRESENTATIONS:
            raise ValueError("explicit representation required")
        if self.origin_kind not in ORIGIN_KINDS or self.evidence_state not in EVIDENCE_STATES:
            raise ValueError("explicit origin and evidence state required")
        if self.record_id in self.parents:
            raise ValueError("self-parent is invalid")
        if self.representation in ("SUMMARY", "EMBEDDING", "TRAINING_EXAMPLE", "MODEL_ARTIFACT") and not self.parents:
            raise ValueError("derived representation requires explicit parents")
        if self.origin_kind == "TRANSFORMED" and not self.parents:
            raise ValueError("transformation requires explicit parents")


@dataclass(frozen=True)
class MemoryUseScope:
    record_id: str
    subject: str
    tenant: str
    grantee: str
    operation: str
    purpose: str
    destination: str

    def __post_init__(self):
        for name in ("record_id", "subject", "tenant", "grantee", "purpose", "destination"):
            _label(getattr(self, name), name)
        if self.operation not in OPERATIONS:
            raise ValueError("explicit supported memory operation required")


@dataclass(frozen=True)
class MemoryGrantSnapshot:
    scope: MemoryUseScope
    valid_from: float
    expires_at: float
    state: str  # LIVE, REVOKED, UNKNOWN
    evidence_state: str
    evidence_ref: str

    def __post_init__(self):
        if not isinstance(self.scope, MemoryUseScope):
            raise ValueError("explicit scope required")
        finite_float(self.valid_from, "valid from")
        finite_float(self.expires_at, "expiry")
        if self.valid_from >= self.expires_at:
            raise ValueError("expiry must follow start")
        if self.state not in ("LIVE", "REVOKED", "UNKNOWN") or self.evidence_state not in EVIDENCE_STATES:
            raise ValueError("explicit grant and evidence state required")
        _label(self.evidence_ref, "grant evidence reference")

    def covers(self, scope: MemoryUseScope, at: float) -> bool:
        return (self.scope == scope and self.state == "LIVE"
                and self.evidence_state == "ESTABLISHED"
                and self.valid_from <= at < self.expires_at)


@dataclass(frozen=True)
class MemoryUseRequest:
    record_id: str
    tenant: str
    grantee: str
    operation: str
    purpose: str
    destination: str
    at: float

    def __post_init__(self):
        # Reuse scope validation; this placeholder never matches a grant.
        MemoryUseScope(self.record_id, "request-placeholder", self.tenant,
                       self.grantee, self.operation, self.purpose, self.destination)
        finite_float(self.at, "use time")


def _index(records):
    records = tuple(records)
    if any(not isinstance(r, MemoryRecord) for r in records):
        raise ValueError("memory metadata records required")
    index = {r.record_id: r for r in records}
    if len(index) != len(records):
        raise ValueError("duplicate record identifier")
    return index


def _inventory_flag(inventory_complete):
    if type(inventory_complete) is not bool:
        raise ValueError("explicit inventory completeness assertion required")


def _lineage(index, root):
    """Iterative ancestor traversal with cycle and missing-parent detection."""
    complete, active, missing, cycles = set(), set(), set(), set()
    stack = [(root, False)]
    while stack:
        rid, leaving = stack.pop()
        if leaving:
            active.discard(rid)
            complete.add(rid)
            continue
        if rid in active:
            cycles.add(rid)
            continue
        if rid in complete:
            continue
        if rid not in index:
            missing.add(rid)
            continue
        active.add(rid)
        stack.append((rid, True))
        stack.extend((p, False) for p in reversed(index[rid].parents))
    return tuple(sorted(complete)), tuple(sorted(missing)), tuple(sorted(cycles))


def _scope_collision_key(scope):
    # Conservative only for unresolved records. Never broaden a positive grant.
    return (scope.record_id, principal_collision_key(scope.subject),
            principal_collision_key(scope.tenant), principal_collision_key(scope.grantee),
            scope.operation, scope.purpose, scope.destination)


def evaluate_memory_use(
    *, request: MemoryUseRequest, records: Sequence[MemoryRecord],
    grants: Sequence[MemoryGrantSnapshot], inventory_complete: bool,
) -> dict:
    """Check one operation against every subject of the known ancestor closure.

    Deliberately strict consent-based reference profile, not a complete legal
    basis engine. Consent to context processing is not consent to persistence,
    disclosure, derivation or training. Each exact scope needs its own current
    established grant; a conflicting revoked/unknown/unverified snapshot
    blocks positive comparison. This is not an actual authorization decision.
    """
    if not isinstance(request, MemoryUseRequest):
        raise ValueError("explicit memory use request required")
    _inventory_flag(inventory_complete)
    index = _index(records)
    grants = tuple(grants)
    if any(not isinstance(g, MemoryGrantSnapshot) for g in grants):
        raise ValueError("explicit grant snapshots required")
    lineage, missing, cycles = _lineage(index, request.record_id)
    reasons = []
    if not inventory_complete:
        reasons.append("INVENTORY_COMPLETENESS_NOT_ESTABLISHED")
    if missing:
        reasons.append("MISSING_LINEAGE_RECORD")
    if cycles:
        reasons.append("CYCLIC_LINEAGE")
    if any(index[r].tenant != request.tenant for r in lineage):
        reasons.append("TENANT_BINDING_MISMATCH")
    if any(index[r].evidence_state != "ESTABLISHED" for r in lineage):
        reasons.append("PROVENANCE_NOT_ESTABLISHED")
    dropped = tuple(sorted((r, p) for r in lineage for p in index[r].parents
                           if p in index and not set(index[p].subjects) <= set(index[r].subjects)))
    if dropped:
        reasons.append("SUBJECT_LINEAGE_NOT_PRESERVED")
    required = tuple(MemoryUseScope(r, subject, request.tenant, request.grantee,
                                    request.operation, request.purpose, request.destination)
                     for r in lineage for subject in index[r].subjects)
    conflicts = tuple(s for s in required if any(
        _scope_collision_key(g.scope) == _scope_collision_key(s)
        and (g.state != "LIVE" or g.evidence_state != "ESTABLISHED")
        for g in grants
    ))
    unavailable = tuple(s for s in required if not any(g.covers(s, request.at) for g in grants))
    if conflicts:
        reasons.append("CONFLICTING_OR_UNRESOLVED_GRANT")
    if unavailable:
        reasons.append("EXACT_LIVE_GRANT_NOT_ESTABLISHED")
    return {"status": "REVIEW_REQUIRED" if reasons else "REFERENCE_CHECK_PASS",
            "request": request, "reasons": tuple(reasons),
            "lineage": lineage, "missing_records": missing, "cycles": cycles,
            "dropped_subject_edges": dropped, "required_scopes": required,
            "missing_live_scopes": unavailable, "conflicting_scopes": conflicts,
            "grants_authority": False, "authenticates_grants": False,
            "content_truth_established": False, "subjective_experience_established": False}


def trace_memory_withdrawal(
    *, record_id: str, tenant: str, records: Sequence[MemoryRecord],
    inventory_complete: bool,
) -> dict:
    """Find known downstream records for review; do not execute deletion.

    Retained records, caches, replicas, derived artifacts and training effects
    need distinct disposition checks. The caller must establish the relevant
    withdrawal, retention obligations, and inventory coverage independently.
    No report claims removal, complete erasure, or successful unlearning.
    """
    _label(record_id, "record identifier")
    _label(tenant, "tenant")
    _inventory_flag(inventory_complete)
    index = _index(records)
    affected = {record_id}
    children = {}
    for r in index.values():
        for p in r.parents:
            children.setdefault(p, set()).add(r.record_id)
    queue = [record_id]
    while queue:
        rid = queue.pop()
        for child in children.get(rid, ()):
            if child not in affected:
                affected.add(child)
                queue.append(child)
    unknown = set()
    cycles = set()
    for rid in affected:
        _, missing, cyclic = _lineage(index, rid)
        unknown.update(missing)
        cycles.update(cyclic)
    cross_tenant = tuple(sorted(r for r in affected if r in index and index[r].tenant != tenant))
    known = tuple(sorted(r for r in affected if r in index and index[r].tenant == tenant))
    trained = tuple(r for r in known if index[r].representation == "MODEL_ARTIFACT")
    storage = tuple(r for r in known if r not in trained)
    unresolved_provenance = tuple(r for r in known if index[r].evidence_state != "ESTABLISHED")
    return {"status": "INVENTORY_REVIEW_REQUIRED" if (
                not inventory_complete or unknown or cycles or cross_tenant or unresolved_provenance
            ) else "KNOWN_LINEAGE_REVIEW_LIST",
            "storage_disposition_review": storage,
            "model_artifact_remediation_review": trained,
            "cross_tenant_review": cross_tenant,
            "missing_records": tuple(sorted(unknown)), "cycles": tuple(sorted(cycles)),
            "unresolved_provenance": unresolved_provenance,
            "inventory_completeness_supplied": inventory_complete,
            "deletion_performed": False, "unlearning_verified": False,
            "grants_authority": False}
