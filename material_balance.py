"""Traceable material-composition snapshot for an individual product.

The inventory records quantities per registered unit. This module groups like
units without treating mass, volume, and count as interchangeable. Material
recycled-content percentages are declarations, not independently verified
measurements or emission factors.
"""

from __future__ import annotations

import math
import sqlite3
from typing import Any

from domain import NotFoundError, ValidationError


def _finite_number(value: Any, label: str) -> float:
    if isinstance(value, bool):
        raise ValidationError(f"{label} must be numeric")
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValidationError(f"{label} must be numeric") from error
    if not math.isfinite(result):
        raise ValidationError(f"{label} must be finite")
    return result


def _material_line(row: sqlite3.Row) -> dict[str, Any]:
    quantity = _finite_number(row["quantity"], "material quantity")
    if quantity <= 0:
        raise ValidationError("material quantity must be positive")
    unit = row["unit"]
    if not isinstance(unit, str) or not unit.strip():
        raise ValidationError("material unit is missing")
    raw_share = row["recycled_content_percent"]
    share = None if raw_share is None else _finite_number(raw_share, "recycled content")
    if share is not None and not 0 <= share <= 100:
        raise ValidationError("recycled content must be between zero and 100")
    recycled = None if share is None else quantity * share / 100
    if recycled is not None and not math.isfinite(recycled):
        raise ValidationError("calculated recycled content is too large")
    return {
        "product_material_id": row["id"],
        "material_id": row["material_id"],
        "material_name": row["material_name"],
        "supplier_id": row["supplier_id"],
        "supplier_name": row["supplier_name"],
        "quantity": quantity,
        "unit": unit,
        "declared_recycled_percent": share,
        "declared_recycled_quantity": recycled,
        "declaration_id": row["declaration_id"],
        "origin_country": row["origin_country"],
        "origin_status": row["origin_status"],
        "origin_evidence_status": row["evidence_status"],
        "synthetic_material": bool(row["material_demo"]),
        "synthetic_supplier": bool(row["supplier_demo"]),
        "recycled_content_quality": "declared" if share is not None else "missing",
    }


def _unit_summary(unit: str, lines: list[dict[str, Any]]) -> dict[str, Any]:
    quantities = [line["quantity"] for line in lines]
    try:
        total = math.fsum(quantities)
        known = math.fsum(line["quantity"] for line in lines if line["declared_recycled_percent"] is not None)
        recycled = math.fsum(line["declared_recycled_quantity"] for line in lines
                             if line["declared_recycled_quantity"] is not None)
        unknown = math.fsum(line["quantity"] for line in lines if line["declared_recycled_percent"] is None)
    except OverflowError as error:
        raise ValidationError("material totals are too large") from error
    if not all(math.isfinite(value) for value in (total, known, recycled, unknown)):
        raise ValidationError("material totals are too large")
    return {
        "unit": unit,
        "input_quantity": total,
        "quantity_with_declared_recycled_content": known,
        "quantity_with_missing_recycled_content": unknown,
        "declared_recycled_quantity": recycled,
        "coverage_percent": 100 * (known / total),
        "declared_recycled_percent_of_known_quantity": 100 * (recycled / known) if known else None,
        "possible_recycled_percent_min": 100 * (recycled / total),
        "possible_recycled_percent_max": 100 * ((recycled + unknown) / total),
        "bounds_interpretation": "Bounds assume unknown recycled content lies between 0% and 100%; they are not statistical uncertainty intervals.",
    }


def build_material_balance(connection: sqlite3.Connection, product_id: int) -> dict[str, Any]:
    """Return a current, unit-separated composition snapshot from persisted records.

    Authentication is enforced by the calling report endpoint. The return value
    makes no assertion about the product's output weight, waste, recovery rate,
    period, lifecycle emissions, or verification of recycled-content shares.
    """
    product = connection.execute("SELECT id,name,sku FROM products WHERE id=?", (product_id,)).fetchone()
    if product is None:
        raise NotFoundError("product not found")
    records = connection.execute(
        "SELECT pm.id,pm.material_id,pm.supplier_id,pm.quantity,pm.unit,pm.declaration_id,"
        "m.name AS material_name,m.recycled_content_percent,m.demonstration_data AS material_demo,"
        "s.name AS supplier_name,s.demonstration_data AS supplier_demo,"
        "od.origin_country,od.status AS origin_status,e.status AS evidence_status "
        "FROM product_materials pm JOIN materials m ON m.id=pm.material_id "
        "JOIN suppliers s ON s.id=pm.supplier_id "
        "LEFT JOIN origin_declarations od ON od.id=pm.declaration_id "
        "LEFT JOIN evidence e ON e.id=od.evidence_id "
        "WHERE pm.product_id=? ORDER BY pm.id", (product_id,),
    ).fetchall()
    lines = [_material_line(row) for row in records]
    groups: dict[str, list[dict[str, Any]]] = {}
    for line in lines:
        groups.setdefault(line["unit"], []).append(line)
    summaries = [_unit_summary(unit, groups[unit]) for unit in sorted(groups)]
    gaps: list[str] = []
    if not lines:
        gaps.append("No material inputs are recorded for this product.")
    if any(line["declared_recycled_percent"] is None for line in lines):
        gaps.append("Recycled content is missing for one or more materials.")
    if any(line["origin_status"] != "verified" for line in lines):
        gaps.append("One or more material origins have not been verified.")
    if len(groups) > 1:
        gaps.append("Different units are reported separately; no total across units is inferred.")
    gaps.append("Output, losses, recovery, period, and independent recycled-content evidence are not established by this snapshot.")
    return {
        "product": dict(product),
        "report_type": "material-composition-snapshot",
        "basis": "Current registered product inputs, grouped by exact unit; no unit conversions.",
        "quality": "declared",
        "method": "Quantity multiplied by the material's declared recycled percentage; missing percentages bounded by 0% and 100%.",
        "lines": lines,
        "by_unit": summaries,
        "missing_data": gaps,
    }
