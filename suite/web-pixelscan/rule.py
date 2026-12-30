import re

ROW = r'bot-check-accordion__label">([^<]*)</span><span[^>]*class="bot-check-accordion__status[^"]*">([^<]*)<'


def check(signals: dict) -> list[str]:
    found = re.search(r'class="checker-header" state="(success|error)"', signals["html"])
    if not found:
        raise ValueError("no result on the page")
    if found[1] == "success":
        return []
    flagged = [name for name, status in re.findall(ROW, signals["html"]) if status.strip() != "Clear"]
    return [f"pixelscan: {name}" for name in flagged] or ["pixelscan: bot behavior detected"]
