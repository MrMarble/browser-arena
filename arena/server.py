"""Test server: serves the pages and stores the signals they send."""

import json
import re
import uuid
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

SUITE = Path(__file__).resolve().parents[1] / "suite"
NAME = re.compile(r"^[a-z0-9-]+$")
SCRIPT = re.compile(r"^[a-z0-9-]+/[a-z0-9.-]+\.js$")
MAX_BODY = 1 << 20

signals: dict[str, dict] = {}
page_headers: dict[str, tuple[str, dict]] = {}  # run -> (test name, headers of the page request)


class Handler(BaseHTTPRequestHandler):
    # Manual mode sets this to show the verdict on the page: (test name, signals) -> text.
    report: Callable[[str, dict], str] | None = None

    def do_GET(self):
        url = urlsplit(self.path)
        kind, _, name = url.path.strip("/").partition("/")
        if not kind:
            return self._send(200, index().encode(), "text/html; charset=utf-8")
        if kind == "health":
            return self._send(200, b"ok", "text/plain")
        if kind == "t" and NAME.match(name):
            page = SUITE / name / "page.html"
            if page.is_file():
                run = url.query.removeprefix("run=")
                page_headers[run] = (name, {key.lower(): value for key, value in self.headers.items()})
                return self._send(200, page.read_bytes(), "text/html; charset=utf-8")
        if kind == "t" and SCRIPT.match(name) and (SUITE / name).is_file():
            return self._send(200, (SUITE / name).read_bytes(), "text/javascript; charset=utf-8")
        if kind == "result" and name in signals:
            return self._send(200, json.dumps(signals[name]).encode(), "application/json")
        self._send(404, b"not found", "text/plain")

    def do_POST(self):
        kind, _, run = urlsplit(self.path).path.strip("/").partition("/")
        length = int(self.headers.get("Content-Length", 0))
        if kind != "signals" or not NAME.match(run) or not 0 < length <= MAX_BODY:
            return self._send(400, b"bad request", "text/plain")
        test, headers = page_headers.get(run, ("", {}))
        signals[run] = json.loads(self.rfile.read(length)) | {"headers": headers}
        reply = self.report(test, signals[run]) if self.report else "sent"
        self._send(200, reply.encode(), "text/plain; charset=utf-8")

    def _send(self, status: int, body: bytes, content_type: str):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def index() -> str:
    """Links to every test, each with a new run id."""
    links = "".join(
        f'<li><a href="/t/{p.parent.name}?run={uuid.uuid4().hex}">{p.parent.name}</a></li>'
        for p in sorted(SUITE.glob("*/page.html"))
    )
    return f"<!doctype html><meta charset=utf-8><title>arena</title><ul>{links}</ul>"


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
