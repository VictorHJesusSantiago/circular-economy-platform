"""Transactional application services for records, reviews, scenarios, and audit."""

from __future__ import annotations

import json
import math
import sqlite3
from datetime import date
from typing import Any, Iterable

from auth import timestamp
from database import transaction
from domain import (
    ConflictError,
    NotFoundError,
    ValidationError,
    boolean_value,
    country_code,
    enum_value,
    enforce_role,
    identifier,
    iso_date,
    optional_text,
    positive_number,
    require_approved_evidence,
    require_text,
    validate_indicator_payload,
)


def as_dicts(rows: Iterable[sqlite3.Row]) -> list[dict[str, Any]]:
    """Convert database results into JSON-ready values."""
    return [dict(row) for row in rows]


def parse_json(value: str, fallback: Any) -> Any:
    """Decode stored JSON defensively so one damaged record cannot break a report."""
    try:
        return json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return fallback


class CircularEconomyService:
    """Business operations backed by one request-scoped SQLite connection."""

    def __init__(self, connection: sqlite3.Connection):
        self.connection = connection

    def audit(self, actor_id: int | None, action: str, entity_type: str,
              entity_id: int | str, detail: dict[str, Any] | None = None) -> None:
        """Record a change without logging passwords, tokens, or evidence contents."""
        self.connection.execute(
            "INSERT INTO change_log(actor_id,action,entity_type,entity_id,detail_json,created_at) VALUES(?,?,?,?,?,?)",
            (actor_id, action, entity_type, str(entity_id), json.dumps(detail or {}, sort_keys=True), timestamp()),
        )

    def _row(self, table: str, record_id: int) -> sqlite3.Row:
        allowed = {"products", "evidence", "emission_factors", "indicators", "scenarios", "suppliers", "materials"}
        if table not in allowed:
            raise ValueError("unsupported table lookup")
        row = self.connection.execute(f"SELECT * FROM {table} WHERE id=?", (record_id,)).fetchone()
        if row is None:
            raise NotFoundError(f"{table[:-1]} not found")
        return row

    def bootstrap(self, user: dict[str, Any]) -> dict[str, Any]:
        """Return the small local workspace payload used by the dashboard."""
        enforce_role(user["role"], "read")
        resources = {
            "organizations": "SELECT * FROM organizations ORDER BY name",
            "facilities": "SELECT * FROM facilities ORDER BY name",
            "suppliers": "SELECT * FROM suppliers ORDER BY name",
            "materials": "SELECT * FROM materials ORDER BY name",
            "products": "SELECT * FROM products ORDER BY id DESC",
            "factors": "SELECT * FROM emission_factors ORDER BY category,factor_key,version DESC",
            "indicators": "SELECT * FROM indicators ORDER BY id DESC LIMIT 100",
            "evidence": "SELECT e.*,u.display_name AS submitter FROM evidence e JOIN users u ON u.id=e.submitted_by ORDER BY e.id DESC",
            "certifications": "SELECT * FROM certifications ORDER BY id DESC",
            "goals": "SELECT * FROM goals ORDER BY id DESC",
            "scenarios": "SELECT * FROM scenarios ORDER BY id DESC",
            "history": "SELECT c.*,u.display_name AS actor_name FROM change_log c LEFT JOIN users u ON u.id=c.actor_id ORDER BY c.id DESC LIMIT 40",
        }
        result = {name: as_dicts(self.connection.execute(query).fetchall()) for name, query in resources.items()}
        result["user"] = {key: user[key] for key in ("id", "login", "name", "role")}
        result["counts"] = {
            "products": len(result["products"]),
            "pending_evidence": sum(item["status"] == "pending" for item in result["evidence"]),
            "incomplete_scenarios": sum(item["status"] == "incomplete" for item in result["scenarios"]),
        }
        return result

    def organizations(self) -> list[dict[str, Any]]:
        return as_dicts(self.connection.execute("SELECT * FROM organizations ORDER BY name").fetchall())

    def create_organization(self, actor: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        """Register an organization without implying that its environmental data is verified."""
        enforce_role(actor["role"], "manage")
        name = require_text(payload.get("name"), "name", 180)
        nation = country_code(payload.get("country_code"))
        with transaction(self.connection):
            cursor = self.connection.execute(
                "INSERT INTO organizations(name,country_code,created_at) VALUES(?,?,?)",
                (name, nation, timestamp()),
            )
            record_id = int(cursor.lastrowid)
            self.audit(actor["id"], "organization.created", "organization", record_id,
                       {"name": name, "country_code": nation})
        return dict(self.connection.execute("SELECT * FROM organizations WHERE id=?", (record_id,)).fetchone())

    def create_facility(self, actor: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        """Register a facility within its owning organization for scoped indicators."""
        enforce_role(actor["role"], "manage")
        organization_id = int(payload.get("organization_id", 0))
        if not self.connection.execute("SELECT 1 FROM organizations WHERE id=?", (organization_id,)).fetchone():
            raise NotFoundError("organization not found")
        name = require_text(payload.get("name"), "name", 160)
        region = require_text(payload.get("region"), "region", 100)
        with transaction(self.connection):
            cursor = self.connection.execute(
                "INSERT INTO facilities(organization_id,name,region,created_at) VALUES(?,?,?,?)",
                (organization_id, name, region, timestamp()),
            )
            record_id = int(cursor.lastrowid)
            self.audit(actor["id"], "facility.created", "facility", record_id,
                       {"organization_id": organization_id, "name": name})
        return dict(self.connection.execute("SELECT * FROM facilities WHERE id=?", (record_id,)).fetchone())

    def create_supplier(self, actor: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        enforce_role(actor["role"], "manage")
        organization_id = int(payload.get("organization_id", 0))
        if not self.connection.execute("SELECT 1 FROM organizations WHERE id=?", (organization_id,)).fetchone():
            raise NotFoundError("organization not found")
        name = require_text(payload.get("name"), "name", 160)
        nation = country_code(payload.get("country_code"))
        with transaction(self.connection):
            cursor = self.connection.execute(
                "INSERT INTO suppliers(organization_id,name,country_code,demonstration_data,created_at) VALUES(?,?,?,?,?)",
                (organization_id, name, nation, int(boolean_value(payload.get("demonstration_data"), "demonstration_data")), timestamp()),
            )
            record_id = cursor.lastrowid
            self.audit(actor["id"], "supplier.created", "supplier", record_id, {"name": name})
        return self._row("suppliers", int(record_id)) and dict(self._row("suppliers", int(record_id)))

    def create_material(self, actor: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        enforce_role(actor["role"], "manage")
        name = require_text(payload.get("name"), "name", 160)
        category = require_text(payload.get("material_category"), "material_category", 80)
        unit = require_text(payload.get("base_unit"), "base_unit", 40)
        share_raw = payload.get("recycled_content_percent")
        share = None if share_raw in (None, "") else positive_number(share_raw, "recycled_content_percent", allow_zero=True)
        if share is not None and share > 100:
            raise ValidationError("recycled_content_percent must not exceed 100")
        demonstration_data = boolean_value(payload.get("demonstration_data"), "demonstration_data")
        with transaction(self.connection):
            cursor = self.connection.execute(
                "INSERT INTO materials(name,material_category,base_unit,recycled_content_percent,demonstration_data,created_at) VALUES(?,?,?,?,?,?)",
                (name, category, unit, share, int(demonstration_data), timestamp()),
            )
            record_id = cursor.lastrowid
            self.audit(actor["id"], "material.created", "material", record_id, {"name": name})
        return dict(self.connection.execute("SELECT * FROM materials WHERE id=?", (record_id,)).fetchone())

    def create_product(self, actor: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        enforce_role(actor["role"], "capture")
        organization_id = int(payload.get("organization_id", 0))
        if not self.connection.execute("SELECT 1 FROM organizations WHERE id=?", (organization_id,)).fetchone():
            raise NotFoundError("organization not found")
        name = require_text(payload.get("name"), "name", 160)
        sku = require_text(payload.get("sku"), "sku", 80)
        description = optional_text(payload.get("description"), "description", 1200)
        boundary = enum_value(payload.get("lifecycle_boundary", "partial"),
                              {"cradle-to-gate", "cradle-to-grave", "partial"}, "lifecycle_boundary")
        with transaction(self.connection):
            cursor = self.connection.execute(
                "INSERT INTO products(organization_id,name,sku,description,lifecycle_boundary,created_by,created_at) VALUES(?,?,?,?,?,?,?)",
                (organization_id, name, sku, description, boundary, actor["id"], timestamp()),
            )
            record_id = cursor.lastrowid
            self.audit(actor["id"], "product.created", "product", record_id,
                       {"name": name, "sku": sku, "lifecycle_boundary": boundary})
        return dict(self._row("products", int(record_id)))

    def add_product_material(self, actor: dict[str, Any], product_id: int,
                             payload: dict[str, Any]) -> dict[str, Any]:
        enforce_role(actor["role"], "capture")
        product = self._row("products", product_id)
        material_id = int(payload.get("material_id", 0))
        supplier_id = int(payload.get("supplier_id", 0))
        material = self._row("materials", material_id)
        supplier = self._row("suppliers", supplier_id)
        if supplier["organization_id"] != product["organization_id"]:
            raise ConflictError("supplier must belong to the product organization")
        quantity = positive_number(payload.get("quantity"), "quantity")
        unit = require_text(payload.get("unit"), "unit", 40)
        if unit != material["base_unit"]:
            raise ConflictError(f"material unit must match its registered base unit ({material['base_unit']})")
        evidence_id = payload.get("evidence_id")
        declaration_id = None
        with transaction(self.connection):
            if evidence_id not in (None, ""):
                evidence = self._row("evidence", int(evidence_id))
            cursor = self.connection.execute(
                "INSERT INTO origin_declarations(product_id,supplier_id,material_id,origin_country,declared_on,status,evidence_id,created_by,created_at) VALUES(?,?,?,?,?,'declared',?,?,?)",
                (product_id, supplier_id, material_id, country_code(payload.get("origin_country"), "origin_country"),
                 timestamp()[:10], int(evidence_id) if evidence_id not in (None, "") else None, actor["id"], timestamp()),
            )
            declaration_id = cursor.lastrowid
            relation = self.connection.execute(
                "INSERT INTO product_materials(product_id,material_id,supplier_id,quantity,unit,declaration_id,created_at) VALUES(?,?,?,?,?,?,?)",
                (product_id, material_id, supplier_id, quantity, unit, declaration_id, timestamp()),
            )
            self.audit(actor["id"], "product.material_added", "product", product_id,
                       {"product_id": product_id, "material_id": material_id, "supplier_id": supplier_id,
                        "declaration_id": declaration_id})
        return dict(self.connection.execute(
            "SELECT pm.*,m.name AS material_name,s.name AS supplier_name,od.status AS declaration_status "
            "FROM product_materials pm JOIN materials m ON m.id=pm.material_id "
            "JOIN suppliers s ON s.id=pm.supplier_id JOIN origin_declarations od ON od.id=pm.declaration_id WHERE pm.id=?",
            (relation.lastrowid,),
        ).fetchone())

    def create_evidence(self, actor: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        enforce_role(actor["role"], "capture")
        title = require_text(payload.get("title"), "title", 200)
        evidence_type = require_text(payload.get("evidence_type"), "evidence_type", 80)
        reference = identifier(payload.get("reference"), "reference")
        checksum = optional_text(payload.get("checksum_sha256"), "checksum_sha256", 64).lower()
        if checksum and (len(checksum) != 64 or any(char not in "0123456789abcdef" for char in checksum)):
            raise ValidationError("checksum_sha256 must be a 64-character hexadecimal digest")
        notes = optional_text(payload.get("notes"), "notes", 1200)
        with transaction(self.connection):
            cursor = self.connection.execute(
                "INSERT INTO evidence(title,evidence_type,reference,checksum_sha256,status,notes,submitted_by,submitted_at) VALUES(?,?,?,?,'pending',?,?,?)",
                (title, evidence_type, reference, checksum or None, notes, actor["id"], timestamp()),
            )
            record_id = cursor.lastrowid
            self.audit(actor["id"], "evidence.submitted", "evidence", record_id,
                       {"evidence_type": evidence_type, "status": "pending"})
        return dict(self._row("evidence", int(record_id)))

    def review_evidence(self, actor: dict[str, Any], evidence_id: int,
                        payload: dict[str, Any]) -> dict[str, Any]:
        enforce_role(actor["role"], "review")
        state = enum_value(payload.get("decision"), {"approved", "rejected"}, "decision")
        note = require_text(payload.get("review_note"), "review_note", 700)
        evidence = self._row("evidence", evidence_id)
        if evidence["submitted_by"] == actor["id"]:
            raise ConflictError("evidence submitters cannot review their own evidence")
        if evidence["status"] != "pending":
            raise ConflictError("only pending evidence can be reviewed")
        with transaction(self.connection):
            self.connection.execute(
                "UPDATE evidence SET status=?,reviewed_by=?,review_note=?,reviewed_at=? WHERE id=? AND status='pending'",
                (state, actor["id"], note, timestamp(), evidence_id),
            )
            if state == "approved" and evidence["evidence_type"] != "synthetic-demo":
                self.connection.execute(
                    "UPDATE origin_declarations SET status='verified' WHERE evidence_id=? AND status='declared'",
                    (evidence_id,),
                )
            if evidence["evidence_type"] != "synthetic-demo":
                cert_state = "valid" if state == "approved" else "rejected"
                self.connection.execute(
                    "UPDATE certifications SET status=CASE WHEN expires_on IS NOT NULL AND expires_on < ? THEN 'expired' ELSE ? END "
                    "WHERE evidence_id=? AND status='pending'",
                    (date.today().isoformat(), cert_state, evidence_id),
                )
            self.audit(actor["id"], f"evidence.{state}", "evidence", evidence_id,
                       {"status": state, "synthetic": evidence["evidence_type"] == "synthetic-demo"})
        return dict(self._row("evidence", evidence_id))

    def create_indicator(self, actor: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        enforce_role(actor["role"], "capture")
        values = validate_indicator_payload(payload)
        organization_id = int(payload.get("organization_id", 0))
        if not self.connection.execute("SELECT 1 FROM organizations WHERE id=?", (organization_id,)).fetchone():
            raise NotFoundError("organization not found")
        facility_id = int(payload["facility_id"]) if payload.get("facility_id") not in (None, "") else None
        product_id = int(payload["product_id"]) if payload.get("product_id") not in (None, "") else None
        if facility_id and not self.connection.execute(
            "SELECT 1 FROM facilities WHERE id=? AND organization_id=?", (facility_id, organization_id)
        ).fetchone():
            raise ConflictError("facility must belong to the selected organization")
        if product_id:
            product = self._row("products", product_id)
            if product["organization_id"] != organization_id:
                raise ConflictError("product must belong to the selected organization")
        evidence = None
        if values["evidence_id"]:
            evidence = self._row("evidence", values["evidence_id"])
        if values["quality"] == "measured" and evidence and evidence["evidence_type"] == "synthetic-demo":
            raise ConflictError("synthetic demonstration evidence cannot support a measured indicator")
        require_approved_evidence(values["quality"], evidence["status"] if evidence else None)
        factor = None
        if values["factor_id"]:
            factor = self._row("emission_factors", values["factor_id"])
            if factor["version"] != values["factor_version"]:
                raise ConflictError("factor_version must match the selected factor record")
            if factor["category"] != values["category"]:
                raise ConflictError("factor category must match the indicator category")
            if factor["denominator_unit"] != values["unit"]:
                raise ConflictError(f"indicator unit must match the selected factor denominator ({factor['denominator_unit']})")
        with transaction(self.connection):
            cursor = self.connection.execute(
                "INSERT INTO indicators(organization_id,facility_id,product_id,category,metric,value,unit,period_start,period_end,origin,method,factor_id,factor_version,quality,evidence_id,uncertainty_note,notes,created_by,created_at) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (organization_id, facility_id, product_id, values["category"], values["metric"], values["value"],
                 values["unit"], values["period_start"], values["period_end"], values["origin"], values["method"],
                 values["factor_id"], values["factor_version"], values["quality"], values["evidence_id"],
                 values["uncertainty_note"] or "Not quantified", values["notes"], actor["id"], timestamp()),
            )
            record_id = cursor.lastrowid
            self.audit(actor["id"], "indicator.created", "indicator", record_id,
                       {"product_id": product_id, "facility_id": facility_id,
                        "category": values["category"], "quality": values["quality"],
                        "factor_version": values["factor_version"]})
        return dict(self._row("indicators", int(record_id)))

    def create_certification(self, actor: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        enforce_role(actor["role"], "capture")
        product_id = int(payload["product_id"]) if payload.get("product_id") not in (None, "") else None
        supplier_id = int(payload["supplier_id"]) if payload.get("supplier_id") not in (None, "") else None
        if not product_id and not supplier_id:
            raise ValidationError("certification must be linked to a product or supplier")
        product = self._row("products", product_id) if product_id else None
        if supplier_id:
            supplier = self._row("suppliers", supplier_id)
            if product and supplier["organization_id"] != product["organization_id"]:
                raise ConflictError("certification supplier and product must belong to the same organization")
        evidence_id = int(payload["evidence_id"]) if payload.get("evidence_id") not in (None, "") else None
        evidence = None
        if evidence_id:
            evidence = self._row("evidence", evidence_id)
        issued_on = iso_date(payload["issued_on"], "issued_on") if payload.get("issued_on") else None
        expires_on = iso_date(payload["expires_on"], "expires_on") if payload.get("expires_on") else None
        if issued_on and expires_on and expires_on < issued_on:
            raise ValidationError("expires_on must not precede issued_on")
        status = "pending"
        if expires_on and expires_on < date.today().isoformat():
            status = "expired"
        elif evidence and evidence["status"] == "rejected":
            status = "rejected"
        elif evidence and evidence["status"] == "approved" and evidence["evidence_type"] != "synthetic-demo":
            status = "valid"
        with transaction(self.connection):
            cursor = self.connection.execute(
                "INSERT INTO certifications(product_id,supplier_id,name,issuer,scope,issued_on,expires_on,evidence_id,status,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
                (product_id, supplier_id, require_text(payload.get("name"), "name", 180),
                 require_text(payload.get("issuer"), "issuer", 180), require_text(payload.get("scope"), "scope", 500),
                 issued_on, expires_on, evidence_id, status, timestamp()),
            )
            record_id = cursor.lastrowid
            self.audit(actor["id"], "certification.created", "certification", record_id,
                       {"product_id": product_id, "supplier_id": supplier_id, "status": status})
        return dict(self.connection.execute("SELECT * FROM certifications WHERE id=?", (record_id,)).fetchone())

    def create_goal(self, actor: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        enforce_role(actor["role"], "manage")
        organization_id = int(payload.get("organization_id", 0))
        if not self.connection.execute("SELECT 1 FROM organizations WHERE id=?", (organization_id,)).fetchone():
            raise NotFoundError("organization not found")
        product_id = int(payload["product_id"]) if payload.get("product_id") not in (None, "") else None
        if product_id and self._row("products", product_id)["organization_id"] != organization_id:
            raise ConflictError("goal product must belong to the selected organization")
        baseline = positive_number(payload.get("baseline_value"), "baseline_value", allow_zero=True)
        target = positive_number(payload.get("target_value"), "target_value", allow_zero=True)
        target_date = iso_date(payload.get("target_date"), "target_date")
        if target_date < date.today().isoformat():
            raise ValidationError("target_date must be a current or future YYYY-MM-DD date")
        with transaction(self.connection):
            cursor = self.connection.execute(
                "INSERT INTO goals(organization_id,product_id,metric,baseline_value,target_value,unit,baseline_period,target_date,method,created_by,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (organization_id, product_id, require_text(payload.get("metric"), "metric", 100), baseline, target,
                 require_text(payload.get("unit"), "unit", 40), require_text(payload.get("baseline_period"), "baseline_period", 40),
                 target_date, require_text(payload.get("method"), "method", 500), actor["id"], timestamp()),
            )
            record_id = cursor.lastrowid
            self.audit(actor["id"], "goal.created", "goal", record_id,
                       {"product_id": product_id, "metric": payload["metric"]})
        return dict(self.connection.execute("SELECT * FROM goals WHERE id=?", (record_id,)).fetchone())

    def create_scenario(self, actor: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
        enforce_role(actor["role"], "capture")
        product_id = int(payload.get("product_id", 0))
        product = self._row("products", product_id)
        name = require_text(payload.get("name"), "name", 160)
        requested_ids = payload.get("indicator_ids")
        if requested_ids is None:
            raise ValidationError("indicator_ids must explicitly select the activity records to calculate")
        else:
            if not isinstance(requested_ids, list) or len(requested_ids) > 200:
                raise ValidationError("indicator_ids must be a list of at most 200 integers")
            ids = sorted({int(value) for value in requested_ids})
            if not ids:
                raise ValidationError("select at least one indicator to calculate a scenario")
            placeholders = ",".join("?" for _ in ids)
            indicators = self.connection.execute(
                f"SELECT * FROM indicators WHERE product_id=? AND id IN ({placeholders}) ORDER BY id",
                (product_id, *ids),
            ).fetchall()
            if len(indicators) != len(ids):
                raise ConflictError("every selected indicator must belong to this product")
        periods = {(row["period_start"], row["period_end"]) for row in indicators}
        if len(periods) > 1:
            raise ConflictError("all indicators in one scenario must use the same reporting period")
        missing: list[dict[str, str]] = []
        scenario_rows: list[dict[str, Any]] = []
        total = 0.0
        expected_stages = {"materials", "manufacturing energy", "transport", "use", "end of life"}
        completed_stages: set[str] = set()
        for indicator in indicators:
            if not indicator["factor_id"]:
                missing.append({"item": indicator["metric"], "reason": "no documented factor is linked"})
                continue
            factor = self._row("emission_factors", int(indicator["factor_id"]))
            if factor["version"] != indicator["factor_version"]:
                missing.append({"item": indicator["metric"], "reason": "factor version no longer matches the pinned record"})
                continue
            if factor["denominator_unit"] != indicator["unit"]:
                missing.append({"item": indicator["metric"], "reason": f"unit mismatch: factor expects {factor['denominator_unit']}"})
                continue
            if factor["unit"] != "kgCO2e":
                missing.append({"item": indicator["metric"], "reason": "factor output unit is not supported by this scenario total"})
                continue
            if indicator["period_start"] < factor["valid_from"] or (factor["valid_to"] and indicator["period_end"] > factor["valid_to"]):
                missing.append({"item": indicator["metric"], "reason": "activity period is outside factor validity"})
                continue
            result = float(indicator["value"]) * float(factor["value"])
            if not math.isfinite(result):
                raise ValidationError(f"calculated emissions for {indicator['metric']} exceed the supported numeric range")
            total += result
            if not math.isfinite(total):
                raise ValidationError("scenario total exceeds the supported numeric range")
            if indicator["category"] == "energy":
                completed_stages.add("manufacturing energy")
            provenance = {
                "indicator_id": indicator["id"], "metric": indicator["metric"],
                "activity_value": indicator["value"], "activity_unit": indicator["unit"],
                "period": [indicator["period_start"], indicator["period_end"]],
                "origin": indicator["origin"], "method": indicator["method"],
                "quality": indicator["quality"], "factor_id": factor["id"],
                "factor_key": factor["factor_key"], "factor_version": factor["version"],
                "factor_value": factor["value"], "factor_unit": factor["unit"],
                "factor_denominator_unit": factor["denominator_unit"],
                "factor_source_title": factor["source_title"], "factor_source_url": factor["source_url"],
                "factor_geography": factor["geography"], "factor_method": factor["method"],
                "factor_uncertainty": factor["uncertainty_note"],
                "activity_uncertainty": indicator["uncertainty_note"],
                "result_kg_co2e": result,
            }
            scenario_rows.append({"indicator": indicator, "factor": factor, "result": result, "provenance": provenance})
        if not scenario_rows:
            raise ConflictError("no factor-supported activity is available; add a documented energy or emissions indicator first")
        material_rows = self.connection.execute(
            "SELECT pm.id,m.name,m.base_unit,pm.quantity,s.name AS supplier_name,od.status AS declaration_status "
            "FROM product_materials pm JOIN materials m ON m.id=pm.material_id JOIN suppliers s ON s.id=pm.supplier_id "
            "LEFT JOIN origin_declarations od ON od.id=pm.declaration_id WHERE pm.product_id=? ORDER BY pm.id",
            (product_id,),
        ).fetchall()
        if material_rows:
            for material in material_rows:
                missing.append({"item": f"material:{material['name']}", "reason": "no documented material-specific factor is available"})
        else:
            missing.append({"item": "materials", "reason": "product bill of materials has not been entered"})
        if "manufacturing energy" not in completed_stages:
            missing.append({"item": "manufacturing energy", "reason": "no supported energy activity was calculated"})
        for stage in ("transport", "use", "end of life"):
            if stage not in completed_stages:
                missing.append({"item": stage, "reason": "stage activity and a documented factor are not available"})
        # Coverage is stage-based, not row-count based; absent stages remain explicit gaps.
        completeness = len(completed_stages) / len(expected_stages)
        status = "calculated" if not missing else "incomplete"
        uncertainty = (
            "Scenario result is simulated. The factor source does not provide a quantitative interval here; "
            "activity quality and missing lifecycle stages limit interpretation. No missing stage is treated as zero."
        )
        with transaction(self.connection):
            cursor = self.connection.execute(
                "INSERT INTO scenarios(product_id,name,status,total_kg_co2e,data_completeness,missing_data_json,uncertainty_note,method,created_by,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
                (product_id, name, status, total, completeness, json.dumps(missing, sort_keys=True), uncertainty,
                 "For each supported activity: activity quantity × pinned source factor. Unsupported or absent lifecycle stages are reported as missing, never assumed zero.",
                 actor["id"], timestamp()),
            )
            scenario_id = int(cursor.lastrowid)
            for item in scenario_rows:
                indicator = item["indicator"]
                factor = item["factor"]
                self.connection.execute(
                    "INSERT INTO scenario_items(scenario_id,indicator_id,factor_id,activity_value,activity_unit,factor_value,factor_unit,result_kg_co2e,quality,provenance_json) VALUES(?,?,?,?,?,?,?,?,?,?)",
                    (scenario_id, indicator["id"], factor["id"], indicator["value"], indicator["unit"],
                     factor["value"], factor["unit"], item["result"], "simulated",
                     json.dumps(item["provenance"], sort_keys=True)),
                )
            self.audit(actor["id"], "scenario.calculated", "scenario", scenario_id,
                       {"product_id": product_id, "status": status, "missing_count": len(missing),
                        "calculated_lines": len(scenario_rows)})
        return self.scenario(scenario_id)

    def scenario(self, scenario_id: int) -> dict[str, Any]:
        """Return a calculated scenario with every calculation input visible."""
        row = self._row("scenarios", scenario_id)
        items = self.connection.execute(
            "SELECT * FROM scenario_items WHERE scenario_id=? ORDER BY id", (scenario_id,)
        ).fetchall()
        result = dict(row)
        result.pop("missing_data_json", None)
        result["missing_data"] = parse_json(row["missing_data_json"], [])
        visible_items = []
        for item in items:
            visible = dict(item)
            visible.pop("provenance_json", None)
            visible["provenance"] = parse_json(item["provenance_json"], {})
            visible_items.append(visible)
        result["items"] = visible_items
        return result

    def product_report(self, product_id: int) -> dict[str, Any]:
        """Build a current product record with provenance and data gaps."""
        from indicator_quality import analyze_product_indicators
        from material_balance import build_material_balance
        product = self._row("products", product_id)
        materials = as_dicts(self.connection.execute(
            "SELECT pm.*,m.name AS material_name,m.material_category,s.name AS supplier_name," 
            "od.origin_country,od.status AS declaration_status,e.status AS evidence_status "
            "FROM product_materials pm JOIN materials m ON m.id=pm.material_id "
            "JOIN suppliers s ON s.id=pm.supplier_id LEFT JOIN origin_declarations od ON od.id=pm.declaration_id "
            "LEFT JOIN evidence e ON e.id=od.evidence_id WHERE pm.product_id=? ORDER BY pm.id", (product_id,)
        ).fetchall())
        indicators = as_dicts(self.connection.execute(
            "SELECT i.*,f.factor_key,f.source_title AS factor_source_title,f.source_url AS factor_source_url," 
            "e.status AS evidence_status FROM indicators i LEFT JOIN emission_factors f ON f.id=i.factor_id "
            "LEFT JOIN evidence e ON e.id=i.evidence_id WHERE i.product_id=? ORDER BY i.id", (product_id,)
        ).fetchall())
        certs = as_dicts(self.connection.execute(
            "SELECT * FROM certifications WHERE product_id=? ORDER BY id", (product_id,)
        ).fetchall())
        goals = as_dicts(self.connection.execute(
            "SELECT * FROM goals WHERE product_id=? ORDER BY id", (product_id,)
        ).fetchall())
        scenarios = as_dicts(self.connection.execute(
            "SELECT * FROM scenarios WHERE product_id=? ORDER BY id", (product_id,)
        ).fetchall())
        all_events = self.connection.execute(
            "SELECT c.*,u.display_name AS actor_name FROM change_log c LEFT JOIN users u ON u.id=c.actor_id "
            "ORDER BY c.id DESC LIMIT 5000"
        ).fetchall()
        history = []
        for event in all_events:
            detail = parse_json(event["detail_json"], {})
            if event["entity_type"] == "product" and event["entity_id"] == str(product_id):
                history.append(dict(event))
            elif isinstance(detail, dict) and detail.get("product_id") == product_id:
                history.append(dict(event))
        missing = []
        if not materials:
            missing.append("bill of materials and supplier links")
        if not any(item["category"] == "energy" and item["factor_id"] for item in indicators):
            missing.append("manufacturing energy activity with a documented factor")
        if not any(item["category"] == "transport" and item["factor_id"] for item in indicators):
            missing.append("transport activity and factor")
        if not any(item["category"] == "lifecycle" and item["factor_id"] for item in indicators):
            missing.append("use and end-of-life lifecycle activities with factors")
        if any(item["declaration_status"] != "verified" for item in materials):
            missing.append("independent review of one or more origin declarations")
        return {
            "generated_at": timestamp(), "report_type": "product-provenance",
            "product": dict(product), "materials": materials, "indicators": indicators,
            "material_balance": build_material_balance(self.connection, product_id),
            "indicator_quality": analyze_product_indicators(self.connection, product_id),
            "certifications": certs, "goals": goals, "scenarios": scenarios,
            "missing_data": missing,
            "quality_policy": "Measured records require independently approved, non-demo evidence. Estimated and simulated values remain explicitly labelled.",
            "uncertainty_summary": "No uncertainty interval is inferred where the activity source or emission-factor source does not publish one.",
            "history": history,
        }

    def list_rows(self, resource: str) -> list[dict[str, Any]]:
        """Expose only named, read-only resources intended for user navigation."""
        queries = {
            "facilities": "SELECT f.*,o.name AS organization_name FROM facilities f JOIN organizations o ON o.id=f.organization_id ORDER BY o.name,f.name",
            "products": "SELECT * FROM products ORDER BY id DESC",
            "suppliers": "SELECT * FROM suppliers ORDER BY name",
            "materials": "SELECT * FROM materials ORDER BY name",
            "factors": "SELECT * FROM emission_factors ORDER BY factor_key,version DESC",
            "indicators": "SELECT * FROM indicators ORDER BY id DESC LIMIT 250",
            "evidence": "SELECT * FROM evidence ORDER BY id DESC",
            "scenarios": "SELECT * FROM scenarios ORDER BY id DESC",
            "certifications": "SELECT * FROM certifications ORDER BY id DESC",
            "goals": "SELECT * FROM goals ORDER BY id DESC",
        }
        if resource not in queries:
            raise NotFoundError("resource not found")
        return as_dicts(self.connection.execute(queries[resource]).fetchall())
