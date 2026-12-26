"""Reproducible synthetic starter data and a cited, versioned factor example."""

from __future__ import annotations

import sqlite3

from auth import password_record, timestamp
from database import transaction


DEMO_USERS = (
    ("demo.admin", "Demo Administrator", "admin", "CircularDemo!2026"),
    ("demo.manager", "Demo Sustainability Manager", "manager", "ManagerDemo!2026"),
    ("demo.reviewer", "Demo Evidence Reviewer", "reviewer", "ReviewerDemo!2026"),
    ("demo.analyst", "Demo Data Analyst", "analyst", "AnalystDemo!2026"),
    ("demo.viewer", "Demo Read-only Viewer", "viewer", "ViewerDemo!2026"),
)

FACTOR_SOURCE = {
    "factor_key": "uk-natural-gas-gross-cv",
    "version": "2026",
    "category": "energy",
    "activity": "Direct Scope 1 natural gas combustion, gross calorific value (CV)",
    "geography": "United Kingdom",
    "value": 0.18231,
    "unit": "kgCO2e",
    "denominator_unit": "kWh",
    "method": "Scope 1 activity in kWh gross CV multiplied by the UK Government 2026 natural-gas conversion factor; upstream fuel-chain emissions are outside this factor.",
    "source_title": "Greenhouse gas reporting: conversion factors 2026, Department for Energy Security and Net Zero",
    "source_url": "https://www.gov.uk/government/publications/greenhouse-gas-reporting-conversion-factors-2026",
    "published_on": "2026-06-11",
    "valid_from": "2026-01-01",
    "valid_to": "2026-12-31",
    "uncertainty_note": "The selected source view does not provide a quantitative uncertainty interval for this factor; uncertainty is unquantified.",
}


def _ensure_users(connection: sqlite3.Connection) -> None:
    """Create only missing demo accounts and store salted password digests."""
    for login, display_name, role, password in DEMO_USERS:
        exists = connection.execute("SELECT 1 FROM users WHERE login=?", (login,)).fetchone()
        if exists:
            continue
        digest, salt = password_record(password)
        connection.execute(
            "INSERT INTO users(login,display_name,role,password_hash,salt,created_at) VALUES(?,?,?,?,?,?)",
            (login, display_name, role, digest, salt, timestamp()),
        )


def _ensure_reference_organization(connection: sqlite3.Connection) -> int:
    """Create synthetic organization, site, supplier and material examples."""
    row = connection.execute(
        "SELECT id FROM organizations WHERE name=?", ("Demo Circular Works Ltd",)
    ).fetchone()
    if row:
        organization_id = int(row["id"])
    else:
        cursor = connection.execute(
            "INSERT INTO organizations(name,country_code,created_at) VALUES(?,?,?)",
            ("Demo Circular Works Ltd", "GB", timestamp()),
        )
        organization_id = int(cursor.lastrowid)
    connection.execute(
        "INSERT OR IGNORE INTO facilities(organization_id,name,region,created_at) VALUES(?,?,?,?)",
        (organization_id, "Synthetic Assembly Site", "United Kingdom", timestamp()),
    )
    connection.execute(
        "INSERT OR IGNORE INTO suppliers(organization_id,name,country_code,demonstration_data,created_at) VALUES(?,?,?,?,?)",
        (organization_id, "Example Materials Cooperative", "GB", 1, timestamp()),
    )
    materials = (
        ("Example recycled steel", "metal", "kg", 64.0),
        ("Example recovered polymer", "polymer", "kg", 82.0),
    )
    for name, category, unit, recycled_share in materials:
        connection.execute(
            "INSERT OR IGNORE INTO materials(name,material_category,base_unit,recycled_content_percent,demonstration_data,created_at) VALUES(?,?,?,?,1,?)",
            (name, category, unit, recycled_share, timestamp()),
        )
    return organization_id


def _ensure_factor(connection: sqlite3.Connection) -> None:
    """Persist only a sourced factor with publication and applicability metadata."""
    existing = connection.execute(
        "SELECT id FROM emission_factors WHERE factor_key=? AND version=?",
        (FACTOR_SOURCE["factor_key"], FACTOR_SOURCE["version"]),
    ).fetchone()
    if existing:
        return
    fields = tuple(FACTOR_SOURCE)
    placeholders = ",".join("?" for _ in fields)
    connection.execute(
        f"INSERT INTO emission_factors({','.join(fields)},created_at) VALUES({placeholders},?)",
        tuple(FACTOR_SOURCE[field] for field in fields) + (timestamp(),),
    )


def _ensure_demo_evidence(connection: sqlite3.Connection) -> None:
    """Offer a visibly synthetic pending evidence item for the review workflow."""
    if connection.execute("SELECT 1 FROM evidence WHERE reference='demo://synthetic/invoice' ").fetchone():
        return
    analyst = connection.execute("SELECT id FROM users WHERE login='demo.analyst'").fetchone()
    connection.execute(
        "INSERT INTO evidence(title,evidence_type,reference,status,notes,submitted_by,submitted_at) "
        "VALUES(?,?,?,?,?,?,?)",
        (
            "Synthetic utility record for review workflow",
            "synthetic-demo",
            "demo://synthetic/invoice",
            "pending",
            "Training placeholder only. It is not a bill, audit, certificate, or measurement.",
            analyst["id"],
            timestamp(),
        ),
    )


def seed_demo_data(connection: sqlite3.Connection) -> None:
    """Seed deterministic identifiers without overwriting user-entered records."""
    with transaction(connection):
        _ensure_users(connection)
        _ensure_reference_organization(connection)
        _ensure_factor(connection)
        _ensure_demo_evidence(connection)


def factor_register_row() -> dict[str, str | float]:
    """Expose the cited factor metadata for tests and audit tooling."""
    return dict(FACTOR_SOURCE)
