"""Tests for report contents, traceability, and safe downloadable spreadsheets."""

from __future__ import annotations

import csv
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import auth
from database import connect, initialize
from reporting import export_report, json_export, product_csv, scenario_csv, spreadsheet_safe
from seed import seed_demo_data
from services import CircularEconomyService


class ReportingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.iterations = patch.object(auth, "PASSWORD_ITERATIONS", 1000)
        cls.iterations.start()

    @classmethod
    def tearDownClass(cls):
        cls.iterations.stop()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "reports.sqlite3"
        initialize(self.path)
        self.db = connect(self.path)
        seed_demo_data(self.db)
        self.service = CircularEconomyService(self.db)
        self.users = {row["login"]: {"id": row["id"], "login": row["login"], "name": row["display_name"], "role": row["role"]}
                      for row in self.db.execute("SELECT * FROM users").fetchall()}
        self.organization = self.db.execute("SELECT * FROM organizations").fetchone()
        self.factor = self.db.execute("SELECT * FROM emission_factors").fetchone()
        self.product = self.service.create_product(self.users["demo.analyst"], {
            "organization_id": self.organization["id"], "name": "Report panel", "sku": "RPT-01",
            "description": "Synthetic export fixture", "lifecycle_boundary": "partial",
        })
        self.indicator = self.service.create_indicator(self.users["demo.analyst"], {
            "organization_id": self.organization["id"], "product_id": self.product["id"],
            "category": "energy", "metric": "Gas use", "value": 20, "unit": "kWh",
            "period_start": "2026-03-01", "period_end": "2026-03-31",
            "origin": "Synthetic activity fixture", "method": "Energy quantity multiplied by a documented factor",
            "factor_id": self.factor["id"], "factor_version": self.factor["version"],
            "quality": "estimated", "uncertainty_note": "Activity uncertainty not quantified",
        })
        self.scenario = self.service.create_scenario(self.users["demo.analyst"], {
            "product_id": self.product["id"], "name": "Export scenario", "indicator_ids": [self.indicator["id"]],
        })

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def test_spreadsheet_formula_prefixes_are_neutralized(self):
        for text in ("=2+2", "+SUM(A1:A4)", "-cmd|' /C calc'!A0", "@SUM(A1:A2)", " \t=1+1"):
            with self.subTest(text=text):
                safe = spreadsheet_safe(text)
                self.assertTrue(safe.startswith("'"))
                self.assertEqual(safe[1:], text)
        self.assertEqual(spreadsheet_safe(" ordinary text"), " ordinary text")
        self.assertEqual(spreadsheet_safe(None), "")

    def test_product_csv_has_bom_header_and_all_indicator_provenance(self):
        report = self.service.product_report(self.product["id"])
        data = product_csv(report)
        self.assertTrue(data.startswith(b"\xef\xbb\xbf"))
        rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
        self.assertEqual(rows[0]["record_type"], "energy")
        self.assertEqual(rows[0]["factor_version"], "2026")
        self.assertEqual(rows[0]["quality"], "estimated")
        self.assertEqual(rows[0]["origin"], "Synthetic activity fixture")
        self.assertEqual(rows[0]["period_start"], "2026-03-01")
        self.assertIn("documented factor", rows[0]["method"])
        self.assertIn("not quantified", rows[0]["uncertainty"])
        self.assertTrue(any(row["record_type"] == "missing_data" and "transport" in row["missing_data"] for row in rows))

    def test_product_report_json_is_unicode_readable_and_contains_data_gaps(self):
        report = self.service.product_report(self.product["id"])
        content_type, data = json_export(report)
        decoded = json.loads(data.decode("utf-8"))
        self.assertEqual(content_type, "application/json; charset=utf-8")
        self.assertEqual(decoded["product"]["sku"], "RPT-01")
        self.assertIn("transport activity and factor", decoded["missing_data"])
        self.assertIn("simulated values", decoded["quality_policy"])
        self.assertEqual(decoded["format"], "json")
        self.assertIn("exported_at", decoded)

    def test_scenario_csv_explains_calculation_and_each_missing_stage(self):
        data = scenario_csv(self.scenario).decode("utf-8-sig")
        rows = list(csv.DictReader(io.StringIO(data)))
        calculation = next(row for row in rows if row["row_type"] == "calculation")
        gaps = [row for row in rows if row["row_type"] == "missing_data"]
        self.assertEqual(calculation["factor_key"], "uk-natural-gas-gross-cv")
        self.assertEqual(calculation["factor_version"], "2026")
        self.assertEqual(calculation["quality"], "simulated")
        self.assertEqual(calculation["result_kg_co2e"], str(20 * 0.18231))
        self.assertIn("gov.uk", calculation["factor_source_url"])
        self.assertTrue(any("transport" in row["missing_data"] for row in gaps))
        self.assertTrue(all(row["quality"] == "simulated" for row in rows))

    def test_scenario_json_includes_factor_activity_and_quality_uncertainty(self):
        content_type, data, filename = export_report(self.service, "scenario", self.scenario["id"], "json")
        parsed = json.loads(data.decode("utf-8"))
        self.assertEqual(content_type, "application/json; charset=utf-8")
        self.assertEqual(filename, f"scenario-{self.scenario['id']}-provenance.json")
        self.assertEqual(parsed["total"]["quality"], "simulated")
        trace = parsed["items"][0]["provenance"]
        self.assertEqual(trace["activity_unit"], "kWh")
        self.assertEqual(trace["factor_denominator_unit"], "kWh")
        self.assertIn("unquantified", trace["factor_uncertainty"])
        self.assertEqual(parsed["status"], "incomplete")

    def test_csv_export_neutralizes_formula_like_user_fields(self):
        report = {
            "materials": [],
            "indicators": [{
                "id": 7, "category": "energy", "metric": "=HYPERLINK(\"bad\")", "value": 1,
                "unit": "kWh", "period_start": "2026-01-01", "period_end": "2026-01-01",
                "origin": "  +formula", "method": "@unsafe", "factor_version": "2026",
                "quality": "estimated", "factor_source_title": "-source",
            }],
        }
        data = product_csv(report).decode("utf-8-sig")
        row = next(csv.DictReader(io.StringIO(data)))
        self.assertTrue(row["name"].startswith("'="))
        self.assertTrue(row["origin"].startswith("'  +"))
        self.assertTrue(row["method"].startswith("'@"))
        self.assertTrue(row["source"].startswith("'-"))

    def test_csv_neutralization_checks_bom_and_control_prefixes(self):
        for payload in ("\ufeff=1", "\r+1", "\n@1", "\t-1"):
            with self.subTest(payload=repr(payload)):
                result = spreadsheet_safe(payload)
                self.assertTrue(result.startswith("'"))

    def test_product_csv_preserves_declared_material_origin(self):
        material = self.db.execute("SELECT * FROM materials LIMIT 1").fetchone()
        supplier = self.db.execute("SELECT * FROM suppliers LIMIT 1").fetchone()
        self.service.add_product_material(self.users["demo.analyst"], self.product["id"], {
            "material_id": material["id"], "supplier_id": supplier["id"], "quantity": 3,
            "unit": material["base_unit"], "origin_country": "GB",
        })
        data = product_csv(self.service.product_report(self.product["id"])).decode("utf-8-sig")
        rows = list(csv.DictReader(io.StringIO(data)))
        material_row = next(row for row in rows if row["record_type"] == "material")
        self.assertEqual(material_row["origin"], "GB")
        self.assertIn("declared", material_row["method"])
        self.assertEqual(material_row["quality"], "declared")
        balance = next(row for row in rows if row["record_type"] == "material_balance")
        self.assertEqual(balance["unit"], material["base_unit"])
        self.assertEqual(balance["quality"], "declared")
        self.assertIn("not statistical", balance["uncertainty"])

    def test_unsupported_formats_and_report_kinds_are_rejected(self):
        with self.assertRaises(ValueError):
            export_report(self.service, "product", self.product["id"], "pdf")
        with self.assertRaises(Exception):
            export_report(self.service, "organization", 1, "json")

    def test_json_export_keeps_nested_numbers_and_utf8_without_ascii_escape(self):
        content_type, data = json_export({"factor": 0.18231, "label": "ciclo de vida"})
        decoded = data.decode("utf-8")
        self.assertIn("ciclo de vida", decoded)
        self.assertNotIn("\\u00ed", decoded)
        self.assertEqual(json.loads(decoded)["factor"], 0.18231)

    def test_report_filename_is_scoped_to_selected_record(self):
        _, _, product_name = export_report(self.service, "product", self.product["id"], "csv")
        _, _, scenario_name = export_report(self.service, "scenario", self.scenario["id"], "csv")
        self.assertEqual(product_name, f"product-{self.product['id']}-provenance.csv")
        self.assertEqual(scenario_name, f"scenario-{self.scenario['id']}-provenance.csv")


if __name__ == "__main__":
    unittest.main()
