import argparse
import json
import random
import sys
import time
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path

from . import report, runner, server

EXTERNAL_PAUSE = 10  # seconds between visits to external websites
LAST_VISIT: dict[str, float] = {}  # of the tests that set their own `interval`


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


def passed_local(results: list[dict]) -> set[tuple[str, str, str]]:
    """The entries with no failed local test. They are the only ones that visit websites."""
    passed: dict[tuple[str, str, str], bool] = {}
    for result in results:
        if result["category"] != runner.PERFORMANCE:  # it measures, it does not judge
            key = (result["connector"], result["browser"], result["mode"])
            passed[key] = passed.get(key, True) and result["verdict"] == "human"
    return {key for key, ok in passed.items() if ok}


def pace(name: str, test: dict) -> None:
    """Wait until the `interval` of a test has passed since its previous visit, for sites with a rate limit."""
    if "interval" not in test:
        return
    if name in LAST_VISIT and (wait := LAST_VISIT[name] + test["interval"] - time.monotonic()) > 0:
        print(f"waiting {wait:.0f} s for the rate limit of {name}")
        time.sleep(wait)
    LAST_VISIT[name] = time.monotonic()


def run_entry(server, entry: tuple[str, str, str], names: list[str], tests: dict, runs: int) -> list[dict]:
    connector, browser, mode = entry
    results = []
    for test in names:
        for attempt in range(1, max(runs, tests[test].get("runs", 1)) + 1):
            pace(test, tests[test])
            result = runner.run_test(server, connector, test, tests[test], browser, mode)
            results.append(result | {"attempt": attempt})
            if result["external"]:
                time.sleep(EXTERNAL_PAUSE)
            detail = result.get("error") or "; ".join(result.get("reasons", []))
            print(
                f"{connector:<12} {browser:<9} {mode:<9} {test:<22} {result['verdict']}"
                + (f"  ({detail})" if detail else "")
            )
    return results


def main() -> None:
    parser = argparse.ArgumentParser(prog="arena")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="list connectors and tests")
    build = commands.add_parser("build", help="build the images")
    build.add_argument("-c", "--connector", action="append")
    build.add_argument("--base", action="store_true", help="only the base and server images")
    build.add_argument("--registry", help="use the images in this registry as build cache, e.g. ghcr.io/owner/repo")
    build.add_argument("--push", action="store_true", help="push the built images to the registry")
    build.add_argument("--rebuild", action="store_true", help="build from scratch, to get newer browsers")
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
    run.add_argument(
        "--external",
        action="store_true",
        help="then visit the external websites with the entries that passed every local test",
    )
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
        if args.push and not args.registry:
            sys.exit("--push needs --registry")
        runner.build([] if args.base else selected, args.registry, args.push, args.rebuild)
        return

    selected_tests = select(tests, args.test, "test")
    local = [t for t in tests if "url" not in tests[t]]
    websites = [t for t in selected_tests if "url" in tests[t]]
    if args.external:
        # Every local test runs, whatever was selected: passing them all is what allows visiting websites.
        selected_tests = local
    elif not args.test:
        selected_tests = [t for t in selected_tests if "url" not in tests[t]]
    known = dict.fromkeys(b for manifest in connectors.values() for b in manifest["browsers"])
    browsers = select(known, args.browser, "browser")
    entries = [
        (connector, browser, mode)
        for connector in selected
        for browser in connectors[connector]["browsers"]
        if browser in browsers
        for mode in select_modes(connectors[connector]["modes"], args.mode)
    ]
    results = []
    with runner.test_server() as server:
        for entry in entries:
            results += run_entry(server, entry, selected_tests, tests, args.runs)
        if args.external:
            eligible = [e for e in entries if e in passed_local(results)]
            random.shuffle(eligible)  # no entry always gets the websites first
            print(f"\n{len(eligible)} of {len(entries)} entries passed every local test and visit the websites\n")
            for entry in eligible:
                results += run_entry(server, entry, websites, tests, args.runs)

    if not results:
        sys.exit("nothing to run")
    output = runner.ROOT / "results" / f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(results, indent=2))
    print(f"\nresults: {output.relative_to(runner.ROOT)}")
    # `detected` is a valid result; only an execution failure breaks CI.
    sys.exit(1 if any(r["verdict"] == "error" and not r["external"] for r in results) else 0)
