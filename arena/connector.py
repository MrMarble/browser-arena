"""Base class for Python connectors. No external dependencies."""

import json
import os
import sys

from arena.usage import Usage

PROTOCOL_VERSION = 1
OPERATIONS = ("launch", "goto", "click", "type", "wait", "text", "html", "close")


class Unsupported(Exception):
    pass


class Connector:
    """Any operation the subclass does not define is answered with `unsupported`."""

    name = ""

    def library_version(self) -> str:
        raise NotImplementedError

    def serve(self) -> None:
        # The real stdout is reserved for the protocol; any print goes to stderr.
        out = os.fdopen(os.dup(1), "w")
        os.dup2(2, 1)
        sys.stdout = sys.stderr

        self.usage = Usage()
        for line in sys.stdin:
            request = json.loads(line)
            reply = {"id": request["id"], "ok": True}
            try:
                reply["result"] = self._dispatch(request["op"], request.get("args", {}))
            except Unsupported:
                reply.update(ok=False, error="unsupported")
            except Exception as exc:
                reply.update(ok=False, error=f"{type(exc).__name__}: {exc}")
            out.write(json.dumps(reply) + "\n")
            out.flush()

    def _dispatch(self, op: str, args: dict):
        if op == "hello":
            return {
                "protocol": PROTOCOL_VERSION,
                "name": self.name,
                "library_version": self.library_version(),
                "operations": [o for o in OPERATIONS if hasattr(self, o)],
            }
        if op == "metrics":
            return self.usage.read()
        handler = getattr(self, op, None) if op in OPERATIONS else None
        if handler is None:
            raise Unsupported
        return handler(**args)
