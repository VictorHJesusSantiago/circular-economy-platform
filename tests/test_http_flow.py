"""End-to-end loopback HTTP tests for the demonstrable product-to-report flow."""

from __future__ import annotations

import http.client
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path
from contextlib import closing
from unittest.mock import patch

import auth
from app import CircularHandler, LocalServer, validate_bind_host
from database import connect, initialize
from seed import seed_demo_data


class LocalApiFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.iterations = patch.object(auth, "PASSWORD_ITERATIONS", 900)
        cls.iterations.start()

    @classmethod
    def tearDownClass(cls):
        cls.iterations.stop()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp.name) / "http.sqlite3"
        initialize(self.db_path)
        with closing(connect(self.db_path)) as connection:
            seed_demo_data(connection)
        self.previous_db = os.environ.get("CIRCULAR_ECONOMY_DB")
        os.environ["CIRCULAR_ECONOMY_DB"] = str(self.db_path)
        self.server = LocalServer(("127.0.0.1", 0), CircularHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.host, self.port = self.server.server_address
        self.cookie = ""
        self.csrf = ""

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        if self.previous_db is None:
            os.environ.pop("CIRCULAR_ECONOMY_DB", None)
        else:
            os.environ["CIRCULAR_ECONOMY_DB"] = self.previous_db
        self.temp.cleanup()

    def call(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection(self.host, self.port, timeout=5)
        request_headers = {"Host": f"127.0.0.1:{self.port}"}
        if body is not None:
            request_headers["Content-Type"] = "application/json"
        if self.cookie:
            request_headers["Cookie"] = self.cookie
        if method not in {"GET", "HEAD"} and self.csrf:
            request_headers["X-CSRF-Token"] = self.csrf
        if headers:
            request_headers.update(headers)
        payload = json.dumps(body).encode("utf-8") if body is not None else None
        connection.request(method, path, payload, request_headers)
        response = connection.getresponse()
        data = response.read()
        response_headers = dict(response.getheaders())
        status = response.status
        connection.close()
        content_type = response_headers.get("Content-Type", "")
        decoded = json.loads(data.decode("utf-8")) if "application/json" in content_type else data
        return status, response_headers, decoded

    def login(self, login="demo.analyst", password="AnalystDemo!2026"):
        status, headers, payload = self.call("POST", "/api/login", {"login": login, "password": password})
        self.assertEqual(status, 200)
        self.cookie = headers["Set-Cookie"].split(";", 1)[0]
        self.csrf = payload["csrf_token"]
        return payload["user"]

    def rotate_csrf(self):
        status, _, payload = self.call("GET", "/api/session")
        self.assertEqual(status, 200)
        self.csrf = payload["csrf_token"]
        return payload["user"]

    def test_server_rejects_non_loopback_bind_names(self):
        for host in ("127.0.0.1", "localhost", "::1"):
            self.assertEqual(validate_bind_host(host), host)
        for host in ("0.0.0.0", "192.0.2.1", "example.com", ""):
            with self.subTest(host=host), self.assertRaises(ValueError):
                validate_bind_host(host)

    def test_health_check_is_local_and_does_not_expose_workspace_data(self):
        status, headers, payload = self.call("GET", "/healthz")
        self.assertEqual(status, 200)
        self.assertEqual(payload["status"], "ok")
        self.assertIn("X-Content-Type-Options", headers)
        self.assertNotIn("products", payload)
        status, _, denied = self.call("GET", "/healthz", headers={"Host": "evil.example"})
        self.assertEqual(status, 403)
        self.assertIn("loopback", denied["error"])

    def test_static_interface_is_served_with_security_headers(self):
        status, headers, html = self.call("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers["Content-Type"])
        self.assertIn(b"Circular Economy Platform", html)
        self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
        status, _, missing = self.call("GET", "/static/../../app.py")
        self.assertEqual(status, 404)
        self.assertIn("not found", missing["error"])

    def test_unauthenticated_api_reads_and_writes_fail_closed(self):
        status, _, body = self.call("GET", "/api/bootstrap")
        self.assertEqual(status, 401)
        self.assertIn("authentication", body["error"])
        status, _, body = self.call("POST", "/api/products", {"name": "No", "sku": "NO"})
        self.assertEqual(status, 401)

    def test_login_rejects_bad_credentials_and_then_opens_session(self):
        status, _, failure = self.call("POST", "/api/login", {"login": "demo.analyst", "password": "incorrect password"})
        self.assertEqual(status, 401)
        self.assertEqual(failure["error"], "invalid login or password")
        user = self.login()
        self.assertEqual(user["role"], "analyst")
        resumed = self.rotate_csrf()
        self.assertEqual(resumed["login"], "demo.analyst")

    def test_login_rejects_non_json_and_oversized_requests(self):
        status, _, wrong_type = self.call("POST", "/api/login", {"login": "x"}, {"Content-Type": "text/plain"})
        self.assertEqual(status, 400)
        self.assertIn("Content-Type", wrong_type["error"])
        status, _, too_big = self.call("POST", "/api/login", {"login": "x"}, {"Content-Length": "1000001"})
        self.assertEqual(status, 400)
        self.assertIn("request body", too_big["error"])

    def test_cross_origin_mutations_and_stale_csrf_are_rejected(self):
        self.login()
        first_token = self.csrf
        self.rotate_csrf()
        status, _, stale = self.call("POST", "/api/logout", {}, {"X-CSRF-Token": first_token})
        self.assertEqual(status, 403)
        self.assertIn("CSRF", stale["error"])
        status, _, cross_origin = self.call("POST", "/api/logout", {}, {"Origin": "https://evil.example"})
        self.assertEqual(status, 403)
        self.assertIn("same-origin", cross_origin["error"])

    def test_end_to_end_product_factor_scenario_and_report_exports(self):
        self.login()
        user = self.rotate_csrf()
        status, _, bootstrap = self.call("GET", "/api/bootstrap")
        self.assertEqual(status, 200)
        organization = bootstrap["organizations"][0]
        factor = bootstrap["factors"][0]
        status, _, product = self.call("POST", "/api/products", {
            "organization_id": organization["id"], "name": "Demo returnable case", "sku": "CASE-100",
            "description": "Synthetic item created in the browser flow", "lifecycle_boundary": "partial",
        })
        self.assertEqual(status, 201)
        self.assertEqual(product["created_by"], user["id"])
        material = bootstrap["materials"][0]
        supplier = bootstrap["suppliers"][0]
        status, _, linked = self.call("POST", f"/api/products/{product['id']}/materials", {
            "material_id": material["id"], "supplier_id": supplier["id"], "quantity": 2,
            "unit": material["base_unit"], "origin_country": "GB",
        })
        self.assertEqual(status, 201)
        self.assertEqual(linked["declaration_status"], "declared")
        status, _, indicator = self.call("POST", "/api/indicators", {
            "organization_id": organization["id"], "product_id": product["id"],
            "category": "energy", "metric": "Gross CV gas", "value": 100,
            "unit": "kWh", "period_start": "2026-05-01", "period_end": "2026-05-31",
            "origin": "Synthetic demonstration entry", "method": "Activity data times source factor",
            "factor_id": factor["id"], "factor_version": factor["version"],
            "quality": "estimated", "uncertainty_note": "Not quantified",
        })
        self.assertEqual(status, 201)
        self.assertEqual(indicator["quality"], "estimated")
        status, _, scenario = self.call("POST", f"/api/products/{product['id']}/scenarios", {
            "name": "Demo May process run", "indicator_ids": [indicator["id"]],
        })
        self.assertEqual(status, 201)
        self.assertEqual(scenario["status"], "incomplete")
        self.assertEqual(scenario["total_kg_co2e"], 100 * 0.18231)
        self.assertEqual(scenario["items"][0]["quality"], "simulated")
        self.assertTrue(any(gap["item"] == "transport" for gap in scenario["missing_data"]))
        status, headers, product_json = self.call("GET", f"/api/reports/product-{product['id']}?format=json")
        self.assertEqual(status, 200)
        self.assertIn("attachment", headers["Content-Disposition"])
        self.assertEqual(product_json["product"]["sku"], "CASE-100")
        self.assertIn("transport activity and factor", product_json["missing_data"])
        self.assertEqual(product_json["material_balance"]["lines"][0]["quantity"], 2)
        self.assertEqual(product_json["indicator_quality"]["quality_counts"]["estimated"], 1)
        status, _, balance = self.call("GET", f"/api/products/{product['id']}/material-balance")
        self.assertEqual(status, 200)
        self.assertEqual(balance["quality"], "declared")
        status, _, quality = self.call("GET", f"/api/products/{product['id']}/indicator-quality?period_start=2026-05-01&period_end=2026-06-30")
        self.assertEqual(status, 200)
        energy = next(item for item in quality["categories"] if item["category"] == "energy")
        self.assertEqual(energy["uncovered_periods"], [{"start": "2026-06-01", "end": "2026-06-30"}])
        status, _, _ = self.call("GET", f"/api/products/{product['id']}/indicator-quality?period_start=2026-05-01")
        self.assertEqual(status, 400)
        status, _, comparison = self.call("GET", f"/api/scenario-comparison?baseline={scenario['id']}&alternative={scenario['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(comparison["delta"], 0)
        self.assertEqual(comparison["quality"], "simulated")
        status, _, _ = self.call("GET", "/api/scenario-comparison?baseline=1&alternative=0")
        self.assertEqual(status, 400)
        status, _, csv_data = self.call("GET", f"/api/reports/scenario-{scenario['id']}?format=csv")
        self.assertEqual(status, 200)
        csv_text = csv_data.decode("utf-8-sig")
        self.assertIn("uk-natural-gas-gross-cv", csv_text)
        self.assertIn("simulated", csv_text)
        self.assertIn("transport:", csv_text)

    def test_measured_value_needs_reviewed_evidence_and_reviewer_cannot_capture(self):
        self.login()
        bootstrap = self.call("GET", "/api/bootstrap")[2]
        product = self.call("POST", "/api/products", {
            "organization_id": bootstrap["organizations"][0]["id"], "name": "Evidence test", "sku": "EVD-01",
        })[2]
        factor = bootstrap["factors"][0]
        missing_evidence = {
            "organization_id": bootstrap["organizations"][0]["id"], "product_id": product["id"],
            "category": "energy", "metric": "Gas", "value": 10, "unit": "kWh",
            "period_start": "2026-02-01", "period_end": "2026-02-28", "origin": "utility reference",
            "method": "meter reading", "factor_id": factor["id"], "factor_version": factor["version"],
            "quality": "measured",
        }
        status, _, response = self.call("POST", "/api/indicators", missing_evidence)
        self.assertEqual(status, 409)
        self.assertIn("approved evidence", response["error"])

        self.call("POST", "/api/logout", {})
        self.cookie = ""
        reviewer = self.login("demo.reviewer", "ReviewerDemo!2026")
        self.assertEqual(reviewer["role"], "reviewer")
        status, _, forbidden = self.call("POST", "/api/products", {
            "organization_id": bootstrap["organizations"][0]["id"], "name": "Forbidden", "sku": "NOPE",
        })
        self.assertEqual(status, 403)
        self.assertIn("capture", forbidden["error"])


if __name__ == "__main__":
    unittest.main()
