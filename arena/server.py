"""Test server: serves the pages and stores the signals they send."""

import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

SUITE = Path(__file__).resolve().parents[1] / "suite"
NAME = re.compile(r"^[a-z0-9-]+$")
MAX_BODY = 1 << 20

signals: dict[str, dict] = {}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        kind, _, name = urlsplit(self.path).path.strip("/").partition("/")
        if kind == "health":
            return self._send(200, b"ok", "text/plain")
        if kind == "t" and NAME.match(name):
            page = SUITE / name / "page.html"
            if page.is_file():
                return self._send(200, page.read_bytes(), "text/html; charset=utf-8")
        if kind == "result" and name in signals:
            return self._send(200, json.dumps(signals[name]).encode(), "application/json")
        self._send(404, b"not found", "text/plain")

    def do_POST(self):
        kind, _, run = urlsplit(self.path).path.strip("/").partition("/")
        length = int(self.headers.get("Content-Length", 0))
        if kind != "signals" or not NAME.match(run) or not 0 < length <= MAX_BODY:
            return self._send(400, b"bad request", "text/plain")
        signals[run] = json.loads(self.rfile.read(length))
        self._send(204, b"", "text/plain")

    def _send(self, status: int, body: bytes, content_type: str):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
