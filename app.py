"""Local-only HTTP API and static web interface for the circular economy workspace."""

from __future__ import annotations

import json
import logging
import mimetypes
import os
import re
import sqlite3
import threading
import time
import uuid
from contextlib import closing
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from auth import authenticate, create_session, resolve_session, revoke_session, timestamp
from database import connect, initialize
from domain import AuthorizationError, ConflictError, NotFoundError, ValidationError, enforce_role
from reporting import export_report
from seed import seed_demo_data
from services import CircularEconomyService


ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
MAX_BODY_BYTES = 1_000_000
COOKIE_NAME = "circular_session"
LOG = logging.getLogger("circular_economy")
RESOURCE_NAMES = {"products", "facilities", "suppliers", "materials", "factors", "indicators", "evidence",
                  "scenarios", "certifications", "goals"}


class LoginThrottle:
    """Small in-memory failure budget suitable for a single loopback process."""

    def __init__(self, maximum: int = 10, window_seconds: int = 300):
        self.maximum = maximum
        self.window_seconds = window_seconds
        self.failures: dict[str, list[float]] = {}
        self.lock = threading.Lock()

    def allowed(self, key: str) -> bool:
        """Discard expired entries and check the caller's attempt budget."""
        now = time.monotonic()
        with self.lock:
            recent = [moment for moment in self.failures.get(key, []) if now - moment < self.window_seconds]
            self.failures[key] = recent
            return len(recent) < self.maximum

    def failed(self, key: str) -> None:
        """Record one failed attempt without keeping account names or passwords."""
        now = time.monotonic()
        with self.lock:
            recent = [moment for moment in self.failures.get(key, []) if now - moment < self.window_seconds]
            recent.append(now)
            self.failures[key] = recent

    def succeeded(self, key: str) -> None:
        """Reset the local source budget after a valid authentication."""
        with self.lock:
            self.failures.pop(key, None)


LOGIN_THROTTLE = LoginThrottle()


def api_error(status: int, message: str, request_id: str) -> dict[str, str]:
    """Use one predictable error envelope across routes."""
    return {"error": message, "request_id": request_id}


def local_host(host: str) -> bool:
    """Only accept browser Host values for loopback interfaces."""
    value = host.strip().lower()
    if value.startswith("[") and "]" in value:
        value = value[1:value.index("]")]
    elif value.count(":") == 1:
        value = value.rsplit(":", 1)[0]
    return value in {"localhost", "127.0.0.1", "::1"}


def validate_bind_host(host: str) -> str:
    """Reject deployment binds that would expose the unauthenticated local runtime."""
    if host not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("Refusing non-loopback bind. Put a reviewed TLS/authentication proxy in front first.")
    return host


class CircularHandler(BaseHTTPRequestHandler):
    """HTTP adapter that keeps validation and permissions in domain services."""

    server_version = "CircularEconomyLocal/1.0"
    sys_version = ""

    def log_message(self, format_string: str, *args: object) -> None:
        """Keep access logs useful while avoiding headers and request bodies."""
        LOG.info("client=%s request=%s", self.client_address[0], format_string % args)

    def _request_id(self) -> str:
        return uuid.uuid4().hex[:16]

    def _send(self, status: int, data: bytes, content_type: str,
              headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'")
        if headers:
            for name, value in headers.items():
                self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def _json(self, status: int, value: object, headers: dict[str, str] | None = None) -> None:
        payload = json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self._send(status, payload, "application/json; charset=utf-8", headers)

    def _error(self, status: int, message: str, request_id: str) -> None:
        self._json(status, api_error(status, message, request_id))

    def _cookie_token(self) -> str | None:
        raw = self.headers.get("Cookie", "")
        try:
            cookies = SimpleCookie()
            cookies.load(raw)
            morsel = cookies.get(COOKIE_NAME)
            return morsel.value if morsel else None
        except Exception:
            return None

    def _body(self) -> dict:
        if self.headers.get("Content-Type", "").split(";", 1)[0].lower() != "application/json":
            raise ValidationError("Content-Type must be application/json")
        raw_length = self.headers.get("Content-Length", "0")
        try:
            length = int(raw_length)
        except ValueError as error:
            raise ValidationError("Content-Length must be an integer") from error
        if length <= 0 or length > MAX_BODY_BYTES:
            raise ValidationError(f"request body must be between 1 and {MAX_BODY_BYTES} bytes")
        try:
            value = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ValidationError("request body must contain valid UTF-8 JSON") from error
        if not isinstance(value, dict):
            raise ValidationError("request JSON must be an object")
        return value

    def _same_origin(self) -> bool:
        origin = self.headers.get("Origin")
        if not origin:
            return True
        parsed = urlsplit(origin)
        return parsed.scheme in {"http", "https"} and parsed.netloc.lower() == self.headers.get("Host", "").lower()

    def _user(self, connection: sqlite3.Connection, csrf: bool = False) -> dict | None:
        raw_csrf = self.headers.get("X-CSRF-Token") if csrf else None
        user = resolve_session(connection, self._cookie_token(), raw_csrf, require_csrf=csrf)
        if csrf and user is None:
            raise AuthorizationError("authentication required")
        return user

    def _connection(self):
        return closing(connect())

    def _serve_static(self, relative: str) -> None:
        known = {"/": "index.html", "/index.html": "index.html", "/static/app.js": "app.js",
                 "/static/styles.css": "styles.css"}
        filename = known.get(relative)
        if filename is None:
            self._error(404, "not found", self._request_id())
            return
        file_path = STATIC / filename
        try:
            data = file_path.read_bytes()
        except OSError:
            self._error(404, "interface asset not found", self._request_id())
            return
        mime = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        charset = "; charset=utf-8" if mime.startswith(("text/", "application/javascript")) else ""
        self._send(HTTPStatus.OK, data, mime + charset)

    def do_GET(self) -> None:
        request_id = self._request_id()
        if not local_host(self.headers.get("Host", "")):
            self._error(HTTPStatus.FORBIDDEN, "loopback Host required", request_id)
            return
        parsed = urlsplit(self.path)
        if parsed.path in {"/", "/index.html", "/static/app.js", "/static/styles.css"}:
            self._serve_static(parsed.path)
            return
        if parsed.path == "/healthz":
            self._json(HTTPStatus.OK, {"status": "ok", "time": timestamp()})
            return
        try:
            with self._connection() as connection:
                service = CircularEconomyService(connection)
                if parsed.path == "/api/session":
                    user = self._user(connection)
                    csrf = None
                    if user:
                        csrf = uuid.uuid4().hex + uuid.uuid4().hex
                        from auth import token_digest
                        connection.execute("UPDATE sessions SET csrf_hash=? WHERE token_hash=?",
                                           (token_digest(csrf), token_digest(self._cookie_token() or "")))
                    self._json(HTTPStatus.OK, {"user": user, "csrf_token": csrf})
                    return
                if parsed.path == "/api/bootstrap":
                    user = self._user(connection)
                    enforce_role((user or {}).get("role", ""), "read")
                    self._json(HTTPStatus.OK, service.bootstrap(user))
                    return
                if parsed.path == "/api/organizations":
                    user = self._user(connection)
                    enforce_role((user or {}).get("role", ""), "read")
                    self._json(HTTPStatus.OK, service.organizations())
                    return
                parts = [unquote(part) for part in parsed.path.strip("/").split("/") if part]
                if len(parts) == 4 and parts[:2] == ["api", "products"] and parts[2].isdigit() and parts[3] in {"material-balance", "indicator-quality"}:
                    user = self._user(connection)
                    enforce_role((user or {}).get("role", ""), "report")
                    if parts[3] == "material-balance":
                        from material_balance import build_material_balance
                        result = build_material_balance(connection, int(parts[2]))
                    else:
                        from indicator_quality import analyze_product_indicators
                        query = parse_qs(parsed.query, keep_blank_values=True)
                        if any(len(query.get(key, [])) > 1 for key in ("period_start", "period_end")):
                            raise ValidationError("period parameters must appear at most once")
                        result = analyze_product_indicators(connection, int(parts[2]), query.get("period_start", [None])[0], query.get("period_end", [None])[0])
                    self._json(HTTPStatus.OK, result)
                    return
                if parsed.path == "/api/scenario-comparison":
                    user = self._user(connection)
                    enforce_role((user or {}).get("role", ""), "report")
                    query = parse_qs(parsed.query, keep_blank_values=True)
                    values = [query.get(key, []) for key in ("baseline", "alternative")]
                    if any(len(value) != 1 or not re.fullmatch(r"[1-9][0-9]*", value[0]) for value in values):
                        raise ValidationError("baseline and alternative must each be a positive scenario id")
                    from scenario_comparison import compare_scenarios
                    self._json(HTTPStatus.OK, compare_scenarios(service, user, int(values[0][0]), int(values[1][0])))
                    return
                if len(parts) == 3 and parts[:2] == ["api", "reports"]:
                    user = self._user(connection)
                    enforce_role((user or {}).get("role", ""), "report")
                    match = re.fullmatch(r"(product|scenario)-([1-9][0-9]*)", parts[2])
                    if not match:
                        raise NotFoundError("report not found")
                    kind, record_id = match.groups()
                    query = parse_qs(parsed.query)
                    output_format = query.get("format", ["json"])[0]
                    if kind == "product":
                        content_type, data, filename = export_report(service, kind, int(record_id), output_format)
                    elif kind == "scenario":
                        content_type, data, filename = export_report(service, kind, int(record_id), output_format)
                    else:
                        raise NotFoundError("report not found")
                    self._send(HTTPStatus.OK, data, content_type,
                               {"Content-Disposition": f'attachment; filename="{filename}"'})
                    return
                if len(parts) == 3 and parts[0:2] == ["api", "products"] and parts[2].isdigit():
                    user = self._user(connection)
                    enforce_role((user or {}).get("role", ""), "report")
                    self._json(HTTPStatus.OK, service.product_report(int(parts[2])))
                    return
                if len(parts) == 2 and parts[:1] == ["api"] and parts[1] in RESOURCE_NAMES:
                    user = self._user(connection)
                    enforce_role((user or {}).get("role", ""), "read")
                    self._json(HTTPStatus.OK, service.list_rows(parts[1]))
                    return
                self._error(HTTPStatus.NOT_FOUND, "not found", request_id)
        except ValidationError as error:
            self._error(HTTPStatus.BAD_REQUEST, str(error), request_id)
        except ConflictError as error:
            self._error(HTTPStatus.CONFLICT, str(error), request_id)
        except AuthorizationError as error:
            self._error(HTTPStatus.UNAUTHORIZED if "authentication" in str(error) else HTTPStatus.FORBIDDEN,
                        str(error), request_id)
        except NotFoundError as error:
            self._error(HTTPStatus.NOT_FOUND, str(error), request_id)
        except Exception:
            LOG.exception("request_id=%s method=GET path=%s", request_id, urlsplit(self.path).path)
            self._error(HTTPStatus.INTERNAL_SERVER_ERROR, "internal server error", request_id)

    def do_POST(self) -> None:
        request_id = self._request_id()
        if not local_host(self.headers.get("Host", "")):
            self._error(HTTPStatus.FORBIDDEN, "loopback Host required", request_id)
            return
        parsed = urlsplit(self.path)
        if not self._same_origin():
            self._error(HTTPStatus.FORBIDDEN, "same-origin request required", request_id)
            return
        try:
            body = self._body()
            with self._connection() as connection:
                if parsed.path == "/api/login":
                    key = str(self.client_address[0])
                    if not LOGIN_THROTTLE.allowed(key):
                        self._error(HTTPStatus.TOO_MANY_REQUESTS, "too many failed login attempts", request_id)
                        return
                    user = authenticate(connection, body.get("login", ""), body.get("password", ""))
                    if not user:
                        LOGIN_THROTTLE.failed(key)
                        self._error(HTTPStatus.UNAUTHORIZED, "invalid login or password", request_id)
                        return
                    LOGIN_THROTTLE.succeeded(key)
                    session = create_session(connection, user["id"])
                    cookie = f"{COOKIE_NAME}={session['session_token']}; Path=/; HttpOnly; SameSite=Strict; Max-Age=28800"
                    self._json(HTTPStatus.OK, {"user": user, "csrf_token": session["csrf_token"]},
                               {"Set-Cookie": cookie})
                    return
                user = self._user(connection, csrf=True)
                if parsed.path == "/api/logout":
                    revoke_session(connection, self._cookie_token())
                    expired = f"{COOKIE_NAME}=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0"
                    self._json(HTTPStatus.OK, {"ok": True}, {"Set-Cookie": expired})
                    return
                service = CircularEconomyService(connection)
                parts = [unquote(part) for part in parsed.path.strip("/").split("/") if part]
                created = None
                if parsed.path == "/api/products":
                    created = service.create_product(user, body)
                elif parsed.path == "/api/organizations":
                    created = service.create_organization(user, body)
                elif parsed.path == "/api/facilities":
                    created = service.create_facility(user, body)
                elif parsed.path == "/api/suppliers":
                    created = service.create_supplier(user, body)
                elif parsed.path == "/api/materials":
                    created = service.create_material(user, body)
                elif parsed.path == "/api/indicators":
                    created = service.create_indicator(user, body)
                elif parsed.path == "/api/evidence":
                    created = service.create_evidence(user, body)
                elif parsed.path == "/api/goals":
                    created = service.create_goal(user, body)
                elif parsed.path == "/api/certifications":
                    created = service.create_certification(user, body)
                elif len(parts) == 4 and parts[:2] == ["api", "products"] and parts[2].isdigit() and parts[3] == "materials":
                    created = service.add_product_material(user, int(parts[2]), body)
                elif len(parts) == 4 and parts[:2] == ["api", "products"] and parts[2].isdigit() and parts[3] == "scenarios":
                    created = service.create_scenario(user, {**body, "product_id": int(parts[2])})
                elif len(parts) == 4 and parts[:2] == ["api", "evidence"] and parts[2].isdigit() and parts[3] == "review":
                    created = service.review_evidence(user, int(parts[2]), body)
                else:
                    self._error(HTTPStatus.NOT_FOUND, "not found", request_id)
                    return
                self._json(HTTPStatus.CREATED, created)
        except ValidationError as error:
            self._error(HTTPStatus.BAD_REQUEST, str(error), request_id)
        except AuthorizationError as error:
            self._error(HTTPStatus.UNAUTHORIZED if "authentication" in str(error) else HTTPStatus.FORBIDDEN,
                        str(error), request_id)
        except NotFoundError as error:
            self._error(HTTPStatus.NOT_FOUND, str(error), request_id)
        except (ConflictError, sqlite3.IntegrityError) as error:
            self._error(HTTPStatus.CONFLICT, str(error), request_id)
        except (ValueError, TypeError) as error:
            self._error(HTTPStatus.BAD_REQUEST, str(error) or "invalid request", request_id)
        except Exception:
            LOG.exception("request_id=%s method=POST path=%s", request_id, parsed.path)
            self._error(HTTPStatus.INTERNAL_SERVER_ERROR, "internal server error", request_id)

    def do_OPTIONS(self) -> None:
        """Reject cross-origin preflights because the app deliberately has no CORS API."""
        self._error(HTTPStatus.METHOD_NOT_ALLOWED, "CORS is disabled", self._request_id())


class LocalServer(ThreadingHTTPServer):
    """Threaded HTTP server with address reuse and bounded worker threads."""

    daemon_threads = True
    request_queue_size = 32


def run_server(host: str = "127.0.0.1", port: int = 8765) -> None:
    """Initialize local storage and serve only on a loopback address."""
    try:
        validate_bind_host(host)
    except ValueError as error:
        raise SystemExit(str(error)) from error
    initialize()
    with closing(connect()) as connection:
        seed_demo_data(connection)
    logging.basicConfig(level=os.environ.get("CIRCULAR_LOG_LEVEL", "INFO").upper(),
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    server = LocalServer((host, port), CircularHandler)
    LOG.info("local sustainability workspace listening at http://%s:%s", host, port)
    try:
        server.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt:
        LOG.info("server shutdown requested")
    finally:
        server.server_close()


if __name__ == "__main__":
    bind = os.environ.get("CIRCULAR_BIND", "127.0.0.1")
    listen_port = int(os.environ.get("CIRCULAR_PORT", "8765"))
    run_server(bind, listen_port)
