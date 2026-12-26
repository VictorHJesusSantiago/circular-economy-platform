"""Compare pinned scenario snapshots without presenting partial totals as footprints."""

from __future__ import annotations

import math
from collections import Counter
from typing import Any, Mapping

from domain import ConflictError, ValidationError, enforce_role
from services import CircularEconomyService


def _number(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValidationError(f"{label} must be a finite nonnegative number")
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise ValidationError(f"{label} must be a finite nonnegative number")
    return number


def _string(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{label} must be a nonempty string")
    return value.strip()


def _item_key(item: Mapping[str, Any]) -> tuple[str, str, str, str, str, str, str]:
    trace = item.get("provenance")
    if not isinstance(trace, dict):
        raise ValidationError("scenario item provenance is missing")
    period = trace.get("period")
    if not isinstance(period, list) or len(period) != 2:
        raise ValidationError("scenario item period is missing")
    return (
        _string(trace.get("metric"), "metric"),
        _string(trace.get("activity_unit"), "activity unit"),
        _string(period[0], "period start"),
        _string(period[1], "period end"),
        _string(trace.get("factor_key"), "factor key"),
        _string(trace.get("factor_version"), "factor version"),
        _string(trace.get("factor_unit"), "factor output unit"),
    )


def _snapshot(scenario: Mapping[str, Any]) -> dict[str, Any]:
    items = scenario.get("items")
    if not isinstance(items, list) or not items:
        raise ValidationError("scenario must contain calculated items")
    grouped: dict[tuple[str, ...], dict[str, Any]] = {}
    for item in items:
        if not isinstance(item, dict):
            raise ValidationError("scenario item must be an object")
        key = _item_key(item)
        if key[-1] != "kgCO2e":
            raise ValidationError("comparison only supports kgCO2e")
        if key in grouped:
            raise ConflictError("ambiguous duplicate metric and factor in scenario")
        provenance = item["provenance"]
        activity = _number(item.get("activity_value"), "activity value")
        factor = _number(item.get("factor_value"), "factor value")
        emissions = _number(item.get("result_kg_co2e"), "item result")
        if not math.isclose(activity * factor, emissions, rel_tol=1e-9, abs_tol=1e-9):
            raise ConflictError("scenario item does not match its pinned inputs")
        grouped[key] = {
            "activity_value": activity,
            "factor_value": factor,
            "result_kg_co2e": emissions,
            "indicator_id": item.get("indicator_id"),
            "origin": provenance.get("origin"),
            "method": provenance.get("method"),
            "quality": provenance.get("quality"),
            "factor_source_url": provenance.get("factor_source_url"),
            "activity_uncertainty": provenance.get("activity_uncertainty"),
            "factor_uncertainty": provenance.get("factor_uncertainty"),
        }
    total = _number(scenario.get("total_kg_co2e"), "scenario total")
    if not math.isclose(sum(value["result_kg_co2e"] for value in grouped.values()), total,
                        rel_tol=1e-9, abs_tol=1e-9):
        raise ConflictError("scenario total does not match its pinned items")
    missing = scenario.get("missing_data")
    if not isinstance(missing, list):
        raise ValidationError("scenario missing-data list is unavailable")
    return {"items": grouped, "total": total, "missing": missing}


def compare_snapshots(baseline: Mapping[str, Any], alternative: Mapping[str, Any]) -> dict[str, Any]:
    """Compare equivalent activity/factor scopes, preserving uncertainty and gaps."""
    if baseline.get("product_id") is None or baseline.get("product_id") != alternative.get("product_id"):
        raise ConflictError("scenarios must belong to the same product")
    left, right = _snapshot(baseline), _snapshot(alternative)
    if set(left["items"]) != set(right["items"]):
        raise ConflictError("scenario activities, periods, units, and factor versions must match")
    lines = []
    for key in sorted(left["items"]):
        before, after = left["items"][key], right["items"][key]
        if not math.isclose(before["factor_value"], after["factor_value"], rel_tol=0, abs_tol=0):
            raise ConflictError("factor values differ despite identical factor versions")
        lines.append({
            "metric": key[0], "activity_unit": key[1], "period": [key[2], key[3]],
            "factor_key": key[4], "factor_version": key[5], "unit": key[6],
            "baseline": before, "alternative": after,
            "delta_kg_co2e": after["result_kg_co2e"] - before["result_kg_co2e"],
        })
    before, after = left["total"], right["total"]
    missing_counts = Counter((str(item.get("item")), str(item.get("reason")))
                             for item in left["missing"] if isinstance(item, dict))
    other_counts = Counter((str(item.get("item")), str(item.get("reason")))
                           for item in right["missing"] if isinstance(item, dict))
    return {
        "product_id": baseline["product_id"],
        "baseline_scenario_id": baseline.get("id"),
        "alternative_scenario_id": alternative.get("id"),
        "unit": "kgCO2e", "quality": "simulated",
        "baseline_total": before, "alternative_total": after,
        "delta": after - before,
        "relative_delta_percent": None if before == 0 else 100 * (after - before) / before,
        "lines": lines,
        "baseline_missing_data": left["missing"],
        "alternative_missing_data": right["missing"],
        "missing_data_matches": missing_counts == other_counts,
        "interpretation": "Comparison covers calculated activities only; missing stages are not zero and no uncertainty interval is inferred.",
        "baseline_uncertainty": baseline.get("uncertainty_note"),
        "alternative_uncertainty": alternative.get("uncertainty_note"),
    }


def compare_scenarios(service: CircularEconomyService, actor: Mapping[str, Any],
                      baseline_id: int, alternative_id: int) -> dict[str, Any]:
    """Load immutable snapshots through the application service with read authorization."""
    enforce_role(actor["role"], "read")
    if isinstance(baseline_id, bool) or isinstance(alternative_id, bool):
        raise ValidationError("scenario ids must be positive integers")
    if not isinstance(baseline_id, int) or not isinstance(alternative_id, int):
        raise ValidationError("scenario ids must be positive integers")
    if baseline_id < 1 or alternative_id < 1:
        raise ValidationError("scenario ids must be positive integers")
    return compare_snapshots(service.scenario(baseline_id), service.scenario(alternative_id))
