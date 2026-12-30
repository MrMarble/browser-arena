import re

BROWSER = re.compile(r"^Mozilla/5\.0 \(.+\) .*\b(Chrome|CriOS|Firefox|FxiOS|Version)/[\d.]+")


def check(signals: dict) -> list[str]:
    agent = signals["userAgent"]
    return [] if BROWSER.match(agent) else [f"not a known browser: {agent}"]
