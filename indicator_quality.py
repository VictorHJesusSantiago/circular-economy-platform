"""Inspect indicator provenance and calendar coverage without inventing data."""

from __future__ import annotations

import sqlite3
from datetime import date, timedelta
from typing import Any

from domain import INDICATOR_CATEGORIES, NotFoundError, ValidationError, validate_period


def uncovered_periods(start: str, end: str, periods: list[tuple[str, str]]) -> list[dict[str, str]]:
    """Find inclusive calendar gaps after clipping and merging overlapping records."""
    first_text, last_text = validate_period(start, end)
    first = date.fromisoformat(first_text)
    last = date.fromisoformat(last_text)
    clipped = []
    for period_start, period_end in periods:
        valid_start, valid_end = validate_period(period_start, period_end)
        left = max(first, date.fromisoformat(valid_start))
        right = min(last, date.fromisoformat(valid_end))
        if left <= right:
            clipped.append((left, right))
    cursor = first
    gaps = []
    for left, right in sorted(clipped):
        if right < cursor:
            continue
        if left > cursor:
            gaps.append({"start": cursor.isoformat(), "end": (left - timedelta(days=1)).isoformat()})
        if right >= last:
            return gaps
        cursor = max(cursor, right + timedelta(days=1))
    if cursor <= last:
        gaps.append({"start": cursor.isoformat(), "end": last.isoformat()})
    return gaps


def _issue(code: str, description: str) -> dict[str, str]:
    return {"code": code, "description": description}


def indicator_issues(row: dict[str, Any]) -> list[dict[str, str]]:
    """Identify provenance limitations; this does not verify the underlying evidence."""
    issues = []
    for field in ("unit", "origin", "method", "factor_version"):
        if not isinstance(row.get(field), str) or not row[field].strip():
            issues.append(_issue("missing_" + field, field + " is missing"))
    quality = row.get("quality")
    if quality not in {"measured", "estimated", "simulated"}:
        issues.append(_issue("unknown_quality", "Measurement quality is missing or unrecognized"))
    if quality == "measured":
        if row.get("evidence_status") != "approved":
            issues.append(_issue("unapproved_evidence", "Measured activity lacks approved evidence"))
        if row.get("evidence_type") == "synthetic-demo":
            issues.append(_issue("synthetic_evidence", "Synthetic evidence cannot establish a measurement"))
    if quality == "estimated":
        issues.append(_issue("estimated", "Activity is estimated rather than measured"))
    if quality == "simulated":
        issues.append(_issue("simulated", "Activity is simulated rather than measured"))
    note = row.get("uncertainty_note")
    if not isinstance(note, str) or not note.strip() or note.strip().lower() == "not quantified":
        issues.append(_issue("uncertainty_unquantified", "Activity uncertainty has not been quantified"))
    if row.get("factor_id") is not None:
        if row.get("factor_key") is None:
            issues.append(_issue("factor_missing", "Referenced factor is unavailable"))
        else:
            if row.get("factor_version") != row.get("registered_factor_version"):
                issues.append(_issue("factor_version_mismatch", "Recorded factor version differs from the registry"))
            if row.get("unit") != row.get("denominator_unit"):
                issues.append(_issue("factor_unit_mismatch", "Activity unit differs from the factor denominator"))
            if row.get("period_start") and row.get("valid_from") and row["period_start"] < row["valid_from"]:
                issues.append(_issue("factor_not_yet_valid", "Activity begins before the factor validity period"))
            if row.get("period_end") and row.get("valid_to") and row["period_end"] > row["valid_to"]:
                issues.append(_issue("factor_expired", "Activity ends after the factor validity period"))
            if not row.get("source_title") or not row.get("source_url"):
                issues.append(_issue("factor_source_missing", "Factor source title or URL is unavailable"))
    elif row.get("factor_version") == "unknown":
        issues.append(_issue("factor_unknown", "No factor is associated and its version is unknown"))
    return issues


def analyze_product_indicators(connection: sqlite3.Connection, product_id: int,
                               period_start: str | None = None,
                               period_end: str | None = None) -> dict[str, Any]:
    """Return indicator quality and optional category coverage for one product.

    Coverage records presence of any indicator within each category and does not
    prove completeness, comparable units, accuracy, or complete lifecycle coverage.
    """
    if (period_start is None) != (period_end is None):
        raise ValidationError("period_start and period_end must be provided together")
    if period_start is not None:
        period_start, period_end = validate_period(period_start, period_end)
    product = connection.execute("SELECT id FROM products WHERE id=?", (product_id,)).fetchone()
    if product is None:
        raise NotFoundError("product not found")
    rows = connection.execute(
        "SELECT i.*,e.status AS evidence_status,e.evidence_type,"
        "f.factor_key,f.version AS registered_factor_version,f.denominator_unit,"
        "f.valid_from,f.valid_to,f.source_title,f.source_url "
        "FROM indicators i LEFT JOIN evidence e ON e.id=i.evidence_id "
        "LEFT JOIN emission_factors f ON f.id=i.factor_id "
        "WHERE i.product_id=? ORDER BY i.id", (product_id,),
    ).fetchall()
    indicators = [dict(row) for row in rows]
    if period_start is not None:
        indicators = [row for row in indicators if row["period_end"] >= period_start and row["period_start"] <= period_end]
    counts = {quality: 0 for quality in ("measured", "estimated", "simulated")}
    assessments = []
    for row in indicators:
        if row["quality"] in counts:
            counts[row["quality"]] += 1
        assessments.append({
            "indicator_id": row["id"],
            "category": row["category"],
            "metric": row["metric"],
            "quality": row["quality"],
            "issues": indicator_issues(row),
        })
    categories = []
    for category in sorted(INDICATOR_CATEGORIES):
        records = [row for row in indicators if row["category"] == category]
        entry = {"category": category, "indicator_count": len(records)}
        if period_start is not None:
            periods = [(row["period_start"], row["period_end"]) for row in records]
            entry["uncovered_periods"] = uncovered_periods(period_start, period_end, periods)
        categories.append(entry)
    return {
        "product_id": product_id,
        "period_start": period_start,
        "period_end": period_end,
        "indicator_count": len(indicators),
        "quality_counts": counts,
        "indicators": assessments,
        "categories": categories,
        "interpretation": "Coverage reflects recorded category dates only; it is not proof of accuracy or a complete lifecycle assessment.",
    }
