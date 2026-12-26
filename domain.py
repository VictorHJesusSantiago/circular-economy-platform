"""Domain validation and policy rules shared by API and tests."""

from __future__ import annotations

import math
import re
from datetime import date
from typing import Any


ROLES = {"admin", "manager", "reviewer", "analyst", "viewer"}
QUALITY_LEVELS = {"measured", "estimated", "simulated"}
INDICATOR_CATEGORIES = {
    "emissions", "energy", "water", "waste", "recovery", "recycling",
    "transport", "lifecycle", "materials",
}
EVIDENCE_STATES = {"pending", "approved", "rejected"}
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/ -]{0,159}$")


class ValidationError(ValueError):
    """A safe, user-correctable input error."""


class AuthorizationError(PermissionError):
    """The authenticated role cannot perform the requested action."""


class NotFoundError(LookupError):
    """A requested domain record does not exist in the active workspace."""


class ConflictError(RuntimeError):
    """A state transition conflicts with current provenance or review policy."""


def require_text(value: Any, field: str, maximum: int = 240) -> str:
    """Require bounded, trimmed text and reject control characters."""
    if not isinstance(value, str):
        raise ValidationError(f"{field} must be text")
    normalized = value.strip()
    if not normalized:
        raise ValidationError(f"{field} is required")
    if len(normalized) > maximum:
        raise ValidationError(f"{field} must be at most {maximum} characters")
    if any((ord(character) < 32 and character not in "\t\n\r") or 0x7F <= ord(character) <= 0x9F
           for character in normalized):
        raise ValidationError(f"{field} contains unsupported control characters")
    return normalized


def optional_text(value: Any, field: str, maximum: int = 1200) -> str:
    """Normalize optional text without silently coercing arbitrary objects."""
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValidationError(f"{field} must be text")
    normalized = value.strip()
    if len(normalized) > maximum:
        raise ValidationError(f"{field} must be at most {maximum} characters")
    return normalized


def boolean_value(value: Any, field: str, default: bool = False) -> bool:
    """Accept actual JSON booleans only, avoiding truthy string misclassification."""
    if value is None:
        return default
    if not isinstance(value, bool):
        raise ValidationError(f"{field} must be a boolean")
    return value


def positive_number(value: Any, field: str, allow_zero: bool = False) -> float:
    """Parse a finite decimal suitable for amounts, factors, and percentages."""
    if isinstance(value, bool):
        raise ValidationError(f"{field} must be a number")
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValidationError(f"{field} must be a number") from error
    if not math.isfinite(number):
        raise ValidationError(f"{field} must be finite")
    if number < 0 or (number == 0 and not allow_zero):
        qualifier = "zero or greater" if allow_zero else "greater than zero"
        raise ValidationError(f"{field} must be {qualifier}")
    return number


def country_code(value: Any, field: str = "country_code") -> str:
    """Normalize a two-letter ISO-style country code for local records."""
    result = require_text(value, field, 2).upper()
    if len(result) != 2 or not result.isalpha() or not result.isascii():
        raise ValidationError(f"{field} must be a two-letter country code")
    return result


def iso_date(value: Any, field: str) -> str:
    """Validate a calendar date in canonical YYYY-MM-DD form."""
    text = require_text(value, field, 10)
    try:
        parsed = date.fromisoformat(text)
    except ValueError as error:
        raise ValidationError(f"{field} must use YYYY-MM-DD") from error
    if parsed.isoformat() != text:
        raise ValidationError(f"{field} must use YYYY-MM-DD")
    return text


def validate_period(start: Any, end: Any) -> tuple[str, str]:
    """Require ordered inclusive calendar boundaries for every indicator."""
    start_value = iso_date(start, "period_start")
    end_value = iso_date(end, "period_end")
    if end_value < start_value:
        raise ValidationError("period_end must be on or after period_start")
    return start_value, end_value


def enum_value(value: Any, allowed: set[str], field: str) -> str:
    """Validate one lower-case enumerated domain value."""
    result = require_text(value, field, 40).lower()
    if result not in allowed:
        choices = ", ".join(sorted(allowed))
        raise ValidationError(f"{field} must be one of: {choices}")
    return result


def identifier(value: Any, field: str = "reference") -> str:
    """Validate a bounded local reference without accepting path traversal."""
    result = require_text(value, field, 160)
    if not SAFE_ID.fullmatch(result) or ".." in result or "\\" in result:
        raise ValidationError(f"{field} must be a safe local reference")
    return result


def validate_factor_binding(factor_id: int | None, factor_version: Any) -> str:
    """Every indicator stores a version label, including non-factor indicators."""
    version = require_text(factor_version, "factor_version", 80)
    if factor_id is None and version.lower() not in {"not-applicable", "unknown"}:
        raise ValidationError("factor_version must be not-applicable or unknown when factor_id is empty")
    return version


def validate_indicator_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Normalize common indicator fields before any persistence occurs."""
    if not isinstance(payload, dict):
        raise ValidationError("indicator body must be an object")
    category = enum_value(payload.get("category"), INDICATOR_CATEGORIES, "category")
    quality = enum_value(payload.get("quality"), QUALITY_LEVELS, "quality")
    start, end = validate_period(payload.get("period_start"), payload.get("period_end"))
    factor_raw = payload.get("factor_id")
    if factor_raw in (None, ""):
        factor_id = None
    else:
        try:
            factor_id = int(factor_raw)
        except (TypeError, ValueError) as error:
            raise ValidationError("factor_id must be an integer") from error
        if factor_id <= 0:
            raise ValidationError("factor_id must be positive")
    evidence_raw = payload.get("evidence_id")
    if evidence_raw in (None, ""):
        evidence_id = None
    else:
        try:
            evidence_id = int(evidence_raw)
        except (TypeError, ValueError) as error:
            raise ValidationError("evidence_id must be an integer") from error
        if evidence_id <= 0:
            raise ValidationError("evidence_id must be positive")
    return {
        "category": category,
        "metric": require_text(payload.get("metric"), "metric", 100),
        "value": positive_number(payload.get("value"), "value", allow_zero=True),
        "unit": require_text(payload.get("unit"), "unit", 40),
        "period_start": start,
        "period_end": end,
        "origin": require_text(payload.get("origin"), "origin", 180),
        "method": require_text(payload.get("method"), "method", 500),
        "factor_id": factor_id,
        "factor_version": validate_factor_binding(factor_id, payload.get("factor_version")),
        "quality": quality,
        "evidence_id": evidence_id,
        "uncertainty_note": optional_text(payload.get("uncertainty_note"), "uncertainty_note", 500),
        "notes": optional_text(payload.get("notes"), "notes", 1200),
    }


def require_approved_evidence(quality: str, evidence_status: str | None) -> None:
    """A measured claim must point to evidence that passed independent review."""
    if quality == "measured" and evidence_status != "approved":
        raise ConflictError("measured indicators require independently approved evidence")


def enforce_role(role: str, capability: str) -> None:
    """Apply explicit capabilities at the service boundary, not in the UI."""
    capabilities = {
        "admin": {"read", "capture", "manage", "review", "report"},
        "manager": {"read", "capture", "manage", "review", "report"},
        "reviewer": {"read", "review", "report"},
        "analyst": {"read", "capture", "report"},
        "viewer": {"read", "report"},
    }
    if not role:
        raise AuthorizationError("authentication required")
    if role not in capabilities or capability not in capabilities[role]:
        raise AuthorizationError(f"role cannot perform {capability}")


def confidence_label(quality: str) -> str:
    """Return language that never confuses simulation with verified measurement."""
    labels = {
        "measured": "Measured, supported by approved evidence",
        "estimated": "Estimated, evidence or proxy may be incomplete",
        "simulated": "Simulated scenario, not a verified measurement",
    }
    return labels[enum_value(quality, QUALITY_LEVELS, "quality")]
