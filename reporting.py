"""Human-reviewable JSON and spreadsheet-safe CSV report exports."""

from __future__ import annotations

import csv
import io
import json
import sqlite3
from datetime import datetime, timezone
from typing import Any

from database import row_dict
from domain import NotFoundError
from services import CircularEconomyService, parse_json


def utc_stamp() -> str:
    """Create a compact UTC export timestamp without a local-time ambiguity."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def spreadsheet_safe(value: Any) -> str:
    """Prefix dangerous spreadsheet formula characters in all untrusted strings."""
    text = "" if value is None else str(value)
    probe = text.lstrip(" \t\r\n\ufeff")
    if probe.startswith(("=", "+", "-", "@")):
        return "'" + text
    return text


def json_export(report: dict[str, Any]) -> tuple[str, bytes]:
    """Serialize reports as UTF-8 JSON with stable field ordering."""
    safe_report = {**report, "exported_at": utc_stamp(), "format": "json"}
    data = json.dumps(safe_report, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8")
    return "application/json; charset=utf-8", data


def _csv_document(rows: list[dict[str, Any]], columns: list[str]) -> bytes:
    """Render a bounded CSV with formula injection protection for every cell."""
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\r\n")
    writer.writerow(columns)
    for row in rows:
        writer.writerow([spreadsheet_safe(row.get(column, "")) for column in columns])
    return output.getvalue().encode("utf-8-sig")


def product_csv(report: dict[str, Any]) -> bytes:
    """Export an auditable product ledger with rows for inputs and indicators."""
    rows: list[dict[str, Any]] = []
    for material in report["materials"]:
        rows.append({
            "record_type": "material", "record_id": material["id"], "name": material["material_name"],
            "quantity": material["quantity"], "unit": material["unit"],
            "supplier": material["supplier_name"], "period_start": "", "period_end": "",
            "value": "", "origin": material.get("origin_country", ""),
            "method": "Supplier declaration; status " + str(material.get("declaration_status", "unknown")),
            "factor_version": "not-applicable", "quality": "declared",
            "source": "",
        })
    for indicator in report["indicators"]:
        rows.append({
            "record_type": indicator["category"], "record_id": indicator["id"], "name": indicator["metric"],
            "quantity": indicator["value"], "unit": indicator["unit"], "supplier": "",
            "period_start": indicator["period_start"], "period_end": indicator["period_end"],
            "value": indicator["value"], "origin": indicator["origin"], "method": indicator["method"],
            "factor_version": indicator["factor_version"], "quality": indicator["quality"],
            "source": indicator.get("factor_source_title", ""),
            "uncertainty": indicator.get("uncertainty_note", ""),
        })
    balance = report.get("material_balance", {})
    for summary in balance.get("by_unit", []):
        rows.append({"record_type": "material_balance", "name": "Declared recycled content",
                     "quantity": summary["declared_recycled_quantity"], "unit": summary["unit"],
                     "quality": "declared", "method": balance.get("method", ""),
                     "uncertainty": summary["bounds_interpretation"],
                     "missing_data": f"Quantity without declared recycled content: {summary['quantity_with_missing_recycled_content']}"})
    for gap in report.get("missing_data", []):
        rows.append({"record_type": "missing_data", "missing_data": gap})
    for gap in balance.get("missing_data", []):
        rows.append({"record_type": "material_balance_gap", "missing_data": gap})
    fields = ["record_type", "record_id", "name", "quantity", "unit", "supplier", "period_start", "period_end",
              "value", "origin", "method", "factor_version", "quality", "source", "uncertainty", "missing_data"]
    return _csv_document(rows, fields)


def scenario_csv(scenario: dict[str, Any]) -> bytes:
    """Export calculations with factor source, activity provenance, and gaps."""
    rows = []
    for item in scenario["items"]:
        trace = item["provenance"]
        rows.append({
            "row_type": "calculation", "scenario": scenario["name"], "status": scenario["status"],
            "product_id": scenario["product_id"], "indicator_id": item["indicator_id"],
            "metric": trace.get("metric"), "activity_value": item["activity_value"],
            "activity_unit": item["activity_unit"], "activity_quality": trace.get("quality"),
            "origin": trace.get("origin"), "period": " to ".join(trace.get("period", [])),
            "method": trace.get("method"), "factor_key": trace.get("factor_key"),
            "factor_version": trace.get("factor_version"), "factor_value": item["factor_value"],
            "factor_unit": item["factor_unit"], "factor_source": trace.get("factor_source_title"),
            "factor_source_url": trace.get("factor_source_url"), "result_kg_co2e": item["result_kg_co2e"],
            "quality": "simulated", "uncertainty": trace.get("factor_uncertainty"), "missing_data": "",
        })
    for gap in scenario["missing_data"]:
        rows.append({
            "row_type": "missing_data", "scenario": scenario["name"], "status": scenario["status"],
            "product_id": scenario["product_id"], "indicator_id": "", "metric": "", "activity_value": "",
            "activity_unit": "", "activity_quality": "", "origin": "", "period": "", "method": "",
            "factor_key": "", "factor_version": "", "factor_value": "", "factor_unit": "",
            "factor_source": "", "factor_source_url": "", "result_kg_co2e": "", "quality": "simulated",
            "uncertainty": scenario["uncertainty_note"], "missing_data": f"{gap['item']}: {gap['reason']}",
        })
    fields = ["row_type", "scenario", "status", "product_id", "indicator_id", "metric", "activity_value",
              "activity_unit", "activity_quality", "origin", "period", "method", "factor_key", "factor_version",
              "factor_value", "factor_unit", "factor_source", "factor_source_url", "result_kg_co2e", "quality",
              "uncertainty", "missing_data"]
    return _csv_document(rows, fields)


def report_for_product(service: CircularEconomyService, product_id: int) -> dict[str, Any]:
    """Delegate product provenance construction to the domain service."""
    return service.product_report(product_id)


def report_for_scenario(service: CircularEconomyService, scenario_id: int) -> dict[str, Any]:
    """Add generated labels and a total quality statement to a scenario trace."""
    scenario = service.scenario(scenario_id)
    product = service._row("products", scenario["product_id"])
    return {
        "report_type": "scenario-provenance", "generated_at": utc_stamp(),
        "product": {"id": product["id"], "name": product["name"], "sku": product["sku"]},
        **scenario,
        "total": {"value": scenario["total_kg_co2e"], "unit": "kgCO2e", "quality": "simulated"},
        "interpretation": "Partial scenario result. Missing lifecycle data is listed and was not treated as zero.",
    }


def export_report(service: CircularEconomyService, kind: str, record_id: int,
                  output_format: str) -> tuple[str, bytes, str]:
    """Choose an explicit report format and deterministic download filename."""
    output_format = output_format.lower()
    if kind == "product":
        report = report_for_product(service, record_id)
        filename_base = f"product-{record_id}-provenance"
        csv_data = product_csv(report)
    elif kind == "scenario":
        report = report_for_scenario(service, record_id)
        filename_base = f"scenario-{record_id}-provenance"
        csv_data = scenario_csv(report)
    else:
        raise NotFoundError("report type not found")
    if output_format == "json":
        content_type, data = json_export(report)
        return content_type, data, filename_base + ".json"
    if output_format == "csv":
        return "text/csv; charset=utf-8", csv_data, filename_base + ".csv"
    raise ValueError("format must be json or csv")
