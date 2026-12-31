import json
import re


def read(text: str) -> tuple[str, list[tuple[str, str]]]:
    """The verdict's title and the (text, status) of each check, from either way a browser shows JSON."""
    # Firefox renders a tree, one `name\t"value"` per line, instead of the document.
    if text.startswith("JSON\n"):
        title = re.search(r'^title\t"(.*)"$', text, re.M)
        if not title:
            raise ValueError("no verdict on the page")
        return title[1], re.findall(r'^text\t"(.*)"\nstatus\t"(\w+)"', text, re.M)
    # Chrome adds its "Pretty-print" control to the text, after the document.
    echo, _ = json.JSONDecoder().raw_decode(text.lstrip())
    return echo["verdict"]["title"], [(check["text"], check["status"]) for check in echo["checks"]]


def check(signals: dict) -> list[str]:
    """TLS, HTTP/2 and headers against a real browser of the same User-Agent. Warnings do not count."""
    title, checks = read(signals["text"])
    if not checks:  # nothing to compare with: the User-Agent names no browser
        return [title]
    return [name for name, status in checks if status == "fail"]
