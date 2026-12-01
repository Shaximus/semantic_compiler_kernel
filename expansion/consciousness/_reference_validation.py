"""Shared validation for non-authorizing V5 reference evaluators."""
from math import isfinite
from unicodedata import normalize


def finite_float(value, name="value"):
    """Convert a supported finite number, with one documented error type."""
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite real number")
    try:
        number = float(value)
    except (OverflowError, ValueError) as exc:
        raise ValueError(f"{name} outside supported finite range") from exc
    if not isfinite(number):
        raise ValueError(f"{name} must be finite")
    return number


def principal_collision_key(identifier):
    """Conservative alias-collision key, not authenticated identity resolution.

    Used to detect possible self-delegation/conflicting records, never to
    broaden positive permission matching. A real registry must resolve
    distinct principals, aliases and jurisdiction-specific identifier rules.
    """
    if not isinstance(identifier, str) or not identifier or identifier != identifier.strip():
        raise ValueError("nonempty canonical principal identifier required")
    key = normalize("NFKC", normalize("NFKC", identifier).casefold())
    if not key or key != key.strip():
        raise ValueError("invalid normalized principal identifier")
    return key
