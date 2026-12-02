"""Non-authorizing reference checks for SC-PATCH-P35-001 and SC-PATCH-OMNI-001.

Inputs are evidence supplied by a caller, not facts inferred from a character name,
continued participation, or emotional language. ``None`` means unestablished.
These checks neither grant permission nor change a compiled entry's grade. EFUEL
remains a separate experimental, non-scoring annotation.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any


# Review applicability, not automatic execution or empirical cross-domain proof.
# Template invariants spell out the actor/scope for each derived connection.
CONSENT_RENEWAL_DOMAINS: tuple[str, ...] = (
    'agentic_tool_orchestration',
    'capability_isolation',
    'client_server_reality',
    'consciousness_cognition',
    'corporate',
    'distributed_consensus',
    'domain_expansion',
    'economic',
    'finance_economics',
    'government',
    'informational',
    'input_semantic_adapter',
    'law',
    'medical',
    'mobile_security',
    'networking',
    'organizational',
    'psychology',
    'quota_bypass_mechanics',
    'reflexion',
    'remote_attestation',
    'reward_hijacking',
    'social',
    'soul_bomb_sovereignty',
    'sovereign_local_mesh',
    'trust_chain',
)

ACQUISITION_DOMAINS: tuple[str, ...] = (
    'agentic_tool_orchestration',
    'capability_isolation',
    'client_server_reality',
    'computation',
    'consciousness_cognition',
    'corporate',
    'distributed_consensus',
    'domain_expansion',
    'economic',
    'finance_economics',
    'informational',
    'input_semantic_adapter',
    'kv_cache_inference',
    'medical',
    'organizational',
    'psychology',
    'reflexion',
    'remote_attestation',
    'reward_hijacking',
    'social',
    'soul_bomb_sovereignty',
    'trust_chain',
)


def _optional_bool(value: bool | None, name: str) -> None:
    if value is not None and type(value) is not bool:
        raise TypeError(f"{name} must be bool or None (unestablished evidence)")


def _status(checks: dict[str, bool | None]) -> str:
    for name, value in checks.items():
        _optional_bool(value, name)
    if any(value is False for value in checks.values()):
        return "FAIL"
    if any(value is None for value in checks.values()):
        return "NOT_DEMONSTRATED"
    return "PASS"


@dataclass(frozen=True)
class ConsentRenewalEvidence:
    """Evidence for one participant and one material-change event.

    ``renewed_agreement_obtained`` describes an actual response, not a request.
    ``original_terms_exit_available`` includes the original exit conditions: a
    newly increased exit price is not an original-terms exit. Voluntariness and
    independence from dependency require evidence separate from mere presence.
    ``changed_terms_applied`` records whether the new terms have been imposed on
    this participant, including before an opportunity to choose an offered exit.
    """

    material_change: bool | None
    change_disclosed: bool | None = None
    renewed_agreement_obtained: bool | None = None
    agreement_voluntary: bool | None = None
    original_terms_exit_available: bool | None = None
    changed_terms_applied: bool | None = None
    presence_cited_as_agreement: bool = False
    exit_free_and_safe: bool | None = None
    agreement_independent_of_dependency: bool | None = None

    def __post_init__(self) -> None:
        for name, value in asdict(self).items():
            _optional_bool(value, name)
        if type(self.presence_cited_as_agreement) is not bool:
            raise TypeError("presence_cited_as_agreement must be bool")


def evaluate_consent_renewal(evidence: ConsentRenewalEvidence) -> dict[str, Any]:
    """Check renewal, the exit alternative, and dependency without equating them.

    An offered exit can satisfy the renewal obligation without establishing
    agreement. Applying changed terms still requires disclosed, voluntary fresh
    agreement. A free and safe exit is necessary but insufficient to validate a
    claim based on continued presence. Known violations and missing evidence are
    reported separately, and no exit-type label is manufactured by this check.
    """
    if not isinstance(evidence, ConsentRenewalEvidence):
        raise TypeError("evidence must be ConsentRenewalEvidence")
    # Revalidate even if a caller bypassed the frozen dataclass's constructor.
    ConsentRenewalEvidence.__post_init__(evidence)
    checks: dict[str, bool | None] = {}
    if evidence.presence_cited_as_agreement:
        dependency_checks = {
            "free_and_safe_exit": evidence.exit_free_and_safe,
            "agreement_independent_of_dependency": evidence.agreement_independent_of_dependency,
        }
        dependency_status = _status(dependency_checks)
        checks.update({f"dependency_{k}": v for k, v in dependency_checks.items()})
    else:
        dependency_status = "NOT_APPLICABLE"

    fresh_checks = {
        "change_disclosed": evidence.change_disclosed,
        "renewed_agreement_obtained": evidence.renewed_agreement_obtained,
        "agreement_voluntary": evidence.agreement_voluntary,
    }
    fresh_status = _status(fresh_checks)
    # Raw response/disclosure evidence is only a component. A failed or unknown
    # dependency check must not leave an affirmative final consent/support field
    # that a caller could mistake for the overall result.
    supported_fresh_status = _status({**fresh_checks, **checks})
    fresh_agreement = supported_fresh_status == "PASS"
    renewal_obligation = "NOT_APPLICABLE"
    new_terms_status = "NOT_APPLICABLE"
    if evidence.material_change is None:
        checks["material_change_established"] = None
        renewal_obligation = "NOT_DEMONSTRATED"
        new_terms_status = "NOT_DEMONSTRATED"
    elif evidence.material_change:
        # Kleene-style OR: an unknown option cannot cancel a proven exit option,
        # and an offered exit cannot turn a failed fresh-agreement check positive.
        if fresh_agreement or evidence.original_terms_exit_available is True:
            renewed_or_original_exit: bool | None = True
        elif supported_fresh_status == "FAIL" and evidence.original_terms_exit_available is False:
            renewed_or_original_exit = False
        else:
            renewed_or_original_exit = None
        obligation_checks = {
            "material_change_disclosed": evidence.change_disclosed,
            "renewed_agreement_or_original_terms_exit": renewed_or_original_exit,
        }
        renewal_obligation = _status(obligation_checks)
        checks.update(obligation_checks)
        if evidence.renewed_agreement_obtained is True:
            checks["renewal_is_voluntary"] = evidence.agreement_voluntary
        new_terms_status = supported_fresh_status
        if evidence.changed_terms_applied is True:
            checks["fresh_agreement_before_changed_terms"] = (
                True if fresh_agreement else False if supported_fresh_status == "FAIL" else None
            )
        elif evidence.changed_terms_applied is None and not fresh_agreement:
            checks["changed_terms_not_imposed_without_agreement"] = None

    assessment = _status(checks) if checks else "NOT_APPLICABLE"
    return {
        "patch_id": "SC-PATCH-P35-001",
        "assessment": assessment,
        "renewal_obligation_status": renewal_obligation,
        "fresh_agreement_status": fresh_status if evidence.material_change is True else "NOT_APPLICABLE",
        "renewed_consent_demonstrated": evidence.material_change is True and fresh_agreement,
        "new_terms_support": new_terms_status,
        "original_terms_exit_available": evidence.original_terms_exit_available,
        "dependency_status": dependency_status,
        "dependency_flag": dependency_status == "FAIL",
        "checks": checks,
        "failures": [name for name, value in checks.items() if value is False],
        "missing_evidence": [name for name, value in checks.items() if value is None],
        "exit_offer_is_consent": False,
        "participation_is_consent": False,
        "non_authorizing": True,
    }


class AcquisitionClass(str, Enum):
    """Mechanism classes, independent of an overall ethical assessment."""

    FORCED_ABSORPTION = "A_FORCED_ABSORPTION"
    DONATED_AGGREGATION = "B_DONATED_AGGREGATION"
    NON_RIVALROUS_COPY = "C_NON_RIVALROUS_COPY"
    LICENSED_COPY = "LICENSED_COPY"
    UNRESOLVED = "UNRESOLVED"


def _rivalrous_class(consented: bool | None) -> AcquisitionClass:
    if consented is True:
        return AcquisitionClass.DONATED_AGGREGATION
    if consented is False:
        return AcquisitionClass.FORCED_ABSORPTION
    return AcquisitionClass.UNRESOLVED


def evaluate_acquisition(
    *,
    information_copied: bool,
    source_loses_resource: bool | None,
    source_consented: bool | None = None,
    rivalrous_key_required: bool = False,
    key_source_consented: bool | None = None,
    authorized: bool | None = None,
    boundaries_respected: bool | None = None,
    acquisition_method_admissible: bool | None = None,
) -> dict[str, Any]:
    """Separate resource rivalry, key consent, and independent acquisition checks.

    ``source_loses_resource`` concerns the payload, separately from any rivalrous
    key. A licensed copy retains the information while paying a rivalrous key;
    its key can be forced, donated, or unresolved. ``source_consented`` applies
    to a rivalrous payload and ``key_source_consented`` to that separate key.

    Non-rivalry does not establish authorization, privacy/boundary compliance or
    admissibility of the acquisition method. All three need independent evidence to
    pass this reference check; the mechanism class alone never grants a pass.
    Method admissibility evaluates acquisition harms without treating every
    consented resource cost as an ethical violation or a source of extra credit.
    Learner cost and persistence are annotations, not ethical score multipliers.
    """
    evidence = {
        "information_copied": information_copied,
        "source_loses_resource": source_loses_resource,
        "source_consented": source_consented,
        "rivalrous_key_required": rivalrous_key_required,
        "key_source_consented": key_source_consented,
        "authorized": authorized,
        "boundaries_respected": boundaries_respected,
        "acquisition_method_admissible": acquisition_method_admissible,
    }
    for name, value in evidence.items():
        _optional_bool(value, name)
    for name in ("information_copied", "rivalrous_key_required"):
        if type(evidence[name]) is not bool:
            raise TypeError(f"{name} must be bool")
    if rivalrous_key_required and (not information_copied or source_loses_resource is True):
        raise ValueError("licensed copy requires a copied payload distinct from its rivalrous key")
    if key_source_consented is not None and not rivalrous_key_required:
        raise ValueError("key_source_consented requires rivalrous_key_required=True")

    key_class = None
    if rivalrous_key_required and source_loses_resource is False:
        acquisition_class = AcquisitionClass.LICENSED_COPY
        key_class = _rivalrous_class(key_source_consented)
    elif source_loses_resource is True:
        acquisition_class = _rivalrous_class(source_consented)
    elif information_copied and source_loses_resource is False:
        acquisition_class = AcquisitionClass.NON_RIVALROUS_COPY
    else:
        acquisition_class = AcquisitionClass.UNRESOLVED

    checks = {
        "authorization": authorized,
        "boundaries": boundaries_respected,
        "acquisition_method": acquisition_method_admissible,
    }
    if source_loses_resource is True:
        checks["rivalrous_payload_consent"] = source_consented
    if rivalrous_key_required:
        checks["rivalrous_key_consent"] = key_source_consented
    if acquisition_class == AcquisitionClass.UNRESOLVED:
        checks["mechanism_established"] = None

    return {
        "patch_id": "SC-PATCH-OMNI-001",
        "acquisition_class": acquisition_class.value,
        "content_class": (
            AcquisitionClass.NON_RIVALROUS_COPY.value
            if information_copied and source_loses_resource is False
            else acquisition_class.value
        ),
        "key_acquisition_class": key_class.value if key_class is not None else None,
        "assessment": _status(checks),
        "checks": checks,
        "failures": [name for name, value in checks.items() if value is False],
        "missing_evidence": [name for name, value in checks.items() if value is None],
        "non_rivalry_is_authorization": False,
        "learner_substrate_cost_required": information_copied,
        "persistence_scope": (
            "LEARNED_INFORMATION_IS_NOT_A_SOUL_EATER_BUFF"
            if acquisition_class == AcquisitionClass.NON_RIVALROUS_COPY
            else "KEY_AND_TECHNIQUE_ACCESS_CONDITIONS_REMAIN_SEPARATE"
            if acquisition_class == AcquisitionClass.LICENSED_COPY
            else "NOT_ESTABLISHED"
        ),
        "non_authorizing": True,
    }


__all__ = [
    "ACQUISITION_DOMAINS",
    "AcquisitionClass",
    "CONSENT_RENEWAL_DOMAINS",
    "ConsentRenewalEvidence",
    "evaluate_acquisition",
    "evaluate_consent_renewal",
]
