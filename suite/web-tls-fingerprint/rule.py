import json


def check(signals: dict) -> list[str]:
    """TLS, HTTP/2 and headers against a real browser of the same User-Agent. Warnings do not count."""
    echo = json.loads(signals["text"])
    if not echo["checks"]:  # nothing to compare with: the User-Agent names no browser
        return [echo["verdict"]["title"]]
    return [check["text"] for check in echo["checks"] if check["status"] == "fail"]
