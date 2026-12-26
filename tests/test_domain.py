"""Behavioral tests for the validation and authorization boundary."""

from __future__ import annotations

import math
import unittest

from domain import (
    AuthorizationError,
    ConflictError,
    ValidationError,
    boolean_value,
    confidence_label,
    country_code,
    enforce_role,
    enum_value,
    identifier,
    iso_date,
    optional_text,
    positive_number,
    require_approved_evidence,
    require_text,
    validate_factor_binding,
    validate_indicator_payload,
    validate_period,
)


class TextValidationTests(unittest.TestCase):
    def test_required_text_is_trimmed_and_bounded(self):
        self.assertEqual(require_text("  recycled steel  ", "name"), "recycled steel")
        for value in (None, "", "  ", 7, [], {}):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                require_text(value, "name")
        with self.assertRaises(ValidationError):
            require_text("x" * 20, "sku", maximum=12)

    def test_control_characters_are_not_silently_preserved(self):
        for value in ("good\x00bad", "bad\x01value", "another\x7fvalue"):
            with self.subTest(value=repr(value)), self.assertRaises(ValidationError):
                require_text(value, "name")
        self.assertEqual(require_text("one\ntwo", "notes"), "one\ntwo")

    def test_optional_text_accepts_absence_but_not_objects(self):
        self.assertEqual(optional_text(None, "notes"), "")
        self.assertEqual(optional_text("  context  ", "notes"), "context")
        with self.assertRaises(ValidationError):
            optional_text({"unsafe": "object"}, "notes")
        with self.assertRaises(ValidationError):
            optional_text("z" * 13, "notes", maximum=12)

    def test_boolean_fields_reject_truthy_strings_and_numbers(self):
        self.assertFalse(boolean_value(None, "demonstration_data"))
        self.assertTrue(boolean_value(True, "demonstration_data"))
        for value in ("false", "true", 1, 0, [], {}):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                boolean_value(value, "demonstration_data")

    def test_country_code_is_normalized_and_restricted(self):
        self.assertEqual(country_code("gb"), "GB")
        self.assertEqual(country_code("BR"), "BR")
        for invalid in ("GBR", "1B", "éB", " ", None, 44):
            with self.subTest(invalid=invalid), self.assertRaises(ValidationError):
                country_code(invalid)

    def test_references_reject_path_traversal_and_controls(self):
        self.assertEqual(identifier("docs/evidence-2026.pdf"), "docs/evidence-2026.pdf")
        self.assertEqual(identifier("demo://synthetic/invoice"), "demo://synthetic/invoice")
        for invalid in ("../outside", "a/../../b", "C:\\secret", "bad\npath", ""):
            with self.subTest(invalid=invalid), self.assertRaises(ValidationError):
                identifier(invalid)


class NumericAndPeriodTests(unittest.TestCase):
    def test_positive_decimal_parser_rejects_boolean_and_non_finite_values(self):
        self.assertEqual(positive_number("2.5", "value"), 2.5)
        self.assertEqual(positive_number(0, "value", allow_zero=True), 0.0)
        invalid = [True, False, "n/a", [], None, float("nan"), float("inf"), -1]
        for value in invalid:
            with self.subTest(value=value), self.assertRaises(ValidationError):
                positive_number(value, "value", allow_zero=True)
        with self.assertRaises(ValidationError):
            positive_number(0, "quantity")

    def test_extremely_large_decimals_must_remain_finite(self):
        for value in (10**10000, "1e10000", "-inf"):
            with self.subTest(value=type(value).__name__), self.assertRaises(ValidationError):
                positive_number(value, "amount", allow_zero=True)
        self.assertTrue(math.isfinite(positive_number("1e6", "amount")))

    def test_calendar_dates_are_canonical_and_real(self):
        self.assertEqual(iso_date("2026-02-28", "period_start"), "2026-02-28")
        for value in ("2026-02-30", "26-01-01", "2026-1-01", "01/01/2026", ""):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                iso_date(value, "period_start")

    def test_period_end_must_not_precede_start(self):
        self.assertEqual(validate_period("2026-01-01", "2026-01-01"), ("2026-01-01", "2026-01-01"))
        with self.assertRaises(ValidationError):
            validate_period("2026-02-01", "2026-01-31")


class ProvenanceAndPolicyTests(unittest.TestCase):
    def indicator(self, **overrides):
        payload = {
            "category": "energy", "metric": "process gas", "value": 50,
            "unit": "kWh", "period_start": "2026-01-01", "period_end": "2026-01-31",
            "origin": "synthetic demonstration input", "method": "sample activity quantity",
            "factor_id": 1, "factor_version": "2026", "quality": "estimated",
            "evidence_id": None, "uncertainty_note": "not quantified", "notes": "",
        }
        payload.update(overrides)
        return payload

    def test_indicator_contract_requires_unit_period_origin_and_method(self):
        normalized = validate_indicator_payload(self.indicator())
        self.assertEqual(normalized["unit"], "kWh")
        self.assertEqual(normalized["factor_version"], "2026")
        self.assertEqual(normalized["quality"], "estimated")
        for field in ("unit", "origin", "method", "period_start", "period_end", "factor_version", "quality"):
            payload = self.indicator(**{field: ""})
            with self.subTest(field=field), self.assertRaises(ValidationError):
                validate_indicator_payload(payload)

    def test_indicator_version_is_explicit_even_without_a_factor(self):
        payload = validate_indicator_payload(self.indicator(factor_id=None, factor_version="not-applicable"))
        self.assertIsNone(payload["factor_id"])
        self.assertEqual(payload["factor_version"], "not-applicable")
        with self.assertRaises(ValidationError):
            validate_factor_binding(None, "2026")
        self.assertEqual(validate_factor_binding(4, "rev-a"), "rev-a")

    def test_indicator_ids_and_evidence_ids_must_be_positive_integers(self):
        for value in ("abc", -1, 0):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                validate_indicator_payload(self.indicator(evidence_id=value))
        self.assertEqual(validate_indicator_payload(self.indicator(evidence_id="5"))["evidence_id"], 5)

    def test_enumerations_reject_unrecognized_quality_or_category(self):
        self.assertEqual(enum_value("estimated", {"measured", "estimated"}, "quality"), "estimated")
        for category in ("carbon-intensity", "energy; drop table", None):
            with self.subTest(category=category), self.assertRaises(ValidationError):
                validate_indicator_payload(self.indicator(category=category))
        with self.assertRaises(ValidationError):
            validate_indicator_payload(self.indicator(quality="verified"))

    def test_measured_claim_requires_approved_evidence(self):
        require_approved_evidence("estimated", None)
        require_approved_evidence("simulated", "rejected")
        require_approved_evidence("measured", "approved")
        for status in (None, "pending", "rejected"):
            with self.subTest(status=status), self.assertRaises(ConflictError):
                require_approved_evidence("measured", status)

    def test_permission_matrix_keeps_viewer_read_only(self):
        for role in ("admin", "manager", "reviewer", "analyst", "viewer"):
            with self.subTest(role=role):
                enforce_role(role, "read")
                enforce_role(role, "report")
        enforce_role("reviewer", "review")
        enforce_role("manager", "manage")
        enforce_role("analyst", "capture")
        for role, capability in (("viewer", "capture"), ("analyst", "review"), ("reviewer", "manage"), ("unknown", "read"), ("", "read")):
            with self.subTest(role=role, capability=capability), self.assertRaises(AuthorizationError):
                enforce_role(role, capability)

    def test_labels_keep_estimates_and_simulations_distinct(self):
        self.assertIn("approved evidence", confidence_label("measured"))
        self.assertIn("Estimated", confidence_label("estimated"))
        self.assertIn("not a verified measurement", confidence_label("simulated"))
        with self.assertRaises(ValidationError):
            confidence_label("verified")


if __name__ == "__main__":
    unittest.main()
