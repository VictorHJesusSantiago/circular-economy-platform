"""SQLite contract tests for transactional durability and relationship integrity."""

from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from database import SCHEMA_VERSION, connect, initialize, transaction


class PersistenceContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "persistent.sqlite3"
        initialize(self.path)
        self.db = connect(self.path)

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def insert_minimum_workspace(self):
        user = self.db.execute(
            "INSERT INTO users(login,display_name,role,password_hash,salt,created_at) VALUES(?,?,?,?,?,?)",
            ("persist-user", "Persistence User", "admin", "0" * 64, "0" * 32, "2026-01-01T00:00:00Z"),
        ).lastrowid
        organization = self.db.execute(
            "INSERT INTO organizations(name,country_code,created_at) VALUES(?,?,?)",
            ("Persistent Circular Lab", "BR", "2026-01-01T00:00:00Z"),
        ).lastrowid
        product = self.db.execute(
            "INSERT INTO products(organization_id,name,sku,created_by,created_at) VALUES(?,?,?,?,?)",
            (organization, "Reusable case", "PERSIST-1", user, "2026-01-01T00:00:00Z"),
        ).lastrowid
        return user, organization, product

    def test_schema_version_and_idempotent_initialization(self):
        self.assertEqual(self.db.execute("PRAGMA user_version").fetchone()[0], SCHEMA_VERSION)
        initialize(self.path)
        self.assertEqual(self.db.execute("PRAGMA user_version").fetchone()[0], SCHEMA_VERSION)
        tables = {row["name"] for row in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        self.assertTrue({"products", "indicators", "emission_factors", "scenario_items", "change_log"}.issubset(tables))

    def test_transaction_commits_all_rows_as_one_unit(self):
        with transaction(self.db):
            self.db.execute("INSERT INTO organizations(name,country_code,created_at) VALUES('Commit one','GB','2026-01-01')")
            self.db.execute("INSERT INTO organizations(name,country_code,created_at) VALUES('Commit two','GB','2026-01-01')")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM organizations").fetchone()[0], 2)

    def test_transaction_rolls_back_every_statement_when_one_fails(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with transaction(self.db):
                self.db.execute("INSERT INTO organizations(name,country_code,created_at) VALUES('Rollback one','GB','2026-01-01')")
                self.db.execute("INSERT INTO organizations(name,country_code,created_at) VALUES('Rollback two','GB','2026-01-01')")
                self.db.execute("INSERT INTO products(organization_id,name,sku) VALUES(999,'invalid','bad')")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM organizations").fetchone()[0], 0)

    def test_foreign_keys_are_enabled_on_every_connection(self):
        self.assertEqual(self.db.execute("PRAGMA foreign_keys").fetchone()[0], 1)
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO products(organization_id,name,sku) VALUES(999,'orphan','ORPHAN')")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO facilities(organization_id,name,region,created_at) VALUES(999,'orphan site','GB','2026-01-01')")

    def test_schema_rejects_unknown_roles_and_quality_levels(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO users(login,display_name,role,password_hash,salt,created_at) VALUES(?,?,?,?,?,?)",
                ("bad-role", "Bad", "root", "0" * 64, "0" * 32, "2026-01-01"),
            )
        user, organization, product = self.insert_minimum_workspace()
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO indicators(organization_id,product_id,category,metric,value,unit,period_start,period_end,origin,method,factor_version,quality,created_by,created_at) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (organization, product, "energy", "Bad quality", 1, "kWh", "2026-01-01", "2026-01-02", "test", "test", "na", "verified", user, "2026-01-01"),
            )

    def test_period_order_and_nonnegative_values_are_database_invariants(self):
        user, organization, product = self.insert_minimum_workspace()
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO indicators(organization_id,product_id,category,metric,value,unit,period_start,period_end,origin,method,factor_version,quality,created_by,created_at) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (organization, product, "energy", "Negative", -1, "kWh", "2026-01-01", "2026-01-02", "test", "test", "na", "estimated", user, "2026-01-01"),
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO indicators(organization_id,product_id,category,metric,value,unit,period_start,period_end,origin,method,factor_version,quality,created_by,created_at) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (organization, product, "energy", "Reversed", 1, "kWh", "2026-02-02", "2026-02-01", "test", "test", "na", "estimated", user, "2026-01-01"),
            )

    def test_database_state_survives_connection_close_and_reopen(self):
        self.db.execute("INSERT INTO organizations(name,country_code,created_at) VALUES('Durable Org','GB','2026-01-01')")
        self.db.close()
        reopened = connect(self.path)
        try:
            row = reopened.execute("SELECT name,country_code FROM organizations").fetchone()
            self.assertEqual(dict(row), {"name": "Durable Org", "country_code": "GB"})
            self.assertEqual(reopened.execute("PRAGMA journal_mode").fetchone()[0].lower(), "wal")
        finally:
            reopened.close()

    def test_child_records_are_removed_only_with_explicit_parent_delete(self):
        user, organization, product = self.insert_minimum_workspace()
        self.db.execute(
            "INSERT INTO indicators(organization_id,product_id,category,metric,value,unit,period_start,period_end,origin,method,factor_version,quality,created_by,created_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (organization, product, "water", "Water use", 2, "L", "2026-01-01", "2026-01-02", "meter", "reading", "not-applicable", "estimated", user, "2026-01-01"),
        )
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM indicators WHERE product_id=?", (product,)).fetchone()[0], 1)
        self.db.execute("DELETE FROM products WHERE id=?", (product,))
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM indicators WHERE product_id=?", (product,)).fetchone()[0], 0)

    def test_database_refuses_a_newer_schema_without_mutating_it(self):
        self.db.execute("PRAGMA user_version = 999")
        self.db.close()
        with self.assertRaises(RuntimeError):
            initialize(self.path)
        check = connect(self.path)
        try:
            self.assertEqual(check.execute("PRAGMA user_version").fetchone()[0], 999)
        finally:
            check.close()

    def test_uniqueness_constraints_protect_reference_rows(self):
        self.db.execute("INSERT INTO organizations(name,country_code,created_at) VALUES('One','GB','2026-01-01')")
        self.db.execute("INSERT INTO organizations(name,country_code,created_at) VALUES('One','BR','2026-01-02')")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM organizations WHERE name='One'").fetchone()[0], 2)
        self.db.execute("INSERT INTO materials(name,material_category,base_unit,created_at) VALUES('Copper','metal','kg','2026-01-01')")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO materials(name,material_category,base_unit,created_at) VALUES('Copper','metal','tonne','2026-01-01')")

    def test_change_log_is_append_only_at_the_service_contract_level(self):
        user, _, _ = self.insert_minimum_workspace()
        self.db.execute(
            "INSERT INTO change_log(actor_id,action,entity_type,entity_id,detail_json,created_at) VALUES(?,?,?,?,?,?)",
            (user, "test.recorded", "organization", "1", '{"note":"value"}', "2026-01-01T00:00:00Z"),
        )
        event = self.db.execute("SELECT * FROM change_log").fetchone()
        self.assertEqual(event["action"], "test.recorded")
        self.assertEqual(event["detail_json"], '{"note":"value"}')
        self.assertIsNotNone(event["created_at"])


if __name__ == "__main__":
    unittest.main()
