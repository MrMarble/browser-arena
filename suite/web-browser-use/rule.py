import re

# The GPU is the machine's, the same for every library.
ENVIRONMENT = {"WebGL renderer"}


def check(signals: dict) -> list[str]:
    found = re.search(r"(\d+) of \d+ checks flagged(?::\s*([^\n]+?))?\.?\s*(?:\n|$)", signals["text"])
    if not found:
        raise ValueError("no verdict on the page")
    names = [name.strip() for name in (found[2] or "").split(",")]
    if int(found[1]) and not any(names):
        raise ValueError("flagged checks are not named")
    return [f"browser-use: {name}" for name in names if name and name not in ENVIRONMENT]
