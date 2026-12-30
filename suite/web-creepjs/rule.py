import re


def check(signals: dict) -> list[str]:
    found = {label: re.search(rf"(\d+)% {label}:", signals["text"]) for label in ("headless", "stealth")}
    if not all(found.values()):
        raise ValueError("no result on the page")
    # "like headless" is left out: regular desktop browsers score above zero there.
    return [f"creepjs: {match[1]}% {label}" for label, match in found.items() if match and int(match[1])]
