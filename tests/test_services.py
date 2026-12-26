"""Integration tests for persistence, permissions, provenance, and calculation flow."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import auth
from database import connect, initialize
from domain import AuthorizationError, ConflictError, NotFoundError, ValidationError
from seed import FACTOR_SOURCE, seed_demo_data
from services import CircularEconomyService


class ServiceIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.iteration_override = patch.object(auth, "PASSWORD_ITERATIONS", 1200)
        cls.iteration_override.start()

    @classmethod
    def tearDownClass(cls):
        cls.iteration_override.stop()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database_file = Path(self.temp.name) / "platform.sqlite3"
        initialize(self.database_file)
        self.db = connect(self.database_file)
        seed_demo_data(self.db)
        self.service = CircularEconomyService(self.db)
        self.users = {
            row["login"]: {"id": row["id"], "login": row["login"], "name": row["display_name"], "role": row["role"]}
            for row in self.db.execute("SELECT * FROM users").fetchall()
        }
        self.organization = self.db.execute("SELECT * FROM organizations").fetchone()
        self.factor = self.db.execute("SELECT * FROM emission_factors").fetchone()
        self.material = self.db.execute("SELECT * FROM materials ORDER BY id LIMIT 1").fetchone()
        self.supplier = self.db.execute("SELECT * FROM suppliers ORDER BY id LIMIT 1").fetchone()

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def create_product(self, suffix="A"):
        return self.service.create_product(self.users["demo.analyst"], {
            "organization_id": self.organization["id"], "name": f"Circular panel {suffix}",
            "sku": f"CP-{suffix}", "description": "Synthetic product for workflow testing",
            "lifecycle_boundary": "partial",
        })

    def add_material(self, product_id, material_id=None, supplier_id=None, **overrides):
        payload = {
            "material_id": material_id or self.material["id"],
            "supplier_id": supplier_id or self.supplier["id"],
            "quantity": "2.5", "unit": self.material["base_unit"], "origin_country": "GB",
        }
        payload.update(overrides)
        return self.service.add_product_material(self.users["demo.analyst"], product_id, payload)

    def create_energy_indicator(self, product_id, **overrides):
        payload = {
            "organization_id": self.organization["id"], "product_id": product_id,
            "category": "energy", "metric": "Manufacturing gas", "value": 50,
            "unit": "kWh", "period_start": "2026-01-01", "period_end": "2026-01-31",
            "origin": "Synthetic activity for repeatable demonstration", "method": "User-entered gross CV energy quantity",
            "factor_id": self.factor["id"], "factor_version": self.factor["version"],
            "quality": "estimated", "uncertainty_note": "Activity interval not quantified",
        }
        payload.update(overrides)
        return self.service.create_indicator(self.users["demo.analyst"], payload)

    def test_seed_is_idempotent_and_has_one_sourced_factor(self):
        seed_demo_data(self.db)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM users").fetchone()[0], 5)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM organizations").fetchone()[0], 1)
        factors = self.db.execute("SELECT * FROM emission_factors").fetchall()
        self.assertEqual(len(factors), 1)
        self.assertEqual(factors[0]["value"], FACTOR_SOURCE["value"])
        self.assertIn("gov.uk", factors[0]["source_url"])
        self.assertEqual(factors[0]["unit"], "kgCO2e")
        self.assertEqual(factors[0]["denominator_unit"], "kWh")
        self.assertIn("unquantified", factors[0]["uncertainty_note"])

    def test_scenario_rejects_factor_outside_its_validity(self):
        product = self.create_product("EXPIRED")
        indicator = self.create_energy_indicator(product["id"], period_start="2025-01-01", period_end="2025-01-31")
        with self.assertRaisesRegex(ConflictError, "no factor-supported activity"):
            self.service.create_scenario(self.users["demo.analyst"], {
                "product_id": product["id"], "name": "Out of period", "indicator_ids": [indicator["id"]],
            })

    def test_product_creation_records_creator_and_change_history(self):
        product = self.create_product()
        self.assertEqual(product["sku"], "CP-A")
        self.assertEqual(product["created_by"], self.users["demo.analyst"]["id"])
        event = self.db.execute("SELECT * FROM change_log WHERE entity_type='product'").fetchone()
        self.assertEqual(event["action"], "product.created")
        self.assertNotIn("password", event["detail_json"].lower())

    def test_organization_and_facility_registration_are_scoped(self):
        manager = self.users["demo.manager"]
        organization = self.service.create_organization(manager, {"name": "Second Circular Group", "country_code": "BR"})
        facility = self.service.create_facility(manager, {
            "organization_id": organization["id"], "name": "Recovery Center", "region": "São Paulo",
        })
        self.assertEqual(facility["organization_id"], organization["id"])
        self.assertEqual(facility["region"], "São Paulo")
        with self.assertRaises(NotFoundError):
            self.service.create_facility(manager, {"organization_id": 9999, "name": "Orphan", "region": "Nowhere"})
        with self.assertRaises(AuthorizationError):
            self.service.create_organization(self.users["demo.analyst"], {"name": "No permission", "country_code": "GB"})

    def test_product_sku_is_unique_per_organization(self):
        self.create_product("DUP")
        with self.assertRaises(Exception):
            self.create_product("DUP")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM products").fetchone()[0], 1)

    def test_material_association_preserves_declaration_and_supplier_link(self):
        product = self.create_product()
        link = self.add_material(product["id"])
        self.assertEqual(link["material_name"], self.material["name"])
        self.assertEqual(link["supplier_name"], self.supplier["name"])
        self.assertEqual(link["declaration_status"], "declared")
        declaration = self.db.execute("SELECT * FROM origin_declarations").fetchone()
        self.assertEqual(declaration["origin_country"], "GB")
        self.assertEqual(declaration["status"], "declared")

    def test_material_unit_and_supplier_organization_are_checked(self):
        product = self.create_product()
        with self.assertRaises(ConflictError):
            self.add_material(product["id"], unit="tonne")
        with self.assertRaises(NotFoundError):
            self.add_material(product["id"], supplier_id=99999)
        with self.assertRaises(NotFoundError):
            self.add_material(product["id"], supplier_id=99999, unit=self.material["base_unit"])
        other = self.db.execute("INSERT INTO organizations(name,country_code,created_at) VALUES('Other synthetic org','BR','2026-01-01T00:00:00Z')").lastrowid
        different_supplier = self.db.execute("INSERT INTO suppliers(organization_id,name,country_code,created_at) VALUES(?,?,?,?)",
                                              (other, "Unrelated supplier", "BR", "2026-01-01T00:00:00Z")).lastrowid
        with self.assertRaises(ConflictError):
            self.add_material(product["id"], supplier_id=different_supplier)

    def test_demo_markers_are_strict_booleans(self):
        with self.assertRaises(ValidationError):
            self.service.create_material(self.users["demo.manager"], {
                "name": "Ambiguous sample", "material_category": "metal", "base_unit": "kg",
                "demonstration_data": "false",
            })
        material = self.service.create_material(self.users["demo.manager"], {
            "name": "Real intake label", "material_category": "metal", "base_unit": "kg",
            "demonstration_data": False,
        })
        self.assertEqual(material["demonstration_data"], 0)

    def test_measured_indicator_requires_independent_non_demo_approval(self):
        product = self.create_product()
        evidence = self.service.create_evidence(self.users["demo.analyst"], {
            "title": "Synthetic evidence test attachment", "evidence_type": "utility-bill",
            "reference": "docs/utility-bill.pdf", "notes": "Test document reference only",
        })
        self_submitter_as_reviewer = {**self.users["demo.analyst"], "role": "reviewer"}
        with self.assertRaises(ConflictError):
            self.service.review_evidence(self_submitter_as_reviewer, evidence["id"], {
                "decision": "approved", "review_note": "self review is forbidden",
            })
        with self.assertRaises(ConflictError):
            self.service.create_indicator(self.users["demo.analyst"], {
                "organization_id": self.organization["id"], "product_id": product["id"],
                "category": "energy", "metric": "Gas", "value": 1, "unit": "kWh",
                "period_start": "2026-01-01", "period_end": "2026-01-01", "origin": "bill",
                "method": "meter", "factor_id": self.factor["id"], "factor_version": "2026",
                "quality": "measured", "evidence_id": evidence["id"],
            })
        decision = self.service.review_evidence(self.users["demo.reviewer"], evidence["id"], {
            "decision": "approved", "review_note": "Reference identity and scope confirmed for this test.",
        })
        self.assertEqual(decision["status"], "approved")
        measured = self.service.create_indicator(self.users["demo.analyst"], {
            "organization_id": self.organization["id"], "product_id": product["id"],
            "category": "energy", "metric": "Gas", "value": 1, "unit": "kWh",
            "period_start": "2026-01-01", "period_end": "2026-01-01", "origin": "bill reference",
            "method": "metered gross CV quantity", "factor_id": self.factor["id"], "factor_version": "2026",
            "quality": "measured", "evidence_id": evidence["id"],
        })
        self.assertEqual(measured["quality"], "measured")
        self.assertEqual(measured["evidence_id"], evidence["id"])

    def test_synthetic_evidence_cannot_turn_a_demo_into_a_measurement(self):
        product = self.create_product()
        demo_evidence = self.db.execute("SELECT * FROM evidence WHERE evidence_type='synthetic-demo'").fetchone()
        self.service.review_evidence(self.users["demo.reviewer"], demo_evidence["id"], {
            "decision": "approved", "review_note": "Approved only for UI workflow demonstration.",
        })
        with self.assertRaises(ConflictError):
            self.create_energy_indicator(product["id"], quality="measured", evidence_id=demo_evidence["id"])

    def test_factor_version_and_units_are_pinned_to_indicator(self):
        product = self.create_product()
        with self.assertRaises(ConflictError):
            self.create_energy_indicator(product["id"], factor_version="2024")
        with self.assertRaises(ConflictError):
            self.create_energy_indicator(product["id"], unit="litre")
        with self.assertRaises(ValidationError):
            self.create_energy_indicator(product["id"], period_end="2025-12-31")

    def test_scenario_is_simulated_with_math_provenance_and_missing_stages(self):
        product = self.create_product()
        self.add_material(product["id"])
        indicator = self.create_energy_indicator(product["id"])
        scenario = self.service.create_scenario(self.users["demo.analyst"], {
            "product_id": product["id"], "name": "50 kWh sample scenario", "indicator_ids": [indicator["id"]],
        })
        self.assertEqual(scenario["status"], "incomplete")
        self.assertEqual(scenario["total_kg_co2e"], 50 * 0.18231)
        self.assertEqual(scenario["items"][0]["quality"], "simulated")
        trace = scenario["items"][0]["provenance"]
        self.assertEqual(trace["factor_version"], "2026")
        self.assertIn("Department for Energy Security", trace["factor_source_title"])
        self.assertEqual(trace["period"], ["2026-01-01", "2026-01-31"])
        self.assertTrue(any(gap["item"] == "transport" for gap in scenario["missing_data"]))
        self.assertIn("treated as zero", scenario["uncertainty_note"].lower())
        self.assertEqual(scenario["data_completeness"], 0.2)

    def test_scenario_rejects_mixed_reporting_periods(self):
        product = self.create_product()
        first = self.create_energy_indicator(product["id"], metric="Heating gas")
        second = self.create_energy_indicator(product["id"], metric="Process gas", period_start="2026-02-01", period_end="2026-02-28")
        with self.assertRaises(ConflictError):
            self.service.create_scenario(self.users["demo.analyst"], {
                "product_id": product["id"], "name": "Mixed period request",
                "indicator_ids": [first["id"], second["id"]],
            })

    def test_scenario_without_supported_activity_is_rejected(self):
        product = self.create_product()
        with self.assertRaises(ValidationError):
            self.service.create_scenario(self.users["demo.analyst"], {
                "product_id": product["id"], "name": "No inputs", "indicator_ids": [],
            })

    def test_product_report_exposes_gaps_and_change_history(self):
        product = self.create_product()
        self.add_material(product["id"])
        report = self.service.product_report(product["id"])
        self.assertEqual(report["product"]["id"], product["id"])
        self.assertEqual(report["materials"][0]["declaration_status"], "declared")
        self.assertIn("transport activity and factor", report["missing_data"])
        self.assertTrue(report["history"])
        self.assertIn("Estimated", report["quality_policy"])

    def test_product_report_history_collects_related_activity_events(self):
        product = self.create_product()
        self.add_material(product["id"])
        indicator = self.create_energy_indicator(product["id"])
        self.service.create_scenario(self.users["demo.analyst"], {
            "product_id": product["id"], "name": "History trace", "indicator_ids": [indicator["id"]],
        })
        actions = {entry["action"] for entry in self.service.product_report(product["id"])["history"]}
        self.assertTrue({"product.created", "product.material_added", "indicator.created", "scenario.calculated"}.issubset(actions))

    def test_role_permissions_are_enforced_below_the_http_layer(self):
        viewer = self.users["demo.viewer"]
        with self.assertRaises(AuthorizationError):
            self.service.create_product(viewer, {"organization_id": self.organization["id"], "name": "X", "sku": "X"})
        with self.assertRaises(AuthorizationError):
            self.service.create_material(self.users["demo.analyst"], {"name": "No", "material_category": "metal", "base_unit": "kg"})
        self.assertEqual(self.service.bootstrap(viewer)["user"]["role"], "viewer")

    def test_goals_and_certifications_keep_scope_and_status(self):
        product = self.create_product()
        goal = self.service.create_goal(self.users["demo.manager"], {
            "organization_id": self.organization["id"], "product_id": product["id"],
            "metric": "Manufacturing gas", "baseline_value": 100, "target_value": 75,
            "unit": "kWh", "baseline_period": "2026", "target_date": "2027-12-31",
            "method": "Reduce measured energy per product unit after review",
        })
        cert = self.service.create_certification(self.users["demo.analyst"], {
            "product_id": product["id"], "name": "Example Circularity Certificate",
            "issuer": "Synthetic Issuer", "scope": "Example scope only", "expires_on": "2027-01-01",
        })
        self.assertEqual(goal["target_value"], 75)
        self.assertEqual(cert["status"], "pending")
        self.assertIn(goal["metric"], [item["metric"] for item in self.service.product_report(product["id"])["goals"]])

    def test_reviewed_certificate_transitions_from_pending_to_valid(self):
        product = self.create_product()
        evidence = self.service.create_evidence(self.users["demo.analyst"], {
            "title": "Certificate scan reference", "evidence_type": "certificate",
            "reference": "docs/certificate.pdf", "notes": "Synthetic test reference",
        })
        certification = self.service.create_certification(self.users["demo.analyst"], {
            "product_id": product["id"], "name": "Circularity certificate",
            "issuer": "Example independent issuer", "scope": "Product batch 1",
            "issued_on": "2026-01-01", "expires_on": "2027-01-01", "evidence_id": evidence["id"],
        })
        self.assertEqual(certification["status"], "pending")
        self.service.review_evidence(self.users["demo.reviewer"], evidence["id"], {
            "decision": "approved", "review_note": "Issuer, scope, and validity dates cross-checked.",
        })
        refreshed = self.db.execute("SELECT * FROM certifications WHERE id=?", (certification["id"],)).fetchone()
        self.assertEqual(refreshed["status"], "valid")


if __name__ == "__main__":
    unittest.main()
