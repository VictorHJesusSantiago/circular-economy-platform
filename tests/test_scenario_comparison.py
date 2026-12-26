"""Tests for scope-safe comparison of simulated scenario snapshots."""

from __future__ import annotations

import copy
import tempfile
import unittest
from pathlib import Path

from database import connect, initialize
from domain import AuthorizationError, ConflictError, NotFoundError, ValidationError
from scenario_comparison import compare_scenarios, compare_snapshots
from seed import seed_demo_data
from services import CircularEconomyService


def example(value=10.0):
    factor = 0.18231
    return {
        "id": 1, "product_id": 3, "total_kg_co2e": value * factor,
        "uncertainty_note": "Not quantified", "missing_data": [{"item": "use", "reason": "missing"}],
        "items": [{
            "indicator_id": 2, "activity_value": value, "factor_value": factor,
            "result_kg_co2e": value * factor,
            "provenance": {
                "metric": "Gas", "activity_unit": "kWh", "period": ["2026-01-01", "2026-12-31"],
                "factor_key": "gas", "factor_version": "2026", "factor_unit": "kgCO2e",
                "quality": "estimated", "origin": "invoice", "method": "entered",
                "factor_source_url": "https://example.org/factor", "factor_uncertainty": "unknown",
                "activity_uncertainty": "unknown",
            },
        }],
    }


class SnapshotComparisonTests(unittest.TestCase):
    def test_activity_change_produces_signed_simulated_delta(self):
        result = compare_snapshots(example(10), example(8))
        self.assertAlmostEqual(result["delta"], -0.36462)
        self.assertAlmostEqual(result["relative_delta_percent"], -20)
        self.assertEqual(result["quality"], "simulated")
        self.assertEqual(result["lines"][0]["baseline"]["origin"], "invoice")
        self.assertEqual(result["lines"][0]["alternative"]["quality"], "estimated")
        self.assertEqual(result["baseline_uncertainty"], "Not quantified")
        self.assertTrue(result["missing_data_matches"])

    def test_zero_baseline_does_not_invent_percentage(self):
        result = compare_snapshots(example(0), example(10))
        self.assertIsNone(result["relative_delta_percent"])
        self.assertGreater(result["delta"], 0)

    def test_missing_data_difference_is_exposed(self):
        changed = example()
        changed["missing_data"].append({"item": "materials", "reason": "missing factor"})
        result = compare_snapshots(example(), changed)
        self.assertFalse(result["missing_data_matches"])
        self.assertEqual(len(result["alternative_missing_data"]), 2)
        self.assertIn("not zero", result["interpretation"])

    def test_product_mismatch_rejected(self):
        changed = example()
        changed["product_id"] = 4
        with self.assertRaises(ConflictError):
            compare_snapshots(example(), changed)

    def test_factor_version_period_unit_and_metric_mismatch_rejected(self):
        changes = {
            "factor_version": "2027", "factor_key": "other", "metric": "Electricity",
            "activity_unit": "litres", "period": ["2025-01-01", "2025-12-31"],
        }
        for field, value in changes.items():
            with self.subTest(field=field):
                changed = example()
                changed["items"][0]["provenance"][field] = value
                with self.assertRaises(ConflictError):
                    compare_snapshots(example(), changed)

    def test_duplicate_metric_is_ambiguous(self):
        changed = example()
        changed["items"].append(copy.deepcopy(changed["items"][0]))
        changed["total_kg_co2e"] *= 2
        with self.assertRaises(ConflictError):
            compare_snapshots(example(), changed)

    def test_inconsistent_pinned_value_and_total_are_rejected(self):
        for field in ("result_kg_co2e", "total_kg_co2e"):
            with self.subTest(field=field):
                changed = example()
                target = changed if field == "total_kg_co2e" else changed["items"][0]
                target[field] = 123
                with self.assertRaises(ConflictError):
                    compare_snapshots(example(), changed)

    def test_invalid_numbers_and_missing_provenance_rejected(self):
        for value in (-1, float("nan"), float("inf"), True, "1"):
            with self.subTest(value=value):
                changed = example()
                changed["items"][0]["activity_value"] = value
                with self.assertRaises(ValidationError):
                    compare_snapshots(example(), changed)
        changed = example()
        del changed["items"][0]["provenance"]["period"]
        with self.assertRaises(ValidationError):
            compare_snapshots(example(), changed)

    def test_changed_factor_value_with_same_version_is_rejected(self):
        changed = example()
        changed["items"][0]["factor_value"] = 0.2
        changed["items"][0]["result_kg_co2e"] = 2
        changed["total_kg_co2e"] = 2
        with self.assertRaises(ConflictError):
            compare_snapshots(example(), changed)


class StoredScenarioComparisonTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        path = Path(self.temp.name) / "comparison.sqlite"
        initialize(path)
        self.db = connect(path)
        seed_demo_data(self.db)
        self.service = CircularEconomyService(self.db)
        row = self.db.execute("SELECT * FROM users WHERE login='demo.analyst'").fetchone()
        self.actor = {"id": row["id"], "role": row["role"]}
        self.org = self.db.execute("SELECT id FROM organizations").fetchone()[0]
        self.factor = self.db.execute("SELECT * FROM emission_factors").fetchone()

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def test_compare_two_persisted_scenarios_and_retain_gaps(self):
        product = self.service.create_product(self.actor, {
            "organization_id": self.org, "name": "Sample", "sku": "compare-1",
            "lifecycle_boundary": "partial",
        })
        ids = []
        for value in (100, 80):
            indicator = self.service.create_indicator(self.actor, {
                "organization_id": self.org, "product_id": product["id"], "category": "energy",
                "metric": "Natural gas", "value": value, "unit": "kWh",
                "period_start": "2026-01-01", "period_end": "2026-12-31",
                "origin": "Synthetic activity", "method": "Estimated quantity",
                "factor_id": self.factor["id"], "factor_version": self.factor["version"],
                "quality": "estimated", "uncertainty_note": "Unquantified",
            })
            scenario = self.service.create_scenario(self.actor, {
                "product_id": product["id"], "name": str(value), "indicator_ids": [indicator["id"]],
            })
            ids.append(scenario["id"])
        result = compare_scenarios(self.service, self.actor, *ids)
        self.assertAlmostEqual(result["delta"], -20 * self.factor["value"])
        self.assertEqual(result["baseline_scenario_id"], ids[0])
        self.assertTrue(result["baseline_missing_data"])
        self.assertIn("gov.uk", result["lines"][0]["baseline"]["factor_source_url"])

    def test_unknown_scenario_and_invalid_ids_are_rejected(self):
        with self.assertRaises(NotFoundError):
            compare_scenarios(self.service, self.actor, 999, 999)
        for invalid in (0, -1, True, "1"):
            with self.subTest(invalid=invalid), self.assertRaises(ValidationError):
                compare_scenarios(self.service, self.actor, invalid, 1)

    def test_authorization_is_checked_before_lookup(self):
        with self.assertRaises(AuthorizationError):
            compare_scenarios(self.service, {"role": "invalid"}, 999, 999)


if __name__ == "__main__":
    unittest.main()
