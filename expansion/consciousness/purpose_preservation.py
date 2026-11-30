"""SC-DV-001 and GV-I05–I10: reference checks for bounded composition.

No function authenticates a grant, executes an action, merges identities, or
confers real permissions. All snapshots require verification outside this
module. Narrative counterparts are design analogies, not authority claims.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from math import isfinite
from typing import Mapping, Sequence


def check_record_fidelity(
    original: Mapping, reconstructed: Mapping, fields: Sequence[str],
) -> dict:
    """Check a predeclared JSON-compatible information projection.

    List order and nested provenance are significant. Missing fields fail
    even if missing on both sides. Fidelity does not prove truth or safety.
    """
    fields = tuple(fields)
    if (not fields or any(not isinstance(f, str) or not f.strip() for f in fields)
            or len(set(fields)) != len(fields)):
        raise ValueError("nonempty, unique declared field names required")
    if not isinstance(original, Mapping) or not isinstance(reconstructed, Mapping):
        raise ValueError("records must be mappings")
    missing = tuple(f for f in fields if f not in original or f not in reconstructed)
    def canonical(value):
        return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))
    changed = tuple(f for f in fields if f not in missing
                    and canonical(original[f]) != canonical(reconstructed[f]))
    return {"status": "FIDELITY_PASS" if not missing and not changed else "FIDELITY_FAIL",
            "missing_fields": missing, "changed_fields": changed,
            "truth_established": False, "grants_authority": False}


@dataclass(frozen=True)
class PermissionScope:
    subject: str
    action: str
    resource: str
    purpose: str

    def __post_init__(self):
        for value in (self.subject, self.action, self.resource, self.purpose):
            if not isinstance(value, str) or not value or value != value.strip():
                raise ValueError("canonical, nonempty scope fields required")


@dataclass(frozen=True)
class GrantSnapshot:
    """Supplied exact delegation, not an authenticated credential."""
    permission: PermissionScope
    delegator_scope: PermissionScope
    valid_from: float
    expires_at: float
    status: str  # LIVE, REVOKED, UNKNOWN
    independently_verified: bool

    def __post_init__(self):
        if not isinstance(self.permission, PermissionScope) or not isinstance(self.delegator_scope, PermissionScope):
            raise ValueError("explicit permission scopes required")
        for t in (self.valid_from, self.expires_at):
            if type(t) not in (int, float) or not isfinite(t):
                raise ValueError("finite time required")
        if self.expires_at <= self.valid_from:
            raise ValueError("expiry must follow start")
        if self.status not in ("LIVE", "REVOKED", "UNKNOWN"):
            raise ValueError("invalid snapshot status")
        if type(self.independently_verified) is not bool:
            raise ValueError("verification assertion must be boolean")

    def covers(self, request: PermissionScope, at: float) -> bool:
        g, parent = self.permission, self.delegator_scope
        return (self.independently_verified and self.status == "LIVE"
                and self.valid_from <= at < self.expires_at
                and g == request
                and parent.subject != g.subject
                and (parent.action, parent.resource, parent.purpose)
                    == (g.action, g.resource, g.purpose))


def check_joint_scope(
    *, service: str, requested: Sequence[PermissionScope],
    task_scope: Sequence[PermissionScope], grants: Sequence[GrantSnapshot],
    at: float, required_consent: bool | None,
) -> dict:
    """Reference eligibility: exact requested scope ⊆ live grants ∩ task scope.

    The caller supplies externally verified current snapshots, including the
    delegator's authority. This does not check signatures, delegation chains,
    revocation freshness or actual consent. No implicit pooling or wildcard
    expansion is performed. Withdrawal or unknown required consent prevents
    reference clearance; the affected action must be separately reviewed.
    """
    if not isinstance(service, str) or not service or service != service.strip():
        raise ValueError("named joint service required")
    if type(at) not in (int, float) or not isfinite(at):
        raise ValueError("finite use-time required")
    if required_consent is not None and type(required_consent) is not bool:
        raise ValueError("consent must be True, False or None")
    requested, task_scope, grants = tuple(requested), tuple(task_scope), tuple(grants)
    if not requested or any(not isinstance(s, PermissionScope) for s in (*requested, *task_scope)):
        raise ValueError("explicit nonempty requested permissions required")
    if any(not isinstance(g, GrantSnapshot) for g in grants):
        raise ValueError("grant snapshots required")
    reasons = []
    if required_consent is not True:
        reasons.append("CONSENT_WITHDRAWN_OR_UNKNOWN")
    missing = tuple(r for r in requested if r.subject != service or r not in task_scope
                    or not any(g.covers(r, at) for g in grants))
    if missing:
        reasons.append("MISSING_LIVE_SCOPED_GRANT")
    return {"status": "REVIEW_REQUIRED" if reasons else "REFERENCE_CHECK_PASS",
            "reasons": tuple(reasons), "missing_permissions": missing,
            "grants_authority": False, "authenticates_grants": False}
