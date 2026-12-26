"""Tests for password digests, browser sessions, expiry, and CSRF binding."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import auth
from auth import (authenticate, create_session, password_matches, password_record, prune_expired_sessions,
                  resolve_session, revoke_other_sessions, revoke_session, token_digest)
from database import connect, initialize
from domain import AuthorizationError


class AuthenticationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.iterations = patch.object(auth, "PASSWORD_ITERATIONS", 1500)
        cls.iterations.start()

    @classmethod
    def tearDownClass(cls):
        cls.iterations.stop()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "auth.sqlite3"
        initialize(self.path)
        self.db = connect(self.path)
        digest, salt = password_record("Long enough demo secret!2026")
        self.user_id = self.db.execute(
            "INSERT INTO users(login,display_name,role,password_hash,salt,created_at) VALUES(?,?,?,?,?,?)",
            ("alice", "Alice Example", "analyst", digest, salt, "2026-01-01T00:00:00Z"),
        ).lastrowid

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def test_password_records_use_random_salts_and_salted_digests(self):
        first_hash, first_salt = password_record("Long enough demo secret!2026")
        second_hash, second_salt = password_record("Long enough demo secret!2026")
        self.assertNotEqual(first_salt, second_salt)
        self.assertNotEqual(first_hash, second_hash)
        self.assertEqual(len(first_hash), 64)
        self.assertEqual(len(first_salt), 32)
        self.assertTrue(password_matches("Long enough demo secret!2026", first_hash, first_salt))
        self.assertFalse(password_matches("incorrect secret", first_hash, first_salt))

    def test_short_passwords_are_rejected_before_persistence(self):
        for candidate in ("", "short", "12345678901"):
            with self.subTest(length=len(candidate)), self.assertRaises(ValueError):
                password_record(candidate)
        with self.assertRaises(ValueError):
            password_record("x" * 201)

    def test_login_is_case_insensitive_but_password_is_exact(self):
        user = authenticate(self.db, "ALICE", "Long enough demo secret!2026")
        self.assertEqual(user["id"], self.user_id)
        self.assertEqual(user["role"], "analyst")
        self.assertIsNone(authenticate(self.db, "alice", "wrong password value"))
        self.assertIsNone(authenticate(self.db, "missing", "Long enough demo secret!2026"))
        self.assertIsNone(authenticate(self.db, "alice", "long enough demo secret!2026"))

    def test_enabled_flag_blocks_existing_credentials(self):
        self.db.execute("UPDATE users SET enabled=0 WHERE id=?", (self.user_id,))
        self.assertIsNone(authenticate(self.db, "alice", "Long enough demo secret!2026"))

    def test_session_tokens_are_random_and_only_hashes_are_stored(self):
        first = create_session(self.db, self.user_id)
        second = create_session(self.db, self.user_id)
        self.assertNotEqual(first["session_token"], second["session_token"])
        self.assertNotEqual(first["csrf_token"], second["csrf_token"])
        rows = self.db.execute("SELECT token_hash,csrf_hash,expires_at FROM sessions ORDER BY created_at").fetchall()
        self.assertEqual(len(rows), 2)
        self.assertNotIn(first["session_token"], [row["token_hash"] for row in rows])
        self.assertNotIn(first["csrf_token"], [row["csrf_hash"] for row in rows])
        self.assertEqual(rows[0]["token_hash"], token_digest(first["session_token"]))

    def test_live_session_resolves_minimal_user_profile(self):
        session = create_session(self.db, self.user_id)
        user = resolve_session(self.db, session["session_token"])
        self.assertEqual(user, {"id": self.user_id, "login": "alice", "name": "Alice Example", "role": "analyst"})
        self.assertNotIn("password_hash", user)

    def test_csrf_proof_is_required_and_compared_as_a_digest(self):
        session = create_session(self.db, self.user_id)
        resolved = resolve_session(self.db, session["session_token"], session["csrf_token"], require_csrf=True)
        self.assertEqual(resolved["id"], self.user_id)
        for token in (None, "wrong", session["session_token"]):
            with self.subTest(token=token is not None), self.assertRaises(AuthorizationError):
                resolve_session(self.db, session["session_token"], token, require_csrf=True)

    def test_expired_session_is_removed_and_cannot_authenticate(self):
        session = create_session(self.db, self.user_id)
        self.db.execute("UPDATE sessions SET expires_at='2000-01-01T00:00:00Z' WHERE token_hash=?",
                         (token_digest(session["session_token"]),))
        self.assertIsNone(resolve_session(self.db, session["session_token"]))
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM sessions").fetchone()[0], 0)

    def test_disabled_account_revokes_existing_session(self):
        session = create_session(self.db, self.user_id)
        self.db.execute("UPDATE users SET enabled=0 WHERE id=?", (self.user_id,))
        self.assertIsNone(resolve_session(self.db, session["session_token"]))

    def test_logout_revokes_only_matching_session(self):
        first = create_session(self.db, self.user_id)
        second = create_session(self.db, self.user_id)
        revoke_session(self.db, first["session_token"])
        self.assertIsNone(resolve_session(self.db, first["session_token"]))
        self.assertIsNotNone(resolve_session(self.db, second["session_token"]))
        revoke_session(self.db, None)
        self.assertIsNotNone(resolve_session(self.db, second["session_token"]))

    def test_session_creation_cleans_expired_rows_before_insert(self):
        self.db.execute(
            "INSERT INTO sessions(token_hash,user_id,csrf_hash,created_at,expires_at) VALUES(?,?,?,?,?)",
            ("expired-token-hash", self.user_id, "expired-csrf-hash", "2000-01-01T00:00:00Z", "2000-01-02T00:00:00Z"),
        )
        create_session(self.db, self.user_id)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM sessions").fetchone()[0], 1)

    def test_expiry_maintenance_removes_only_expired_rows_and_is_idempotent(self):
        live = create_session(self.db, self.user_id)
        self.db.execute(
            "INSERT INTO sessions(token_hash,user_id,csrf_hash,created_at,expires_at) VALUES(?,?,?,?,?)",
            ("old-token-hash", self.user_id, "old-csrf-hash", "2000-01-01T00:00:00Z", "2000-01-02T00:00:00Z"),
        )
        self.assertEqual(prune_expired_sessions(self.db), 1)
        self.assertEqual(prune_expired_sessions(self.db), 0)
        self.assertIsNotNone(resolve_session(self.db, live["session_token"]))

    def test_revoke_other_sessions_keeps_only_current_browser_and_scopes_user(self):
        active = create_session(self.db, self.user_id)
        other = create_session(self.db, self.user_id)
        digest, salt = password_record("Another long demo secret!2026")
        another_user = self.db.execute(
            "INSERT INTO users(login,display_name,role,password_hash,salt,created_at) VALUES(?,?,?,?,?,?)",
            ("bob", "Bob Example", "viewer", digest, salt, "2026-01-01T00:00:00Z"),
        ).lastrowid
        bob_session = create_session(self.db, another_user)
        self.assertEqual(revoke_other_sessions(self.db, self.user_id, active["session_token"]), 1)
        self.assertIsNotNone(resolve_session(self.db, active["session_token"]))
        self.assertIsNone(resolve_session(self.db, other["session_token"]))
        self.assertIsNotNone(resolve_session(self.db, bob_session["session_token"]))

    def test_revoke_other_sessions_without_current_token_ends_all_for_account(self):
        first = create_session(self.db, self.user_id)
        second = create_session(self.db, self.user_id)
        self.assertEqual(revoke_other_sessions(self.db, self.user_id, None), 2)
        self.assertIsNone(resolve_session(self.db, first["session_token"]))
        self.assertIsNone(resolve_session(self.db, second["session_token"]))


if __name__ == "__main__":
    unittest.main()
