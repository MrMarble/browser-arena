import re


def check(signals: dict) -> list[str]:
    found = re.search(r"Test Results:\s*(Normal|Robot|Abnormal)", signals["text"])
    if not found:
        raise ValueError("no result on the page")
    return [] if found[1] == "Normal" else [f"browserscan: {found[1]}"]
