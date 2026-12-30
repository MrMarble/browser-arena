import re

ROW = r"<tr>\s*<td[^>]*>((?:(?!</tr>).)*?)</td>\s*<td([^>]*)>"
# The GPU is the machine's, the same for every library.
ENVIRONMENT = {"WebGL Vendor", "WebGL Renderer"}


def check(signals: dict) -> list[str]:
    rows = [
        (" ".join(re.sub(r"<[^>]+>", " ", name).split()), attrs)
        for name, attrs in re.findall(ROW, signals["html"], re.S)
    ]
    marked = [(name, attrs) for name, attrs in rows if re.search(r'class="[^"]*\b(passed|failed|warn)\b', attrs)]
    if not marked:
        raise ValueError("no results on the page")
    failed = [name for name, attrs in marked if re.search(r'class="[^"]*\bfailed\b', attrs) and name not in ENVIRONMENT]
    # The `window.chrome` check fails in every real Firefox too.
    if "Firefox/" in signals["html"]:
        failed = [name for name in failed if not name.startswith("Chrome")]
    return [f"sannysoft: {name}" for name in failed]
