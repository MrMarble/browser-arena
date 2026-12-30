import argparse
import itertools
import json
import sys
from datetime import UTC, datetime

from . import runner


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
    args = parser.parse_args()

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
    known = dict.fromkeys(b for manifest in connectors.values() for b in manifest["browsers"])
    browsers = select(known, args.browser, "browser")
    results = []
    with runner.test_server() as server:
        for connector in selected:
            modes = select_modes(connectors[connector]["modes"], args.mode)
            supported = [b for b in connectors[connector]["browsers"] if b in browsers]
            for test, browser, mode in itertools.product(selected_tests, supported, modes):
                for attempt in range(1, args.runs + 1):
                    result = runner.run_test(server, connector, test, tests[test], browser, mode)
                    results.append(result | {"attempt": attempt})
                    print(
                        f"{connector:<12} {browser:<9} {mode:<9} {test:<22} {result['verdict']}"
                        + (f"  ({result['error']})" if "error" in result else "")
                    )

    if not results:
        sys.exit("nothing to run")
    output = runner.ROOT / "results" / f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(results, indent=2))
    print(f"\nresults: {output.relative_to(runner.ROOT)}")
    # `detected` is a valid result; only an execution failure breaks CI.
    sys.exit(1 if any(r["verdict"] == "error" for r in results) else 0)
