import html
import json
import re


def check(signals: dict) -> list[str]:
    # Obvious bots get a 403 instead of the test page.
    if signals["text"].strip().startswith("403 Forbidden"):
        return ["apivoid: blocked (403)"]
    found = re.search(r'id="bdJsonOutput"[^>]*>(.*?)</code>', signals["html"], re.S)
    report = html.unescape(re.sub(r"<[^>]+>", "", found[1])) if found else ""
    if not report.strip():
        raise ValueError("no report on the page")
    verdict = json.loads(report)["verdict"]
    return [f"apivoid: risk {verdict['score']}"] if verdict["level"] not in ("ok", "warn") else []
