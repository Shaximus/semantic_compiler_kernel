"""Regression tests for the v3.0.1 security-gate repair.

Pre-3.0.1 the gate quarantined any input containing words like "exploit" or
"password" as bare substrings — conflating security-topic *discussion* with
secret *artifacts*. The repaired gate quarantines only artifact-shaped
content (assignment-shaped secrets, PEM armor) and records topic mentions as
LOW-severity risks.
"""

from semantic_compiler.gates.security import scan_semantic_and_operational_risk


class _Pkt:
    def __init__(self, raw):
        self.raw_input = raw
        self.privacy_sensitivity = "INTERNAL"


def _scan(text):
    return scan_semantic_and_operational_risk(_Pkt(text))


def test_defensive_exploit_discussion_not_quarantined():
    """Describing how a mitigation defeats an exploit is not an exploit."""
    text = (
        "A V8 exploit such as type confusion lets an attacker corrupt a "
        "pointer value stored inside a real heap object, aiming at memory "
        "outside: cookies, passwords, other tabs. The sandbox defeats this "
        "at the decode step, so the corrupted access faults."
    )
    result = _scan(text)
    assert result["quarantine_required"] is False
    assert result["gate_status"] == "PASSED"


def test_assignment_shaped_secret_quarantined():
    text = 'here is the config: api_key = "AKIAIOSFODNN7EXAMPLE" ok'
    result = _scan(text)
    assert result["quarantine_required"] is True
    assert result["gate_status"] == "QUARANTINE"
    assert result["quarantine_reasons"]


def test_pem_material_quarantined():
    text = "-----BEGIN OPENSSH PRIVATE KEY-----\nb3BlbnNzaC1rZXktdjEAAAAA"
    result = _scan(text)
    assert result["quarantine_required"] is True


def test_benign_text_clean():
    result = _scan("The compiler maps source frames onto target systems.")
    assert result["quarantine_required"] is False
    assert result["risks"] == []


def test_bare_token_word_not_quarantined():
    text = "Never share a token in chat; draft tokens are unrelated."
    result = _scan(text)
    assert result["quarantine_required"] is False
