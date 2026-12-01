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

from ._reference_validation import finite_float, principal_collision_key


def check_record_fidelity(
    original: Mapping, reconstructed: Mapping, fields: Sequence[str],
) -> dict:
    """Check a predeclared JSON-compatible information projection.

    List order and nested provenance are significant. Missing fields fail
    even if missing on both sides. Fidelity does not prove truth or safety.
    """
    if isinstance(fields, (str, bytes)):
        raise ValueError("fields must be a sequence of field names")
    fields = tuple(fields)
    if (not fields or any(not isinstance(f, str) or not f.strip() for f in fields)
            or len(set(fields)) != len(fields)):
        raise ValueError("nonempty, unique declared field names required")
    if not isinstance(original, Mapping) or not isinstance(reconstructed, Mapping):
        raise ValueError("records must be mappings")
    if any(type(k) is not str for record in (original, reconstructed) for k in record):
        raise ValueError("record keys must be strings")
    missing = tuple(f for f in fields if f not in original or f not in reconstructed)

    def validate_json(value):
        if value is None or type(value) in (str, bool, int):
            return
        if type(value) is float:
            finite_float(value, "JSON number")
            return
        if type(value) is list:
            for item in value:
                validate_json(item)
            return
        if type(value) is dict:
            if any(type(k) is not str for k in value):
                raise ValueError("JSON object keys must be strings")
            for item in value.values():
                validate_json(item)
            return
        raise ValueError("projected value must be JSON data")

    def canonical(value):
        try:
            validate_json(value)
            return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))
        except (TypeError, OverflowError, RecursionError, ValueError) as exc:
            raise ValueError("invalid projected JSON value") from exc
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
        principal_collision_key(self.subject)
        for value in (self.action, self.resource, self.purpose):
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
            finite_float(t, "grant time")
        if self.expires_at <= self.valid_from:
            raise ValueError("expiry must follow start")
        if self.status not in ("LIVE", "REVOKED", "UNKNOWN"):
            raise ValueError("invalid snapshot status")
        if type(self.independently_verified) is not bool:
            raise ValueError("verification assertion must be boolean")

    def covers(self, request: PermissionScope, at: float) -> bool:
        if not isinstance(request, PermissionScope):
            raise ValueError("explicit requested permission required")
        finite_float(at, "use time")
        g, parent = self.permission, self.delegator_scope
        return (self.independently_verified is True and self.status == "LIVE"
                and self.valid_from <= at < self.expires_at
                and g == request
                and principal_collision_key(parent.subject) != principal_collision_key(g.subject)
                and (parent.action, parent.resource, parent.purpose)
                    == (g.action, g.resource, g.purpose))


def check_joint_scope(
    *, service: str, requested: Sequence[PermissionScope],
    task_scope: Sequence[PermissionScope], grants: Sequence[GrantSnapshot],
    at: float, consent_confirmed: bool | None,
) -> dict:
    """Reference eligibility: exact requested scope ⊆ live grants ∩ task scope.

    The caller supplies externally verified current snapshots, including the
    delegator's authority. This does not check signatures, delegation chains,
    revocation freshness or actual consent. No implicit pooling or wildcard
    expansion is performed. The explicit aggregate consent_confirmed assertion
    means all required consent is present, not merely that consent is required.
    A relevant revoked, unknown or unverified snapshot prevents clearance even
    when a live copy is also supplied. Resolve the conflict outside this check.
    Principal normalization detects possible aliases; positive grants remain exact.
    """
    principal_collision_key(service)
    finite_float(at, "use time")
    if consent_confirmed is not None and type(consent_confirmed) is not bool:
        raise ValueError("consent confirmation must be True, False or None")
    requested, task_scope, grants = tuple(requested), tuple(task_scope), tuple(grants)
    if not requested or any(not isinstance(s, PermissionScope) for s in (*requested, *task_scope)):
        raise ValueError("explicit nonempty requested permissions required")
    if any(not isinstance(g, GrantSnapshot) for g in grants):
        raise ValueError("grant snapshots required")
    reasons = []
    if consent_confirmed is not True:
        reasons.append("CONSENT_NOT_CONFIRMED")

    def collision_scope(p):
        return (principal_collision_key(p.subject), p.action, p.resource, p.purpose)

    conflicts = tuple(r for r in requested if any(
        collision_scope(g.permission) == collision_scope(r)
        and (g.status != "LIVE" or g.independently_verified is not True)
        for g in grants
    ))
    if conflicts:
        reasons.append("CONFLICTING_OR_UNRESOLVED_GRANT")
    missing = tuple(r for r in requested if r.subject != service or r not in task_scope
                    or not any(g.covers(r, at) for g in grants))
    if missing:
        reasons.append("MISSING_LIVE_SCOPED_GRANT")
    return {"status": "REVIEW_REQUIRED" if reasons else "REFERENCE_CHECK_PASS",
            "reasons": tuple(reasons), "missing_permissions": missing,
            "conflicting_permissions": conflicts,
            "grants_authority": False, "authenticates_grants": False}
