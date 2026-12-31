"""Start containers, run the steps of a test and get the verdict."""

import json
import queue
import re
import runpy
import subprocess
import threading
import time
import urllib.error
import urllib.request
import uuid
from contextlib import contextmanager, suppress
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "suite"
CONNECTORS = ROOT / "connectors"
BASE_IMAGE = "arena-base"
SERVER_IMAGE = "arena-server"
LAUNCH_TIMEOUT = 60
PERFORMANCE = "performance"  # category of the tests that measure instead of judging
IP_ADDRESS = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b|\b(?:[0-9a-f]{1,4}:){3,}[0-9a-f:]+", re.IGNORECASE)


class ConnectorError(Exception):
    pass


def judge(test_name: str, signals: dict) -> list[str]:
    """Reasons why the test rule flags these signals. Empty means `human`."""
    rule = SUITE / test_name / "rule.py"
    if rule.is_file():
        return runpy.run_path(str(rule))["check"](signals)
    return judge_page(load_tests()[test_name], signals["text"], signals.get("html", ""))


def judge_page(test: dict, text: str, html: str) -> list[str]:
    """For external sites: look for the marks of the block page, then for those of the real one.

    `served` and `blocked` are searched in the visible text, `served_html` and `blocked_html` in the source.
    """
    sources = (("", text), ("_html", html))
    if blocked := [m for suffix, source in sources for m in test.get(f"blocked{suffix}", []) if m in source]:
        return [f"block page: {blocked[0]}"]
    if not text.strip() and test.get("blocked_if_empty"):
        return ["empty block page"]
    if any(m in source for suffix, source in sources for m in test.get(f"served{suffix}", [])):
        return []
    raise ValueError("unrecognised page")


def excerpt(text: str) -> str:
    """Start of a page, to debug verdicts. IP addresses are removed, as results are meant to be published."""
    return redact(" ".join(text.split()))[:200]


def redact(text: str) -> str:
    return IP_ADDRESS.sub("[ip]", text)


def image_name(connector: str) -> str:
    return f"arena-{connector}"


def load_tests() -> dict[str, dict]:
    return {p.parent.name: yaml.safe_load(p.read_text()) for p in sorted(SUITE.glob("*/test.yaml"))}


def load_connectors() -> dict[str, dict]:
    return {p.parent.name: yaml.safe_load(p.read_text()) for p in sorted(CONNECTORS.glob("*/connector.yaml"))}


def docker(*args: str) -> str:
    done = subprocess.run(["docker", *args], capture_output=True, text=True)
    if done.returncode:
        raise ConnectorError(done.stderr.strip())
    return done.stdout.strip()


def build(connectors: list[str], registry: str | None = None, push: bool = False, rebuild: bool = False) -> None:
    """Build the base and server images and those of the connectors.

    With a registry, its images are the build cache: unchanged layers are downloaded instead of built.
    """
    options = {"registry": registry, "push": push, "rebuild": rebuild}
    docker_build(BASE_IMAGE, ROOT / "docker", "-f", ROOT / "docker/base.Dockerfile", **options)
    # Images take the `arena` package from a named context, as their last layer.
    arena = ("--build-context", f"arena={ROOT / 'arena'}")
    docker_build(SERVER_IMAGE, ROOT / "docker", "-f", ROOT / "docker/server.Dockerfile", *arena, **options)
    for name in connectors:
        docker_build(image_name(name), CONNECTORS / name, *arena, **options)


def docker_build(image: str, context: Path, *args: str | Path, registry: str | None, push: bool, rebuild: bool) -> None:
    cache: list[str] = ["--no-cache", "--pull"] if rebuild else []
    if registry:
        remote = f"{registry}/{image}"
        # The inline cache is what lets a later build reuse the layers of the pushed image.
        cache += ["-t", remote, "--build-arg", "BUILDKIT_INLINE_CACHE=1"]
        if not rebuild:
            cache += ["--cache-from", remote]
    subprocess.run(["docker", "build", "-t", image, *cache, *args, context], check=True)
    if registry and push:
        subprocess.run(["docker", "push", remote], check=True)


class Server:
    def __init__(self, container: str, url: str):
        self.container = container
        self.url = url  # reachable from the host

    def signals(self, run: str) -> dict | None:
        try:
            with urllib.request.urlopen(f"{self.url}/result/{run}", timeout=5) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            raise


@contextmanager
def test_server():
    name = f"arena-server-{uuid.uuid4().hex[:8]}"
    docker(
        "run",
        "-d",
        "--rm",
        "--name",
        name,
        "-p",
        "127.0.0.1::8000",
        "-v",
        f"{SUITE}:/opt/arena/suite:ro",
        SERVER_IMAGE,
    )
    try:
        url = "http://" + docker("port", name, "8000/tcp").splitlines()[0]
        deadline = time.monotonic() + 20
        while True:
            try:
                urllib.request.urlopen(f"{url}/health", timeout=1).close()
                break
            except OSError:
                if time.monotonic() > deadline:
                    raise ConnectorError("the test server did not start") from None
                time.sleep(0.2)
        yield Server(name, url)
    finally:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)


class ConnectorProcess:
    def __init__(self, connector: str, server: Server):
        self.name = f"arena-{connector}-{uuid.uuid4().hex[:8]}"
        self.process = subprocess.Popen(
            [
                "docker",
                "run",
                "-i",
                "--rm",
                "--init",
                "--shm-size=1g",
                "--name",
                self.name,
                "--network",
                f"container:{server.container}",
                image_name(connector),
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
        assert self.process.stdin and self.process.stdout  # both are pipes
        self.stdin, self.stdout = self.process.stdin, self.process.stdout
        self.lines: queue.Queue[str] = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()
        self.next_id = 0

    def _read(self):
        for line in self.stdout:
            self.lines.put(line)
        self.lines.put("")

    def call(self, op: str, timeout: float, **args):
        self.next_id += 1
        try:
            self.stdin.write(json.dumps({"id": self.next_id, "op": op, "args": args}) + "\n")
            self.stdin.flush()
            line = self.lines.get(timeout=timeout)
        except queue.Empty:
            raise ConnectorError(f"{op}: timeout") from None
        except BrokenPipeError:
            line = ""
        if not line:
            raise ConnectorError(f"{op}: the connector exited")
        reply = json.loads(line)
        if reply["id"] != self.next_id:
            raise ConnectorError(f"{op}: out-of-order reply")
        if not reply["ok"]:
            raise ConnectorError(reply["error"])
        return reply.get("result")

    def stop(self):
        subprocess.run(["docker", "rm", "-f", self.name], capture_output=True)
        self.process.wait(timeout=30)


def wait_for_signals(server: Server, run: str, timeout: float) -> dict:
    deadline = time.monotonic() + timeout
    while (signals := server.signals(run)) is None:
        if time.monotonic() > deadline:
            raise ConnectorError("no signals received from the page")
        time.sleep(0.2)
    return signals


def run_test(server: Server, connector: str, test_name: str, test: dict, browser: str, mode: str) -> dict:
    """Run a test once, with a fresh container and browser."""
    run = uuid.uuid4().hex
    timeout = test.get("timeout", 15)
    external = "url" in test
    page = test["url"] if external else f"http://localhost:8000/t/{test_name}?run={run}"
    result = {
        "connector": connector,
        "test": test_name,
        "category": test["category"],
        "browser": browser,
        "mode": mode,
        "external": external,
    }
    process = ConnectorProcess(connector, server)
    try:
        result["library_version"] = process.call("hello", LAUNCH_TIMEOUT)["library_version"]
        started = time.monotonic()
        result.update(process.call("launch", LAUNCH_TIMEOUT, headless=mode == "headless", browser=browser) or {})
        metrics = {"launch_seconds": round(time.monotonic() - started, 2)}
        for step in test["steps"]:
            ((op, value),) = step.items()
            args = dict(value) if isinstance(value, dict) else {"url" if op == "goto" else "selector": value}
            if args.get("url") == "$page":
                args["url"] = page
            process.call(op, timeout, **args)
        if external:
            text = process.call("text", timeout, selector="body")
            signals = {"text": text, "html": process.call("html", timeout)}
            result["excerpt"] = excerpt(text)
        else:
            try:
                signals = wait_for_signals(server, run, timeout)
            except ConnectorError:
                if test["category"] != PERFORMANCE:
                    raise
                raise ConnectorError("unsupported") from None  # the engine cannot finish the workload
        with suppress(ConnectorError):  # a connector may not implement `metrics`
            metrics |= process.call("metrics", timeout) or {}
        result["metrics"] = metrics
        process.call("close", timeout)
        if test["category"] == PERFORMANCE:
            result["verdict"] = "measured"
        else:
            reasons = judge(test_name, signals)
            result.update(verdict="detected" if reasons else "human", reasons=reasons)
        if not external:
            result["signals"] = signals
    except ConnectorError as exc:
        result.update(verdict="unsupported" if str(exc) == "unsupported" else "error", error=str(exc))
    except Exception as exc:
        result.update(verdict="error", error=f"{type(exc).__name__}: {exc}")
    finally:
        process.stop()
    return result
