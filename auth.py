"""Password verification and short-lived local browser sessions."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone

from database import transaction
from domain import AuthorizationError, require_text


PASSWORD_ITERATIONS = 310_000
SESSION_HOURS = 8


def utc_now() -> datetime:
    """Return a timezone-aware UTC timestamp for durable records."""
    return datetime.now(timezone.utc).replace(microsecond=0)


def timestamp(value: datetime | None = None) -> str:
    """Serialize a timestamp in an unambiguous UTC representation."""
    instant = value or utc_now()
    return instant.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def password_record(password: str, salt: str | None = None) -> tuple[str, str]:
    """Derive a salted PBKDF2 digest; the returned tuple is safe to persist."""
    secret = require_text(password, "password", 200)
    if len(secret) < 12:
        raise ValueError("password must contain at least 12 characters")
    salt_value = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", secret.encode("utf-8"), bytes.fromhex(salt_value), PASSWORD_ITERATIONS
    ).hex()
    return digest, salt_value


def password_matches(candidate: str, expected_hash: str, salt: str) -> bool:
    """Compare a candidate password in constant time after the same KDF work."""
    try:
        derived, _ = password_record(candidate, salt)
    except (TypeError, ValueError):
        # Use a dummy derivation for malformed values to reduce timing signals.
        hashlib.pbkdf2_hmac("sha256", b"invalid", bytes.fromhex("0" * 32), PASSWORD_ITERATIONS)
        return False
    return hmac.compare_digest(derived, expected_hash)


def token_digest(token: str) -> str:
    """Hash browser bearer material before storing it in SQLite."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def prune_expired_sessions(connection: sqlite3.Connection, now: datetime | None = None) -> int:
    """Delete expired session rows and return the number removed.

    This maintenance operation is safe to run repeatedly.  It never exposes
    bearer tokens, and it uses the same serialized UTC comparison used by
    session creation and resolution.
    """
    instant = now or utc_now()
    with transaction(connection):
        cursor = connection.execute(
            "DELETE FROM sessions WHERE expires_at <= ?", (timestamp(instant),)
        )
    return cursor.rowcount


def create_session(connection: sqlite3.Connection, user_id: int) -> dict[str, str]:
    """Create a random session and CSRF token; only their hashes are persisted."""
    session_token = secrets.token_urlsafe(40)
    csrf_token = secrets.token_urlsafe(32)
    now = utc_now()
    expires = now + timedelta(hours=SESSION_HOURS)
    with transaction(connection):
        connection.execute("DELETE FROM sessions WHERE expires_at <= ?", (timestamp(now),))
        connection.execute(
            "INSERT INTO sessions(token_hash,user_id,csrf_hash,created_at,expires_at) VALUES(?,?,?,?,?)",
            (token_digest(session_token), user_id, token_digest(csrf_token), timestamp(now), timestamp(expires)),
        )
    return {"session_token": session_token, "csrf_token": csrf_token, "expires_at": timestamp(expires)}


def authenticate(connection: sqlite3.Connection, login: str, password: str) -> dict | None:
    """Look up an enabled account without revealing whether the login exists."""
    normalized_login = require_text(login, "login", 80)
    user = connection.execute(
        "SELECT id,login,display_name,role,password_hash,salt,enabled FROM users WHERE login=? COLLATE NOCASE",
        (normalized_login,),
    ).fetchone()
    if user is None:
        # Match the normal password path cost when the account name is unknown.
        password_matches(password, "0" * 64, "0" * 32)
        return None
    if not user["enabled"] or not password_matches(password, user["password_hash"], user["salt"]):
        return None
    return {"id": user["id"], "login": user["login"], "name": user["display_name"], "role": user["role"]}


def resolve_session(connection: sqlite3.Connection, session_token: str | None, csrf_token: str | None = None,
                    require_csrf: bool = False) -> dict | None:
    """Resolve a live session and optionally validate its anti-CSRF proof."""
    if not session_token:
        return None
    row = connection.execute(
        "SELECT s.user_id,s.csrf_hash,s.expires_at,u.login,u.display_name,u.role,u.enabled "
        "FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=?",
        (token_digest(session_token),),
    ).fetchone()
    if row is None or not row["enabled"] or row["expires_at"] <= timestamp():
        if row is not None:
            connection.execute("DELETE FROM sessions WHERE token_hash=?", (token_digest(session_token),))
        return None
    if require_csrf:
        if not csrf_token or not hmac.compare_digest(token_digest(csrf_token), row["csrf_hash"]):
            raise AuthorizationError("valid CSRF token required")
    return {"id": row["user_id"], "login": row["login"], "name": row["display_name"], "role": row["role"]}


def revoke_session(connection: sqlite3.Connection, session_token: str | None) -> None:
    """Revoke the active browser session during logout."""
    if session_token:
        connection.execute("DELETE FROM sessions WHERE token_hash=?", (token_digest(session_token),))


def revoke_other_sessions(connection: sqlite3.Connection, user_id: int, active_token: str | None) -> int:
    """Revoke every session for an account except its current browser session."""
    active_hash = token_digest(active_token) if active_token else None
    with transaction(connection):
        if active_hash:
            cursor = connection.execute(
                "DELETE FROM sessions WHERE user_id=? AND token_hash<>?", (user_id, active_hash)
            )
        else:
            cursor = connection.execute("DELETE FROM sessions WHERE user_id=?", (user_id,))
    return cursor.rowcount


def require_user(user: dict | None) -> dict:
    """Fail closed when a route is accidentally called without authentication."""
    if user is None:
        raise AuthorizationError("authentication required")
    return user


def role_description(role: str) -> str:
    """Human-readable role description used by the login screen."""
    descriptions = {
        "admin": "Workspace administrator",
        "manager": "Sustainability data manager",
        "reviewer": "Evidence reviewer",
        "analyst": "Data capture and scenario analyst",
        "viewer": "Read-only reporting user",
    }
    if role not in descriptions:
        raise AuthorizationError("unknown role")
    return descriptions[role]
