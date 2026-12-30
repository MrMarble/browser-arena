import re


def check(signals: dict) -> list[str]:
    found = re.search(r'"verdict":\s*"[^"]*",\s*"detected":\s*(\d+)', signals["text"])
    if not found:
        raise ValueError("no verdict on the page")
    return [f"scrapfly: {found[1]} signals detected"] if int(found[1]) else []
