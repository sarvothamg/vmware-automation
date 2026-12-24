"""Local loopback-only REST API for the offline VM migration readiness lab.

Uses only the Python standard library and binds exclusively to 127.0.0.1.
No live vCenter connections, credentials, or paid external LLM APIs are used.
"""
import argparse
import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from migration_lab.advisor import generate_migration_plan
from migration_lab.readiness import assess

MAX_BODY_BYTES = 1024 * 1024  # 1 MiB safety limit
API_VERSION = "1.0.0"

OPENAPI_SPEC = {
    "openapi": "3.1.0",
    "info": {
        "title": "Offline VM Migration Readiness Lab API",
        "version": API_VERSION,
        "description": "Local loopback-only simulator for fictional VM migration preflight checks and deterministic triage recommendations.",
    },
    "paths": {
        "/health": {
            "get": {
                "summary": "Service health check",
                "responses": {"200": {"description": "Service is healthy"}},
            }
        },
        "/api/v1/openapi.json": {
            "get": {
                "summary": "Return OpenAPI schema",
                "responses": {"200": {"description": "OpenAPI JSON document"}},
            }
        },
        "/api/v1/assess": {
            "post": {
                "summary": "Run deterministic readiness assessment on fictional inventory JSON",
                "responses": {
                    "200": {"description": "Assessment report"},
                    "400": {"description": "Invalid JSON or inventory schema"},
                    "413": {"description": "Payload exceeds 1 MiB limit"},
                },
            }
        },
        "/api/v1/advise": {
            "post": {
                "summary": "Run readiness assessment plus risk scoring, wave grouping, and remediation plan",
                "responses": {
                    "200": {"description": "Advisory migration plan"},
                    "400": {"description": "Invalid JSON or inventory schema"},
                    "413": {"description": "Payload exceeds 1 MiB limit"},
                },
            }
        },
    },
}


def make_handler():
    class ReadinessHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A002
            # Silence default request logging in automated tests and keep output clean.
            return

        def _send_json(self, status: HTTPStatus, payload: dict, close_connection: bool = False) -> None:
            encoded = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(status.value)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.send_header("X-Content-Type-Options", "nosniff")
            if close_connection:
                self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(encoded)

        def _read_json_body(self) -> tuple[dict | None, tuple[HTTPStatus, dict] | None]:
            content_length_raw = self.headers.get("Content-Length")
            if content_length_raw is None:
                return None, (HTTPStatus.BAD_REQUEST, {"error": "Missing Content-Length header"})
            try:
                content_length = int(content_length_raw)
            except ValueError:
                return None, (HTTPStatus.BAD_REQUEST, {"error": "Invalid Content-Length header"})
            if content_length < 0:
                return None, (HTTPStatus.BAD_REQUEST, {"error": "Negative Content-Length header"})
            if content_length > MAX_BODY_BYTES:
                return None, (HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "Payload exceeds 1 MiB limit"})
            raw = self.rfile.read(content_length)
            try:
                parsed = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                return None, (HTTPStatus.BAD_REQUEST, {"error": f"Invalid JSON: {exc}"})
            return parsed, None

        def do_GET(self):  # noqa: N802
            if self.path == "/health":
                self._send_json(
                    HTTPStatus.OK,
                    {"status": "ok", "version": API_VERSION, "mode": "offline-loopback-lab"},
                )
                return
            if self.path == "/api/v1/openapi.json":
                self._send_json(HTTPStatus.OK, OPENAPI_SPEC)
                return
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Route not found"})

        def do_POST(self):  # noqa: N802
            if self.path not in ("/api/v1/assess", "/api/v1/advise"):
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Route not found"})
                return
            payload, error = self._read_json_body()
            if error is not None:
                status, body = error
                self._send_json(
                    status,
                    body,
                    close_connection=(status == HTTPStatus.REQUEST_ENTITY_TOO_LARGE),
                )
                return
            try:
                if self.path == "/api/v1/assess":
                    result = assess(payload)
                else:
                    result = generate_migration_plan(payload)
            except (ValueError, KeyError, TypeError) as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"Invalid inventory: {exc}"})
                return
            self._send_json(HTTPStatus.OK, result)

    return ReadinessHandler


def create_server(host: str = "127.0.0.1", port: int = 8080) -> ThreadingHTTPServer:
    if host not in ("127.0.0.1", "localhost"):
        raise ValueError("Refusing to bind outside loopback (127.0.0.1 or localhost).")
    return ThreadingHTTPServer((host, port), make_handler())


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1", choices=("127.0.0.1", "localhost"))
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args(argv)
    server = create_server(host=args.host, port=args.port)
    print(f"Serving offline migration readiness API on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
