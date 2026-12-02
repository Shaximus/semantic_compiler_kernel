"""Optional licence-key check for the MCP server. Off unless explicitly enabled.

When ``SC_MCP_REQUIRE_LICENSE`` is unset or false nothing here runs: no key is read and
no network call is made. When it is true, ``compile_summary`` requires a licence key
(``SC_MCP_LICENSE_KEY``) that the existing Reflexion licence endpoint accepts.

Behaviour, in order:
  * No key set                              -> denied ("missing").
  * Endpoint says the key is bad/expired    -> denied ("invalid"), cache cleared.
  * Endpoint says the key is valid          -> allowed ("valid"), result cached.
  * Cached result younger than the recheck interval (24 h) -> allowed without a request.
  * Endpoint unreachable, 429 or 5xx        -> allowed ("grace") while the last good
    check is younger than ``SC_MCP_LICENSE_GRACE_DAYS`` (default 7) and the licence's
    own expiry, if it had one, has not passed; otherwise denied ("unavailable").

Only the key's SHA-256 is stored locally (to bind the cache to a key), never the key.
The request sends the key and a random per-install id to the licence endpoint; the
endpoint counts that id against the licence's device limit (3). This is an honour-system
entitlement check on AGPL-licensed code; it is not copy protection.
"""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

REQUIRE_ENV = "SC_MCP_REQUIRE_LICENSE"
KEY_ENV = "SC_MCP_LICENSE_KEY"
URL_ENV = "SC_MCP_LICENSE_URL"
GRACE_ENV = "SC_MCP_LICENSE_GRACE_DAYS"
STATE_DIR_ENV = "SC_MCP_LICENSE_STATE_DIR"
DEFAULT_URL = "https://license.reflexionsoftware.com/verify-license"
DEFAULT_GRACE_DAYS = 7.0
RECHECK_SECONDS = 24 * 3600
RETRY_AFTER_FAILURE_SECONDS = 300
REQUEST_TIMEOUT_SECONDS = 5
_TRUE = {"1", "true", "yes", "on"}
_DEFINITIVE_REJECTIONS = {400, 401, 402, 403, 404}


@dataclass(frozen=True)
class LicenseStatus:
    state: str  # valid | grace | invalid | unavailable | missing | disabled
    detail: str = ""

    @property
    def allowed(self) -> bool:
        return self.state in {"valid", "grace", "disabled"}

    def as_dict(self) -> dict[str, Any]:
        return {"state": self.state, "allowed": self.allowed, "detail": self.detail}


def enforcement_enabled() -> bool:
    return os.environ.get(REQUIRE_ENV, "").strip().lower() in _TRUE


def _state_path() -> Path:
    base = os.environ.get(STATE_DIR_ENV)
    if base:
        root = Path(base)
    else:
        root = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "semantic-compiler-mcp"
    return root / "license_state.json"


def _read_state(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _write_state(path: Path, state: dict[str, Any]) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(state, handle)
        os.replace(tmp, path)
    except OSError:
        pass  # an unwritable cache only costs a network check next time


def _grace_seconds() -> float:
    try:
        days = float(os.environ.get(GRACE_ENV, DEFAULT_GRACE_DAYS))
    except ValueError:
        days = DEFAULT_GRACE_DAYS
    return max(days, 0.0) * 86400


def _endpoint_url() -> str:
    url = os.environ.get(URL_ENV) or DEFAULT_URL
    parsed = urllib.parse.urlparse(url)
    loopback = parsed.hostname in {"127.0.0.1", "localhost", "::1"}
    if parsed.scheme != "https" and not (parsed.scheme == "http" and loopback):
        raise ValueError(f"{URL_ENV} must be https (or http on loopback)")
    return url


def _ask_endpoint(url: str, key: str, device_id: str) -> tuple[str, dict[str, Any]]:
    """Return ("valid"|"invalid"|"transient", body). Never raises on network trouble."""
    request = urllib.request.Request(
        url,
        data=b"{}",
        method="POST",
        headers={
            "Content-Type": "application/json",
            "X-License-Key": key,
            "X-Extension-Id": device_id,
            "User-Agent": "semantic-compiler-mcp",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            status, raw = response.status, response.read(65536)
    except urllib.error.HTTPError as err:
        status, raw = err.code, err.read(65536)
    except (urllib.error.URLError, OSError, ValueError):
        return "transient", {}
    try:
        body = json.loads(raw.decode("utf-8"))
    except ValueError:
        body = {}
    if not isinstance(body, dict):
        body = {}
    if status == 200 and body.get("valid") is True:
        return "valid", body
    if status in _DEFINITIVE_REJECTIONS:
        return "invalid", body
    return "transient", body


def check_license(now: Optional[float] = None) -> LicenseStatus:
    """Evaluate the licence under the rules in the module docstring."""
    if not enforcement_enabled():
        return LicenseStatus("disabled")
    key = os.environ.get(KEY_ENV, "").strip()
    if not key:
        return LicenseStatus("missing", f"set {KEY_ENV}")
    try:
        url = _endpoint_url()
    except ValueError as exc:
        return LicenseStatus("unavailable", str(exc))

    now = time.time() if now is None else now
    path = _state_path()
    state = _read_state(path)
    key_hash = hashlib.sha256(key.encode("utf-8")).hexdigest()
    device_id = state.get("device_id") if isinstance(state.get("device_id"), str) else ""
    if not device_id:
        device_id = "sc-mcp-" + secrets.token_hex(8)
    cache_matches_key = state.get("key_sha256") == key_hash
    if not cache_matches_key:
        state = {"device_id": device_id}

    validated_at = state.get("validated_at")
    if isinstance(validated_at, (int, float)) and 0 <= now - validated_at < RECHECK_SECONDS:
        return LicenseStatus("valid", "cached")
    last_failure = state.get("last_failure_at")
    recently_failed = isinstance(last_failure, (int, float)) and 0 <= now - last_failure < RETRY_AFTER_FAILURE_SECONDS

    if not recently_failed:
        outcome, body = _ask_endpoint(url, key, device_id)
        if outcome == "valid":
            expires_at = body.get("expiresAt")
            _write_state(path, {
                "device_id": device_id,
                "key_sha256": key_hash,
                "validated_at": now,
                "expires_at_ms": expires_at if isinstance(expires_at, (int, float)) else None,
                "type": body.get("type") if isinstance(body.get("type"), str) else None,
            })
            return LicenseStatus("valid", str(body.get("type") or ""))
        if outcome == "invalid":
            if cache_matches_key:  # a wrong key must not erase another key's good cache
                _write_state(path, {"device_id": device_id})
            reason = body.get("error")
            return LicenseStatus("invalid", reason[:120] if isinstance(reason, str) else "rejected by licence endpoint")
        state["last_failure_at"] = now
        _write_state(path, {**state, "device_id": device_id})

    expires_ms = state.get("expires_at_ms")
    expired = isinstance(expires_ms, (int, float)) and now * 1000 > expires_ms
    if (
        isinstance(validated_at, (int, float))
        and 0 <= now - validated_at < _grace_seconds()
        and not expired
    ):
        return LicenseStatus("grace", "licence endpoint unreachable; using last successful check")
    return LicenseStatus("unavailable", "licence endpoint unreachable and no recent successful check")


class LicenseDenied(PermissionError):
    """Raised by tools when enforcement is on and the licence is not acceptable."""


def require_license() -> LicenseStatus:
    status = check_license()
    if not status.allowed:
        raise LicenseDenied(f"licence check failed: {status.state}" + (f" ({status.detail})" if status.detail else ""))
    return status
