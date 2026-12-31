"""Ranking from raw results: score in the local tests first, performance to break ties."""

import json
import math
import re
from collections import defaultdict
from datetime import UTC, datetime
from html import escape
from pathlib import Path
from statistics import median

from .runner import PERFORMANCE, blocks_web, load_connectors, load_tests, redact

# What breaks a tie, all of them "lower is better". Taken from the performance test only, so that every
# entry is compared on the same work.
TIEBREAKERS = ("memory_mb", "cpu_seconds", "render_ms")
VERDICTS = ("human", "unsupported", "detected", "error")  # from best to worst
URL_QUERY = re.compile(r"\?\S+")
REASON_LENGTH = 200


def measurements(result: dict) -> dict:
    values = dict(result.get("metrics", {}))
    parts = [result.get("signals", {}).get(key) for key in ("script_ms", "layout_ms", "canvas_ms")]
    if all(part is not None for part in parts):
        values["render_ms"] = sum(parts)
    return values


def summary(test: str, attempts: list[dict]) -> dict:
    """What is published about a test: no signals and no page text, which can describe the machine."""
    worst = max(attempts, key=lambda result: VERDICTS.index(result["verdict"]))
    # Only the first line of an error: the rest is a call log with URLs.
    reasons = worst.get("reasons") or [redact(line) for line in worst.get("error", "").splitlines()[:1]]
    return {
        "test": test,
        "category": worst["category"],
        "external": bool(worst.get("external")),
        "verdict": worst["verdict"],
        # A reason is a label: the cap keeps page text out if a rule ever captures too much.
        "reasons": [URL_QUERY.sub("", reason)[:REASON_LENGTH] for reason in reasons],
    } | provenance(worst)


def provenance(result: dict) -> dict:
    """When and where a result was measured, as far as it says."""
    return {key: result[key] for key in ("date", "machine") if key in result}


def collect(results: list[dict]) -> list[dict]:
    """One row per connector, browser and mode. Later results of the same test replace earlier files."""
    attempts = defaultdict(dict)
    for result in results:
        key = (result["connector"], result.get("browser"), result.get("mode"))
        attempts[key].setdefault(result["test"], {})[result.get("attempt", 1)] = result
    rows = []
    for (connector, browser, mode), tests in attempts.items():
        row: dict = {"connector": connector, "browser": browser, "mode": mode, "local": [0, 0], "web": [0, 0]}
        measured = defaultdict(list)
        summaries = []
        for name, runs in sorted(tests.items()):
            values = list(runs.values())
            for result in values:
                row.update({key: result[key] for key in ("library_version", "browser_version") if key in result})
            if values[0]["category"] == PERFORMANCE:
                for result in (r for r in values if r["verdict"] == "measured"):
                    row["performance"] = provenance(result)
                    for name, value in measurements(result).items():
                        measured[name].append(value)
                continue
            score = row["web" if values[0].get("external") else "local"]
            score[0] += all(result["verdict"] == "human" for result in values)  # passed
            score[1] += 1
            summaries.append(summary(name, values))
        row.update({name: median(values) for name, values in measured.items()}, tests=summaries)
        rows.append(row)
    return rows


def local_score(row: dict, tests: dict[str, dict]) -> float | None:
    """0 to 100: the weight of the local tests passed over the weight of those run."""
    total = passed = 0
    for test in row.get("tests", []):
        if not test["external"]:
            weight = tests.get(test["test"], {}).get("weight", 1)
            total += weight
            passed += weight * (test["verdict"] == "human")
    return round(100 * passed / total, 1) if total else None


def rank(rows: list[dict]) -> list[dict]:
    tests = load_tests()
    for row in rows:
        row["score"] = local_score(row, tests)
    best = {name: min((row[name] for row in rows if name in row), default=0) for name in TIEBREAKERS}
    for row in rows:
        if all(name in row for name in TIEBREAKERS):
            # Geometric mean of the ratios to the best entry: 1.0 is the best at everything.
            row["cost"] = math.prod(row[name] / best[name] for name in TIEBREAKERS) ** (1 / len(TIEBREAKERS))

    def key(row):
        def share(score):
            return score[0] / score[1] if score[1] else 0

        # Among equals in the local score, those with website results go first, by the share they passed.
        passed = (-(row["score"] or 0), -row["local"][1], not row["web"][1], -share(row["web"]))
        return (*passed, row.get("cost", math.inf))

    return sorted(rows, key=key)


def markdown(rows: list[dict]) -> str:
    def cell(row, name, form):
        return format(row[name], form) if name in row else "-"

    def score(passed_total):
        return "{}/{}".format(*passed_total) if passed_total[1] else "-"

    def points(row):
        return "-" if row["score"] is None else f"{row['score']:.0f}"

    lines = [
        "| # | Connector | Browser | Mode | Score | Local | Web | Memory MB | CPU s | Render ms | Launch s | Cost |",
        "|--:|---|---|---|--:|--:|--:|--:|--:|--:|--:|--:|",
    ]
    for position, row in enumerate(rank(rows), 1):
        lines.append(
            f"| {position} | {row['connector']} | {row['browser']} | {row['mode']} | {points(row)} "
            f"| {score(row['local'])} | {score(row['web'])} "
            f"| {cell(row, 'memory_mb', '.0f')} | {cell(row, 'cpu_seconds', '.1f')} "
            f"| {cell(row, 'render_ms', '.0f')} | {cell(row, 'launch_seconds', '.1f')} | {cell(row, 'cost', '.2f')} |"
        )
    return "\n".join(lines)


def page(data: dict) -> str:
    template = (Path(__file__).parent / "site.html").read_text()
    repos = {name: manifest["repo"] for name, manifest in load_connectors().items()}
    rows = "\n".join(entry_html(position, entry, repos) for position, entry in enumerate(data["entries"], 1))
    return template.replace("__GENERATED__", data["generated"]).replace("__ROWS__", rows)


def entry_html(position: int, entry: dict, repos: dict[str, str]) -> str:
    """A row of the ranking and its hidden detail. Everything is escaped: reasons can quote third-party pages."""

    def number(key, form):
        return format(entry[key], form) if key in entry else "-"

    def score(passed_total):
        return "{}/{}".format(*passed_total) if passed_total[1] else "-"

    def test_html(test):
        reasons = f": {'; '.join(test['reasons'])}" if test["reasons"] else ""
        verdict = escape(test["verdict"])
        return f'<li>{escape(test["test"])} <span class="{verdict}">{verdict}{escape(reasons)}</span></li>'

    connector, browser, mode = (escape(str(entry[key])) for key in ("connector", "browser", "mode"))

    def share(passed_total):
        return passed_total[0] / passed_total[1] if passed_total[1] else ""

    def measured(results):
        """Where and when a group of results comes from, e.g. "GitHub Actions 2026-12-31"."""
        names = {"github-actions": "GitHub Actions", "local": "a local machine"}
        found = {(r["machine"], r["date"]) for r in results if "machine" in r and "date" in r}
        return ", ".join(f"{names.get(machine, machine)} {date}" for machine, date in sorted(found))

    groups = {
        "Performance": [entry.get("performance", {})],
        "Local tests": [t for t in entry["tests"] if not t["external"]],
        "Websites": [t for t in entry["tests"] if t["external"]],
    }
    sources = " · ".join(f"{name}: {found}" for name, group in groups.items() if (found := measured(group)))
    repo = repos.get(entry["connector"])
    link = f'<a href="{escape(repo)}">{connector} repository</a> · ' if repo else ""
    machine = entry.get("performance", {}).get("machine")
    cells = [
        number("memory_mb", ".0f"),
        number("cpu_seconds", ".1f"),
        number("render_ms", ".0f"),
        number("launch_seconds", ".1f"),
        number("cost", ".2f"),
    ]
    versions = "library {}, browser {}".format(*(entry.get(k, "?") for k in ("library_version", "browser_version")))
    passed = f"{score(entry['local'])} local tests passed"
    points = "-" if entry["score"] is None else f"{entry['score']:.0f}"
    value = "" if entry["score"] is None else entry["score"]
    return (
        f'<tbody data-mode="{mode}" data-name="{connector} {browser}">\n'
        f'<tr class="entry"><td>{position}</td><td class="name"><input class="open" type="checkbox" id="e{position}">'
        f'<label for="e{position}">{connector}</label></td><td class="name">{browser}</td><td class="name">{mode}</td>'
        # Passed tests sort by share, which the text does not give.
        + f'<td data-value="{value}">{points}</td>'
        + "".join(f'<td data-value="{share(entry[key])}">{score(entry[key])}</td>' for key in ("local", "web"))
        + "".join(f"<td>{cell}</td>" for cell in cells)
        + f'<td class="name dim">{escape({"github-actions": "GitHub", "local": "local"}.get(machine, "-"))}</td>'
        + f'</tr>\n<tr class="detail"><td colspan="13"><div class="dim">{link}{escape(versions)} · {passed}</div>'
        + f'<div class="dim">{escape(sources)}</div><ul>'
        + "".join(map(test_html, entry["tests"]))
        + "</ul></td></tr>\n</tbody>"
    )


def update(published: list[dict], rows: list[dict]) -> list[dict]:
    """The published entries with what these rows measured again. Everything else stays as it was.

    An entry that now fails a local test that blocks the websites also loses its website results, as it may no
    longer visit them. Connectors and tests that no longer exist are dropped.
    """
    connectors, known = load_connectors(), load_tests()
    merged = {(r["connector"], r["browser"], r["mode"]): r for r in published if r["connector"] in connectors}
    for row in rows:
        key = (row["connector"], row["browser"], row["mode"])
        old = merged.get(key, {"tests": []})
        failed = any(
            not t["external"] and t["verdict"] != "human" and blocks_web(known, t["test"]) for t in row["tests"]
        )
        tests = {t["test"]: t for t in old["tests"] if t["test"] in known and not (failed and t["external"])}
        tests |= {t["test"]: t for t in row["tests"]}
        merged[key] = old | row | {"tests": [tests[name] for name in sorted(tests)]}
    for row in merged.values():
        row.pop("cost", None)  # relative to the other entries, so `rank` computes it again
        row["tests"] = [t for t in row["tests"] if t["test"] in known]
        for column, external in (("local", False), ("web", True)):
            verdicts = [t["verdict"] for t in row["tests"] if t["external"] == external]
            row[column] = [verdicts.count("human"), len(verdicts)]
    return list(merged.values())


def site(results: list[dict], out: Path) -> None:
    """The static website, with everything already in the page, and the same data as JSON.

    Results are added to the data already there, so running a few connectors updates only those.
    """
    file = out / "data.json"
    published = json.loads(file.read_text())["entries"] if file.is_file() else []
    data = {"generated": f"{datetime.now(UTC):%Y-%m-%d}", "entries": rank(update(published, collect(results)))}
    out.mkdir(parents=True, exist_ok=True)
    (out / "data.json").write_text(json.dumps(data, indent=1) + "\n")
    (out / "index.html").write_text(page(data))
    (out / ".nojekyll").touch()
