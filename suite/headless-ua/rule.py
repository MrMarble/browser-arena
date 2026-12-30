def check(signals: dict) -> list[str]:
    headers = signals["headers"]
    places = {
        "navigator.userAgent": signals["userAgent"],
        "userAgentData": " ".join(signals["brands"] or []),
        "worker user agent": signals["workerUserAgent"],
        "User-Agent header": headers.get("user-agent"),
        "Sec-CH-UA header": headers.get("sec-ch-ua"),
    }
    return [f"headless in {place}" for place, value in places.items() if value and "headless" in value.lower()]
