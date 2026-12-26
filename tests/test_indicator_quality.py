"""Integration and boundary tests for indicator quality diagnostics."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import auth
from database import connect, initialize
from domain import NotFoundError, ValidationError
from indicator_quality import analyze_product_indicators, indicator_issues, uncovered_periods
from seed import seed_demo_data
from services import CircularEconomyService


class CalendarCoverageTests(unittest.TestCase):
    def test_empty_period_covers_no_days(self):
        self.assertEqual(uncovered_periods("2026-01-01", "2026-01-31", []), [
            {"start": "2026-01-01", "end": "2026-01-31"},
        ])

    def test_clips_merges_and_orders_inclusive_intervals(self):
        gaps = uncovered_periods("2026-01-01", "2026-01-31", [
            ("2026-01-20", "2026-02-04"),
            ("2025-12-29", "2026-01-04"),
            ("2026-01-09", "2026-01-12"),
            ("2026-01-12", "2026-01-16"),
            ("2026-01-13", "2026-01-14"),
            ("2026-03-01", "2026-03-08"),
        ])
        self.assertEqual(gaps, [
            {"start": "2026-01-05", "end": "2026-01-08"},
            {"start": "2026-01-17", "end": "2026-01-19"},
        ])

    def test_adjacent_intervals_cover_leap_day(self):
        self.assertEqual(uncovered_periods("2024-02-28", "2024-03-01", [
            ("2024-02-28", "2024-02-29"),
            ("2024-03-01", "2024-03-01"),
        ]), [])

    def test_invalid_dates_are_rejected(self):
        with self.assertRaises(ValidationError):
            uncovered_periods("2026-01-02", "2026-01-01", [])
        with self.assertRaises(ValidationError):
            uncovered_periods("2026-01-01", "2026-01-02", [("bad", "2026-01-02")])

    def test_last_possible_date_does_not_overflow(self):
        self.assertEqual(uncovered_periods("9999-12-31", "9999-12-31", [
            ("9999-12-31", "9999-12-31"),
        ]), [])


class ProvenanceRuleTests(unittest.TestCase):
    def codes(self, **updates):
        row = {
            "unit": "kWh", "origin": "bill", "method": "meter", "factor_id": 8,
            "factor_key": "gas", "factor_version": "2026", "registered_factor_version": "2026",
            "denominator_unit": "kWh", "valid_from": "2026-01-01", "valid_to": "2026-12-31",
            "period_start": "2026-02-01", "period_end": "2026-02-28", "source_title": "Source",
            "source_url": "https://example.test/source", "quality": "measured", "evidence_status": "approved",
            "evidence_type": "utility-bill", "uncertainty_note": "Uncertainty is documented in the source",
        }
        row.update(updates)
        return {issue["code"] for issue in indicator_issues(row)}

    def test_complete_measured_record_has_no_diagnostic_flags(self):
        self.assertEqual(self.codes(), set())

    def test_simulated_estimated_and_unknown_uncertainty_are_distinct(self):
        self.assertEqual(self.codes(quality="simulated", uncertainty_note="Not quantified"),
                         {"simulated", "uncertainty_unquantified"})
        self.assertEqual(self.codes(quality="estimated"), {"estimated"})

    def test_measured_evidence_flags(self):
        self.assertEqual(self.codes(evidence_status="pending", evidence_type="synthetic-demo"),
                         {"unapproved_evidence", "synthetic_evidence"})

    def test_detects_mismatched_version_unit_dates_and_source(self):
        self.assertEqual(self.codes(factor_version="2025", unit="kg", period_start="2025-12-31",
                                    period_end="2027-01-01", source_url=""),
                         {"factor_version_mismatch", "factor_unit_mismatch", "factor_not_yet_valid",
                          "factor_expired", "factor_source_missing"})

    def test_unknown_and_non_applicable_factor_are_distinct(self):
        self.assertEqual(self.codes(factor_id=None, factor_version="unknown"), {"factor_unknown"})
        self.assertEqual(self.codes(factor_id=None, factor_version="not-applicable"), set())

    def test_missing_factor_and_fields_are_flagged(self):
        self.assertEqual(self.codes(factor_key=None, unit="", origin="", method="", factor_version=""),
                         {"missing_unit", "missing_origin", "missing_method", "missing_factor_version", "factor_missing"})


class ProductQualityIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.patcher = patch.object(auth, "PASSWORD_ITERATIONS", 1000)
        self.patcher.start()
        self.temp = tempfile.TemporaryDirectory()
        path = Path(self.temp.name) / "quality.sqlite3"
        initialize(path)
        self.db = connect(path)
        seed_demo_data(self.db)
        self.service = CircularEconomyService(self.db)
        row = self.db.execute("SELECT * FROM users WHERE login='demo.analyst'").fetchone()
        self.user = {"id": row["id"], "login": row["login"], "name": row["display_name"], "role": row["role"]}
        self.org = self.db.execute("SELECT id FROM organizations LIMIT 1").fetchone()[0]
        self.product = self.service.create_product(self.user, {
            "organization_id": self.org, "name": "Quality fixture", "sku": "QA-1", "lifecycle_boundary": "partial",
        })
        self.factor = self.db.execute("SELECT * FROM emission_factors LIMIT 1").fetchone()

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()
        self.patcher.stop()

    def add_indicator(self, start, end, quality="estimated"):
        return self.service.create_indicator(self.user, {
            "organization_id": self.org, "product_id": self.product["id"], "category": "energy", "metric": "Gas",
            "value": 10, "unit": "kWh", "period_start": start, "period_end": end,
            "origin": "Synthetic sample", "method": "Synthetic meter fixture", "factor_id": self.factor["id"],
            "factor_version": self.factor["version"], "quality": quality, "uncertainty_note": "Not quantified",
        })

    def test_empty_product_has_all_categories_missing_for_the_period(self):
        result = analyze_product_indicators(self.db, self.product["id"], "2026-01-01", "2026-01-31")
        self.assertEqual(result["indicator_count"], 0)
        self.assertEqual(len(result["categories"]), 9)
        self.assertTrue(all(row["uncovered_periods"] == [{"start": "2026-01-01", "end": "2026-01-31"}]
                            for row in result["categories"]))

    def test_period_filters_records_and_reports_gaps_and_quality(self):
        self.add_indicator("2026-01-01", "2026-01-10")
        self.add_indicator("2026-01-20", "2026-01-31", "simulated")
        self.add_indicator("2026-02-01", "2026-02-05")
        result = analyze_product_indicators(self.db, self.product["id"], "2026-01-01", "2026-01-31")
        self.assertEqual(result["indicator_count"], 2)
        self.assertEqual(result["quality_counts"], {"measured": 0, "estimated": 1, "simulated": 1})
        energy = next(item for item in result["categories"] if item["category"] == "energy")
        self.assertEqual(energy["uncovered_periods"], [{"start": "2026-01-11", "end": "2026-01-19"}])
        self.assertIn("uncertainty_unquantified", {issue["code"] for issue in result["indicators"][0]["issues"]})

    def test_all_time_report_does_not_claim_calendar_coverage(self):
        self.add_indicator("2026-01-01", "2026-01-10")
        result = analyze_product_indicators(self.db, self.product["id"])
        self.assertEqual(result["indicator_count"], 1)
        self.assertNotIn("uncovered_periods", result["categories"][0])

    def test_rejects_unknown_product_and_incomplete_period(self):
        with self.assertRaises(NotFoundError):
            analyze_product_indicators(self.db, 999999)
        with self.assertRaises(ValidationError):
            analyze_product_indicators(self.db, self.product["id"], "2026-01-01")


if __name__ == "__main__":
    unittest.main()
