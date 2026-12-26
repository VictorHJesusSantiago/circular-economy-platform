"""Integration and arithmetic tests for the material-composition snapshot."""

from __future__ import annotations

import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import auth
from database import connect, initialize
from domain import NotFoundError, ValidationError
from material_balance import _finite_number, build_material_balance
from seed import seed_demo_data
from services import CircularEconomyService


class MaterialBalanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.password_patch = patch.object(auth, "PASSWORD_ITERATIONS", 1000)
        cls.password_patch.start()

    @classmethod
    def tearDownClass(cls):
        cls.password_patch.stop()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "materials.sqlite3"
        initialize(self.path)
        self.db = connect(self.path)
        seed_demo_data(self.db)
        self.service = CircularEconomyService(self.db)
        user = self.db.execute("SELECT * FROM users WHERE login='demo.analyst'").fetchone()
        self.actor = {"id": user["id"], "login": user["login"], "name": user["display_name"], "role": user["role"]}
        self.organization = self.db.execute("SELECT id FROM organizations").fetchone()[0]
        self.supplier = self.db.execute("SELECT id FROM suppliers").fetchone()[0]
        self.product = self.service.create_product(self.actor, {
            "organization_id": self.organization,
            "name": "Synthetic balance product",
            "sku": "BAL-1",
            "lifecycle_boundary": "partial",
        })

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def add_material(self, name, quantity, share, unit="kg"):
        manager = self.db.execute("SELECT * FROM users WHERE login='demo.manager'").fetchone()
        actor = {"id": manager["id"], "role": manager["role"]}
        material = self.service.create_material(actor, {
            "name": name,
            "material_category": "synthetic fixture",
            "base_unit": unit,
            "recycled_content_percent": share,
            "demonstration_data": True,
        })
        return self.service.add_product_material(self.actor, self.product["id"], {
            "material_id": material["id"],
            "supplier_id": self.supplier,
            "quantity": quantity,
            "unit": unit,
            "origin_country": "GB",
        })

    def balance(self):
        return build_material_balance(self.db, self.product["id"])

    def test_empty_product_explicitly_reports_missing_inputs(self):
        result = self.balance()
        self.assertEqual(result["product"]["id"], self.product["id"])
        self.assertEqual(result["lines"], [])
        self.assertEqual(result["by_unit"], [])
        self.assertIn("No material inputs", result["missing_data"][0])
        self.assertEqual(result["quality"], "declared")

    def test_unknown_product_is_not_silently_empty(self):
        with self.assertRaises(NotFoundError):
            build_material_balance(self.db, 999999)

    def test_weighted_share_and_coverage_use_quantities(self):
        self.add_material("Synthetic steel A", 3, 20)
        self.add_material("Synthetic steel B", 1, 60)
        result = self.balance()
        summary = result["by_unit"][0]
        self.assertEqual(summary["unit"], "kg")
        self.assertEqual(summary["input_quantity"], 4)
        self.assertAlmostEqual(summary["declared_recycled_quantity"], 1.2)
        self.assertAlmostEqual(summary["declared_recycled_percent_of_known_quantity"], 30)
        self.assertAlmostEqual(summary["coverage_percent"], 100)
        self.assertAlmostEqual(summary["possible_recycled_percent_min"], 30)
        self.assertAlmostEqual(summary["possible_recycled_percent_max"], 30)

    def test_unknown_content_produces_bounds_and_does_not_claim_zero(self):
        self.add_material("Synthetic known", 2, 50)
        self.add_material("Synthetic unknown", 2, None)
        result = self.balance()
        summary = result["by_unit"][0]
        self.assertEqual(summary["quantity_with_missing_recycled_content"], 2)
        self.assertEqual(summary["coverage_percent"], 50)
        self.assertEqual(summary["possible_recycled_percent_min"], 25)
        self.assertEqual(summary["possible_recycled_percent_max"], 75)
        self.assertEqual(result["lines"][1]["recycled_content_quality"], "missing")
        self.assertIsNone(result["lines"][1]["declared_recycled_quantity"])
        self.assertTrue(any("missing" in gap for gap in result["missing_data"]))

    def test_all_unknown_shares_have_full_range_without_division_error(self):
        self.add_material("Synthetic unknown only", 12, None)
        summary = self.balance()["by_unit"][0]
        self.assertIsNone(summary["declared_recycled_percent_of_known_quantity"])
        self.assertEqual(summary["coverage_percent"], 0)
        self.assertEqual(summary["possible_recycled_percent_min"], 0)
        self.assertEqual(summary["possible_recycled_percent_max"], 100)

    def test_unlike_units_are_never_added_together(self):
        self.add_material("Synthetic count", 3, 40, "piece")
        self.add_material("Synthetic weight", 2, 80, "kg")
        result = self.balance()
        self.assertEqual([item["unit"] for item in result["by_unit"]], ["kg", "piece"])
        self.assertEqual([item["input_quantity"] for item in result["by_unit"]], [2, 3])
        self.assertTrue(any("Different units" in gap for gap in result["missing_data"]))

    def test_trace_retains_declaration_and_synthetic_status(self):
        relation = self.add_material("Synthetic trace", 5, 75)
        result = self.balance()
        line = result["lines"][0]
        self.assertEqual(line["product_material_id"], relation["id"])
        self.assertEqual(line["declaration_id"], relation["declaration_id"])
        self.assertEqual(line["origin_country"], "GB")
        self.assertEqual(line["origin_status"], "declared")
        self.assertIsNone(line["origin_evidence_status"])
        self.assertTrue(line["synthetic_material"])
        self.assertTrue(line["synthetic_supplier"])
        self.assertEqual(line["recycled_content_quality"], "declared")
        self.assertTrue(any("not been verified" in gap for gap in result["missing_data"]))

    def test_extreme_invalid_values_fail_before_calculation(self):
        for value in (True, math.inf, -math.inf, math.nan, "invalid", None):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    _finite_number(value, "example")

    def test_snapshot_reflects_current_persisted_composition(self):
        self.add_material("Synthetic persisted", 4, 25)
        self.db.close()
        self.db = connect(self.path)
        result = self.balance()
        self.assertEqual(result["by_unit"][0]["declared_recycled_quantity"], 1)
        self.assertIn("not statistical uncertainty", result["by_unit"][0]["bounds_interpretation"])
        self.assertIn("Output, losses, recovery", result["missing_data"][-1])


if __name__ == "__main__":
    unittest.main()
