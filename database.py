"""SQLite persistence and schema lifecycle for the local circular economy app."""

from __future__ import annotations

import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Iterator


SCHEMA_VERSION = 1
DEFAULT_DATABASE = Path(__file__).parent / "data" / "circular_economy.sqlite3"


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    login TEXT NOT NULL UNIQUE COLLATE NOCASE,
    display_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin','manager','reviewer','analyst','viewer')),
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0,1)),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    csrf_hash TEXT NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_sessions_expiry ON sessions(expires_at);
CREATE TABLE IF NOT EXISTS organizations (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    country_code TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS facilities (
    id INTEGER PRIMARY KEY,
    organization_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    region TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(organization_id, name)
);
CREATE TABLE IF NOT EXISTS suppliers (
    id INTEGER PRIMARY KEY,
    organization_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    country_code TEXT NOT NULL,
    demonstration_data INTEGER NOT NULL DEFAULT 0 CHECK (demonstration_data IN (0,1)),
    created_at TEXT NOT NULL,
    UNIQUE(organization_id, name)
);
CREATE TABLE IF NOT EXISTS materials (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    material_category TEXT NOT NULL,
    base_unit TEXT NOT NULL,
    recycled_content_percent REAL CHECK (recycled_content_percent BETWEEN 0 AND 100),
    demonstration_data INTEGER NOT NULL DEFAULT 0 CHECK (demonstration_data IN (0,1)),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    organization_id INTEGER NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    sku TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    lifecycle_boundary TEXT NOT NULL DEFAULT 'partial',
    created_by INTEGER REFERENCES users(id),
    created_at TEXT NOT NULL,
    UNIQUE(organization_id, sku)
);
CREATE TABLE IF NOT EXISTS evidence (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    evidence_type TEXT NOT NULL,
    reference TEXT NOT NULL,
    checksum_sha256 TEXT,
    status TEXT NOT NULL CHECK (status IN ('pending','approved','rejected')),
    notes TEXT NOT NULL DEFAULT '',
    submitted_by INTEGER NOT NULL REFERENCES users(id),
    reviewed_by INTEGER REFERENCES users(id),
    review_note TEXT NOT NULL DEFAULT '',
    submitted_at TEXT NOT NULL,
    reviewed_at TEXT
);
CREATE TABLE IF NOT EXISTS origin_declarations (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    supplier_id INTEGER NOT NULL REFERENCES suppliers(id),
    material_id INTEGER NOT NULL REFERENCES materials(id),
    origin_country TEXT NOT NULL,
    declared_on TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('declared','verified','rejected')),
    evidence_id INTEGER REFERENCES evidence(id),
    created_by INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS product_materials (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    material_id INTEGER NOT NULL REFERENCES materials(id),
    supplier_id INTEGER NOT NULL REFERENCES suppliers(id),
    quantity REAL NOT NULL CHECK (quantity > 0),
    unit TEXT NOT NULL,
    declaration_id INTEGER REFERENCES origin_declarations(id),
    created_at TEXT NOT NULL,
    UNIQUE(product_id, material_id, supplier_id)
);
CREATE TABLE IF NOT EXISTS emission_factors (
    id INTEGER PRIMARY KEY,
    factor_key TEXT NOT NULL,
    version TEXT NOT NULL,
    category TEXT NOT NULL,
    activity TEXT NOT NULL,
    geography TEXT NOT NULL,
    value REAL NOT NULL CHECK (value >= 0),
    unit TEXT NOT NULL,
    denominator_unit TEXT NOT NULL,
    method TEXT NOT NULL,
    source_title TEXT NOT NULL,
    source_url TEXT NOT NULL,
    published_on TEXT NOT NULL,
    valid_from TEXT NOT NULL,
    valid_to TEXT,
    uncertainty_note TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(factor_key, version)
);
CREATE TABLE IF NOT EXISTS indicators (
    id INTEGER PRIMARY KEY,
    organization_id INTEGER NOT NULL REFERENCES organizations(id),
    facility_id INTEGER REFERENCES facilities(id),
    product_id INTEGER REFERENCES products(id) ON DELETE CASCADE,
    category TEXT NOT NULL CHECK (category IN ('emissions','energy','water','waste','recovery','recycling','transport','lifecycle','materials')),
    metric TEXT NOT NULL,
    value REAL NOT NULL CHECK (value >= 0),
    unit TEXT NOT NULL,
    period_start TEXT NOT NULL,
    period_end TEXT NOT NULL,
    origin TEXT NOT NULL,
    method TEXT NOT NULL,
    factor_id INTEGER REFERENCES emission_factors(id),
    factor_version TEXT NOT NULL,
    quality TEXT NOT NULL CHECK (quality IN ('measured','estimated','simulated')),
    evidence_id INTEGER REFERENCES evidence(id),
    uncertainty_note TEXT NOT NULL DEFAULT 'Not quantified',
    notes TEXT NOT NULL DEFAULT '',
    created_by INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL,
    CHECK (period_end >= period_start)
);
CREATE INDEX IF NOT EXISTS ix_indicators_product ON indicators(product_id, category, period_start);
CREATE TABLE IF NOT EXISTS certifications (
    id INTEGER PRIMARY KEY,
    product_id INTEGER REFERENCES products(id) ON DELETE CASCADE,
    supplier_id INTEGER REFERENCES suppliers(id),
    name TEXT NOT NULL,
    issuer TEXT NOT NULL,
    scope TEXT NOT NULL,
    issued_on TEXT,
    expires_on TEXT,
    evidence_id INTEGER REFERENCES evidence(id),
    status TEXT NOT NULL CHECK (status IN ('pending','valid','expired','rejected')),
    created_at TEXT NOT NULL,
    CHECK (product_id IS NOT NULL OR supplier_id IS NOT NULL)
);
CREATE TABLE IF NOT EXISTS goals (
    id INTEGER PRIMARY KEY,
    organization_id INTEGER NOT NULL REFERENCES organizations(id),
    product_id INTEGER REFERENCES products(id) ON DELETE CASCADE,
    metric TEXT NOT NULL,
    baseline_value REAL NOT NULL,
    target_value REAL NOT NULL,
    unit TEXT NOT NULL,
    baseline_period TEXT NOT NULL,
    target_date TEXT NOT NULL,
    method TEXT NOT NULL,
    created_by INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS scenarios (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('calculated','incomplete')),
    total_kg_co2e REAL NOT NULL,
    data_completeness REAL NOT NULL CHECK (data_completeness BETWEEN 0 AND 1),
    missing_data_json TEXT NOT NULL,
    uncertainty_note TEXT NOT NULL,
    method TEXT NOT NULL,
    created_by INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS scenario_items (
    id INTEGER PRIMARY KEY,
    scenario_id INTEGER NOT NULL REFERENCES scenarios(id) ON DELETE CASCADE,
    indicator_id INTEGER REFERENCES indicators(id),
    factor_id INTEGER REFERENCES emission_factors(id),
    activity_value REAL NOT NULL,
    activity_unit TEXT NOT NULL,
    factor_value REAL NOT NULL,
    factor_unit TEXT NOT NULL,
    result_kg_co2e REAL NOT NULL,
    quality TEXT NOT NULL CHECK (quality IN ('measured','estimated','simulated')),
    provenance_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS change_log (
    id INTEGER PRIMARY KEY,
    actor_id INTEGER REFERENCES users(id),
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    detail_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_change_log_entity ON change_log(entity_type, entity_id, id DESC);
"""


def database_path() -> Path:
    """Resolve and create the parent for the configured local database."""
    configured = os.environ.get("CIRCULAR_ECONOMY_DB")
    path = Path(configured).expanduser() if configured else DEFAULT_DATABASE
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def connect(path: str | Path | None = None) -> sqlite3.Connection:
    """Open a connection with integrity, concurrency, and row mapping enabled."""
    target = Path(path) if path else database_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(target, timeout=8.0, isolation_level=None)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 8000")
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA synchronous = NORMAL")
    return connection


@contextmanager
def transaction(connection: sqlite3.Connection, immediate: bool = True) -> Iterator[sqlite3.Connection]:
    """Run a transaction that either commits completely or rolls back."""
    connection.execute("BEGIN IMMEDIATE" if immediate else "BEGIN")
    try:
        yield connection
    except Exception:
        connection.rollback()
        raise
    else:
        connection.commit()


def initialize(path: str | Path | None = None) -> None:
    """Create the schema idempotently and reject databases from newer versions."""
    with closing(connect(path)) as connection:
        current = int(connection.execute("PRAGMA user_version").fetchone()[0])
        if current > SCHEMA_VERSION:
            raise RuntimeError(f"database schema {current} is newer than this app supports")
        connection.executescript(SCHEMA)
        connection.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")


def row_dict(row: sqlite3.Row | None) -> dict | None:
    """Convert one optional SQLite row into a JSON-ready mapping."""
    return dict(row) if row is not None else None
