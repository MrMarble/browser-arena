import argparse
import itertools
import json
import sys
import time
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path

from . import report, runner, server

EXTERNAL_PAUSE = 10  # seconds between visits to external websites


def select(available: dict, wanted: list[str] | None, kind: str) -> list[str]:
    if not wanted:
        return list(available)
    if unknown := [w for w in wanted if w not in available]:
        sys.exit(f"unknown {kind}: {', '.join(unknown)}")
    return wanted


def select_modes(supported: list[str], wanted: str | None) -> list[str]:
    if wanted is None:
        return ["headed"] if "headed" in supported else supported
    return [m for m in supported if wanted in ("all", m)]


def positive(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be 1 or greater")
    return number


def serve_manually(port: int) -> None:
    def report(test: str, signals: dict) -> str:
        reasons = runner.judge(test, signals)
        verdict = f"detected: {'; '.join(reasons)}" if reasons else "human"
        print(f"{test:<22} {verdict}")
        return verdict

    server.Handler.report = staticmethod(report)
    print(f"open http://localhost:{port}/ (Ctrl+C to stop)")
    with server.ThreadingHTTPServer(("127.0.0.1", port), server.Handler) as httpd, suppress(KeyboardInterrupt):
        httpd.serve_forever()


def read_results(files: list[Path]) -> list[dict]:
    files = files or sorted((runner.ROOT / "results").glob("*.json"))[-1:]
    if not files:
        sys.exit("no results yet: run `arena run` first")
    return [result for file in sorted(files) for result in json.loads(file.read_text())]


def print_report(files: list[Path]) -> None:
    print(report.markdown(report.collect(read_results(files))))


def main() -> None:
    parser = argparse.ArgumentParser(prog="arena")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="list connectors and tests")
    build = commands.add_parser("build", help="build the images")
    build.add_argument("-c", "--connector", action="append")
    run = commands.add_parser("run", help="run the tests")
    run.add_argument("-c", "--connector", action="append")
    run.add_argument("-t", "--test", action="append")
    run.add_argument("-b", "--browser", action="append")
    run.add_argument(
        "--mode",
        choices=["headed", "headless", "all"],
        help="default: headed (on Xvfb), or headless for connectors that only support it",
    )
    run.add_argument("--runs", type=positive, default=1, help="runs per test (default: 1)")
    run.add_argument("--external", action="store_true", help="also visit the external websites")
    ranking = commands.add_parser("report", help="ranking from the results of previous runs")
    ranking.add_argument("files", nargs="*", type=Path, help="result files (default: the latest one)")
    website = commands.add_parser("site", help="static website with the ranking")
    website.add_argument("files", nargs="*", type=Path, help="result files (default: the latest one)")
    website.add_argument("--out", type=Path, default=runner.ROOT / "docs", help="default: docs/")
    serve = commands.add_parser("serve", help="manual mode: open the tests in your own browser")
    serve.add_argument("--port", type=positive, default=8000)
    args = parser.parse_args()

    if args.command == "serve":
        return serve_manually(args.port)
    if args.command == "report":
        return print_report(args.files)
    if args.command == "site":
        report.site(read_results(args.files), args.out)
        print(f"website written to {args.out}")
        return

    connectors, tests = runner.load_connectors(), runner.load_tests()

    if args.command == "list":
        for name, manifest in connectors.items():
            print(f"connector {name}: {', '.join(manifest['browsers'])}")
        print("tests:", ", ".join(tests))
        return

    selected = select(connectors, args.connector, "connector")
    if args.command == "build":
        runner.build(selected)
        return

    selected_tests = select(tests, args.test, "test")
    if not (args.external or args.test):
        selected_tests = [t for t in selected_tests if "url" not in tests[t]]
    known = dict.fromkeys(b for manifest in connectors.values() for b in manifest["browsers"])
    browsers = select(known, args.browser, "browser")
    results = []
    with runner.test_server() as server:
        for connector in selected:
            modes = select_modes(connectors[connector]["modes"], args.mode)
            supported = [b for b in connectors[connector]["browsers"] if b in browsers]
            for test, browser, mode in itertools.product(selected_tests, supported, modes):
                for attempt in range(1, max(args.runs, tests[test].get("runs", 1)) + 1):
                    result = runner.run_test(server, connector, test, tests[test], browser, mode)
                    results.append(result | {"attempt": attempt})
                    if result["external"]:
                        time.sleep(EXTERNAL_PAUSE)
                    detail = result.get("error") or "; ".join(result.get("reasons", []))
                    print(
                        f"{connector:<12} {browser:<9} {mode:<9} {test:<22} {result['verdict']}"
                        + (f"  ({detail})" if detail else "")
                    )

    if not results:
        sys.exit("nothing to run")
    output = runner.ROOT / "results" / f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(results, indent=2))
    print(f"\nresults: {output.relative_to(runner.ROOT)}")
    # `detected` is a valid result; only an execution failure breaks CI.
    sys.exit(1 if any(r["verdict"] == "error" and not r["external"] for r in results) else 0)
