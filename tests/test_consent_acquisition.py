"""Adversarial boundaries for the non-authorizing P35/OMNI reference checks."""

from dataclasses import replace
import unittest

from semantic_compiler.expansion.consciousness import (
    AcquisitionClass,
    ConsentRenewalEvidence,
    evaluate_acquisition,
    evaluate_consent_renewal,
    evaluate_legitimacy_theorem,
    evaluate_soul_bomb_signal,
)
from semantic_compiler.expansion.consciousness.consent_acquisition import (
    ACQUISITION_DOMAINS,
    CONSENT_RENEWAL_DOMAINS,
)
from semantic_compiler.expansion.registry import get_template, list_domains


RENEWED = ConsentRenewalEvidence(
    material_change=True,
    change_disclosed=True,
    renewed_agreement_obtained=True,
    agreement_voluntary=True,
    original_terms_exit_available=True,
    changed_terms_applied=True,
)
LEGITIMACY = {
    "identity_preserved": True,
    "exit_type": "OPEN",
    "accountable_to_challenge": True,
    "graded_dimensions": dict.fromkeys(
        ("agency", "consent", "transparency", "consequences", "restoration", "sustainability"), 2
    ),
}
SIGNAL = {
    "requires_escalating_dose": False,
    "depletes_substrate": False,
    "uncoupled_competence_delta": 0.1,
    "exit_open": True,
}
COPY = {
    "information_copied": True,
    "source_loses_resource": False,
    "authorized": True,
    "boundaries_respected": True,
    "acquisition_method_admissible": True,
}


class ConsentRenewalTests(unittest.TestCase):
    def test_actual_voluntary_renewal_passes(self):
        result = evaluate_consent_renewal(RENEWED)
        self.assertEqual(result["assessment"], "PASS")
        self.assertTrue(result["renewed_consent_demonstrated"])
        self.assertEqual(result["failures"], [])
        self.assertTrue(result["non_authorizing"])

    def test_no_material_change_does_not_manufacture_renewal(self):
        result = evaluate_consent_renewal(ConsentRenewalEvidence(material_change=False))
        self.assertEqual(result["assessment"], "NOT_APPLICABLE")
        self.assertFalse(result["renewed_consent_demonstrated"])

    def test_materiality_unknown_does_not_pass(self):
        result = evaluate_consent_renewal(replace(RENEWED, material_change=None))
        self.assertEqual(result["assessment"], "NOT_DEMONSTRATED")
        self.assertFalse(result["renewed_consent_demonstrated"])

    def test_requesting_without_obtaining_cannot_authorize_imposed_change(self):
        result = evaluate_consent_renewal(replace(RENEWED, renewed_agreement_obtained=False))
        self.assertEqual(result["renewal_obligation_status"], "PASS")  # the exit offer
        self.assertEqual(result["assessment"], "FAIL")  # nevertheless imposed
        self.assertFalse(result["renewed_consent_demonstrated"])
        self.assertIn("fresh_agreement_before_changed_terms", result["failures"])

    def test_original_terms_exit_satisfies_alternative_without_becoming_consent(self):
        result = evaluate_consent_renewal(replace(
            RENEWED, renewed_agreement_obtained=False, changed_terms_applied=False
        ))
        self.assertEqual(result["assessment"], "PASS")
        self.assertEqual(result["new_terms_support"], "FAIL")
        self.assertFalse(result["exit_offer_is_consent"])
        self.assertFalse(result["renewed_consent_demonstrated"])

    def test_unknown_imposition_is_unresolved_even_with_exit_offer(self):
        result = evaluate_consent_renewal(replace(
            RENEWED, renewed_agreement_obtained=False, changed_terms_applied=None
        ))
        self.assertEqual(result["assessment"], "NOT_DEMONSTRATED")

    def test_more_expensive_or_blocked_exit_does_not_meet_original_terms(self):
        for changed in (False, True):
            with self.subTest(changed_terms_applied=changed):
                result = evaluate_consent_renewal(replace(
                    RENEWED, renewed_agreement_obtained=False,
                    original_terms_exit_available=False, changed_terms_applied=changed
                ))
                self.assertEqual(result["renewal_obligation_status"], "FAIL")
                self.assertEqual(result["assessment"], "FAIL")

    def test_undisclosed_change_fails_even_with_formal_yes_or_exit(self):
        result = evaluate_consent_renewal(replace(RENEWED, change_disclosed=False))
        self.assertEqual(result["assessment"], "FAIL")
        self.assertFalse(result["renewed_consent_demonstrated"])

    def test_coerced_renewal_fails(self):
        for changed in (False, True):
            result = evaluate_consent_renewal(replace(
                RENEWED, agreement_voluntary=False, changed_terms_applied=changed
            ))
            self.assertEqual(result["assessment"], "FAIL")
            self.assertFalse(result["renewed_consent_demonstrated"])

    def test_missing_evidence_is_not_a_fabricated_violation(self):
        result = evaluate_consent_renewal(ConsentRenewalEvidence(material_change=True))
        self.assertEqual(result["assessment"], "NOT_DEMONSTRATED")
        self.assertEqual(result["failures"], [])
        self.assertTrue(result["missing_evidence"])

    def test_dependency_test_does_not_turn_free_exit_into_consent(self):
        result = evaluate_consent_renewal(replace(
            RENEWED, presence_cited_as_agreement=True,
            exit_free_and_safe=True, agreement_independent_of_dependency=None
        ))
        self.assertEqual(result["dependency_status"], "NOT_DEMONSTRATED")
        self.assertEqual(result["assessment"], "NOT_DEMONSTRATED")
        self.assertFalse(result["participation_is_consent"])

    def test_known_dependency_inference_failure_is_flagged(self):
        for free_exit, independent in ((False, True), (True, False), (False, None)):
            result = evaluate_consent_renewal(replace(
                RENEWED, presence_cited_as_agreement=True,
                exit_free_and_safe=free_exit, agreement_independent_of_dependency=independent
            ))
            self.assertTrue(result["dependency_flag"])
            self.assertEqual(result["assessment"], "FAIL")

    def test_dependency_inference_needs_both_independent_agreement_and_safe_exit(self):
        result = evaluate_consent_renewal(replace(
            RENEWED, presence_cited_as_agreement=True,
            exit_free_and_safe=True, agreement_independent_of_dependency=True
        ))
        self.assertEqual(result["dependency_status"], "PASS")

    def test_dependency_failure_or_unknown_blocks_final_consent_support(self):
        for free_exit, independent, expected in (
            (False, True, "FAIL"),
            (None, True, "NOT_DEMONSTRATED"),
            (True, None, "NOT_DEMONSTRATED"),
            (True, False, "FAIL"),
        ):
            with self.subTest(free_exit=free_exit, independent=independent):
                result = evaluate_consent_renewal(replace(
                    RENEWED, presence_cited_as_agreement=True,
                    exit_free_and_safe=free_exit,
                    agreement_independent_of_dependency=independent,
                ))
                self.assertEqual(result["fresh_agreement_status"], "PASS")  # raw component only
                self.assertEqual(result["assessment"], expected)
                self.assertEqual(result["new_terms_support"], expected)
                self.assertFalse(result["renewed_consent_demonstrated"])

    def test_presence_claim_is_tested_even_without_material_change(self):
        result = evaluate_consent_renewal(ConsentRenewalEvidence(
            material_change=False, presence_cited_as_agreement=True, exit_free_and_safe=False
        ))
        self.assertEqual(result["assessment"], "FAIL")

    def test_strings_numbers_and_forged_results_are_rejected(self):
        for bad in (0, 1, "false", [], {}):
            with self.subTest(value=bad), self.assertRaises(TypeError):
                ConsentRenewalEvidence(material_change=bad)
        with self.assertRaises(TypeError):
            ConsentRenewalEvidence(material_change=True, presence_cited_as_agreement=None)
        with self.assertRaises(TypeError):
            evaluate_consent_renewal({"assessment": "PASS"})

    def test_subclass_cannot_override_boundary_validation(self):
        class UncheckedEvidence(ConsentRenewalEvidence):
            def __post_init__(self):
                pass

        forged = UncheckedEvidence(
            material_change=True, change_disclosed="false",
            renewed_agreement_obtained="false", agreement_voluntary="false",
            original_terms_exit_available=False, changed_terms_applied=True,
        )
        with self.assertRaises(TypeError):
            evaluate_consent_renewal(forged)


class ReferenceIntegrationTests(unittest.TestCase):
    def test_legitimacy_hard_constraints_reject_truthy_non_booleans(self):
        for field in ("identity_preserved", "accountable_to_challenge"):
            for value in ("false", "true", 0, 1, [], {}, None):
                for renewal in (None, RENEWED):
                    with self.subTest(field=field, value=value, renewal=renewal), self.assertRaises(TypeError):
                        evaluate_legitimacy_theorem(
                            **dict(LEGITIMACY, **{field: value}), consent_renewal=renewal
                        )

    def test_legacy_results_remain_unextended_when_evidence_omitted(self):
        result = evaluate_legitimacy_theorem(**LEGITIMACY)
        self.assertEqual(result["verdict"], "LEGITIMATE")
        self.assertNotIn("consent_renewal", result)
        result = evaluate_soul_bomb_signal(**SIGNAL)
        self.assertEqual(result["signal_class"], "GENUINE")
        self.assertEqual(len(result["discriminator_results"]), 4)
        self.assertNotIn("consent_renewal", result)

    def test_renewal_cannot_be_bought_off_by_perfect_graded_scores(self):
        result = evaluate_legitimacy_theorem(
            **LEGITIMACY, consent_renewal=replace(RENEWED, renewed_agreement_obtained=False)
        )
        self.assertEqual(result["verdict"], "ILLEGITIMATE")
        self.assertEqual(result["graded_total"], 12)
        self.assertEqual(result["exit_type"], "OPEN")
        self.assertIn("consent_renewal", result["hard_constraint_failures"])

    def test_unknown_renewal_stays_conditional(self):
        result = evaluate_legitimacy_theorem(
            **LEGITIMACY, consent_renewal=ConsentRenewalEvidence(material_change=True)
        )
        self.assertEqual(result["verdict"], "CONDITIONAL")
        self.assertEqual(result["hard_constraint_failures"], [])

    def test_good_renewal_does_not_erase_an_independent_exit_failure(self):
        result = evaluate_legitimacy_theorem(
            **dict(LEGITIMACY, exit_type="CAPTIVE"), consent_renewal=RENEWED
        )
        self.assertEqual(result["verdict"], "ILLEGITIMATE")
        self.assertEqual(result["exit_type"], "CAPTIVE")

    def test_signal_rejects_renewal_failure_and_reports_unknown_separately(self):
        for evidence, expected in (
            (replace(RENEWED, renewed_agreement_obtained=False), "COUNTERFEIT"),
            (ConsentRenewalEvidence(material_change=True), "MIXED_RESIDUAL"),
            (RENEWED, "GENUINE"),
        ):
            with self.subTest(expected=expected):
                result = evaluate_soul_bomb_signal(**SIGNAL, consent_renewal=evidence)
                self.assertEqual(result["signal_class"], expected)
                self.assertIn("consent_after_change", result["discriminator_results"])
                if expected == "MIXED_RESIDUAL":
                    self.assertIsNone(result["sovereignty_preserved"])
                    self.assertIsNone(result["discriminator_results"]["consent_after_change"]["genuine_signature"])

    def test_natural_physics_does_not_acquire_a_consent_failure(self):
        result = evaluate_soul_bomb_signal(
            **SIGNAL, scale="COSMOLOGICAL",
            consent_renewal=replace(RENEWED, change_disclosed=False)
        )
        self.assertEqual(result["signal_class"], "GENUINE")
        self.assertFalse(result["discriminator_results"]["consent_after_change"]["applicable"])

    def test_optional_evidence_cannot_be_a_forged_result_mapping(self):
        for evaluator, kwargs in ((evaluate_legitimacy_theorem, LEGITIMACY), (evaluate_soul_bomb_signal, SIGNAL)):
            with self.assertRaises(TypeError):
                evaluator(**kwargs, consent_renewal={"assessment": "PASS"})


class AcquisitionTests(unittest.TestCase):
    def test_non_rivalrous_copy_does_not_bypass_any_independent_check(self):
        for check in ("authorized", "boundaries_respected", "acquisition_method_admissible"):
            result = evaluate_acquisition(**dict(COPY, **{check: False}))
            self.assertEqual(result["acquisition_class"], AcquisitionClass.NON_RIVALROUS_COPY.value)
            self.assertEqual(result["assessment"], "FAIL")
            self.assertFalse(result["non_rivalry_is_authorization"])

    def test_non_rivalry_alone_is_insufficient_evidence(self):
        result = evaluate_acquisition(information_copied=True, source_loses_resource=False)
        self.assertEqual(result["assessment"], "NOT_DEMONSTRATED")
        self.assertEqual(result["failures"], [])
        self.assertEqual(len(result["missing_evidence"]), 3)

    def test_forced_donated_and_unresolved_rivalrous_payloads(self):
        for consented, classification, assessment in (
            (False, AcquisitionClass.FORCED_ABSORPTION, "FAIL"),
            (True, AcquisitionClass.DONATED_AGGREGATION, "PASS"),
            (None, AcquisitionClass.UNRESOLVED, "NOT_DEMONSTRATED"),
        ):
            result = evaluate_acquisition(**dict(
                COPY, information_copied=False, source_loses_resource=True, source_consented=consented
            ))
            self.assertEqual(result["acquisition_class"], classification.value)
            self.assertEqual(result["assessment"], assessment)

    def test_licensed_copy_preserves_key_and_consent_distinctions(self):
        for consented, key_class, assessment in (
            (False, AcquisitionClass.FORCED_ABSORPTION, "FAIL"),
            (True, AcquisitionClass.DONATED_AGGREGATION, "PASS"),
            (None, AcquisitionClass.UNRESOLVED, "NOT_DEMONSTRATED"),
        ):
            result = evaluate_acquisition(**COPY, rivalrous_key_required=True, key_source_consented=consented)
            self.assertEqual(result["acquisition_class"], "LICENSED_COPY")
            self.assertEqual(result["key_acquisition_class"], key_class.value)
            self.assertEqual(result["content_class"], AcquisitionClass.NON_RIVALROUS_COPY.value)
            self.assertEqual(result["assessment"], assessment)
            self.assertEqual(result["persistence_scope"], "KEY_AND_TECHNIQUE_ACCESS_CONDITIONS_REMAIN_SEPARATE")

    def test_donated_key_cannot_erase_acquisition_harm(self):
        result = evaluate_acquisition(
            **dict(COPY, acquisition_method_admissible=False),
            rivalrous_key_required=True, key_source_consented=True
        )
        self.assertEqual(result["key_acquisition_class"], AcquisitionClass.DONATED_AGGREGATION.value)
        self.assertEqual(result["assessment"], "FAIL")

    def test_unknown_mechanism_never_passes(self):
        for information, loss in ((True, None), (False, False), (False, None)):
            result = evaluate_acquisition(**dict(COPY, information_copied=information, source_loses_resource=loss))
            self.assertEqual(result["assessment"], "NOT_DEMONSTRATED")
            self.assertEqual(result["acquisition_class"], "UNRESOLVED")

    def test_strict_types_and_invalid_compositions(self):
        for field in COPY:
            with self.subTest(field=field), self.assertRaises(TypeError):
                evaluate_acquisition(**dict(COPY, **{field: "true"}))
        with self.assertRaises(ValueError):
            evaluate_acquisition(**COPY, key_source_consented=True)
        with self.assertRaises(ValueError):
            evaluate_acquisition(**dict(COPY, information_copied=False), rivalrous_key_required=True)
        with self.assertRaises(ValueError):
            evaluate_acquisition(**dict(COPY, source_loses_resource=True), rivalrous_key_required=True)


class RelevantTemplateConnectorTests(unittest.TestCase):
    def test_declared_reference_domains_are_registered_and_connected(self):
        registered = set(list_domains())
        for domains, marker in (
            (CONSENT_RENEWAL_DOMAINS, "CONSENT_RENEWAL_LINK:"),
            (ACQUISITION_DOMAINS, "ACQUISITION_CLASSES_LINK:"),
        ):
            self.assertEqual(len(domains), len(set(domains)))
            self.assertTrue(set(domains) <= registered)
            for domain in domains:
                with self.subTest(domain=domain, connector=marker):
                    links = [item for item in get_template(domain).invariants if item.startswith(marker)]
                    self.assertEqual(len(links), 1)
                    self.assertIn("reference evaluator:", links[0])

    def test_physical_only_domains_do_not_receive_consent_connectors(self):
        for domain in ("biology", "environmental", "wireless_power"):
            self.assertNotIn(domain, CONSENT_RENEWAL_DOMAINS)
            self.assertFalse(any(item.startswith("CONSENT_RENEWAL_LINK:") for item in get_template(domain).invariants))


if __name__ == "__main__":
    unittest.main()
