import json
import re

# Set in a container without a GPU whatever drives the browser, and enough for the site to say "bot".
ENVIRONMENT = {"hasSuspiciousWeakSignals"}


def check(signals: dict) -> list[str]:
    found = re.search(r'"details":\s*(\{[^{}]*\})', signals["text"])
    if not found:
        raise ValueError("no report on the page")
    details = json.loads(found[1])
    return [f"deviceandbrowserinfo: {name}" for name, value in details.items() if value and name not in ENVIRONMENT]
