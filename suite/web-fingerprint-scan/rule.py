import re


def check(signals: dict) -> list[str]:
    text = signals["text"]
    if not re.search(r"Bot score\s*\d+", text):
        raise ValueError("no score on the page")
    # Only the browser category: the hardware and network ones describe the machine and its IP address,
    # and they put the total at 100 for every library.
    found = re.search(r"\bBrowser\s*\+(\d+)\s*High\b", text)
    return [f"fingerprint-scan: browser +{found[1]} (high)"] if found else []
