import re

PLATFORMS = {"Windows NT": "Windows", "Android": "Android", "Macintosh": "macOS", "X11; Linux": "Linux"}


def check(signals: dict) -> list[str]:
    headers, agent = signals["headers"], signals["userAgent"]
    reasons = []
    if headers.get("user-agent") != agent:
        reasons.append("User-Agent header differs from navigator.userAgent")
    accepted = headers.get("accept-language", "").split(",")[0].split(";")[0]
    if not accepted:
        reasons.append("no Accept-Language header")
    elif accepted.lower() != signals["language"].lower():
        reasons.append("Accept-Language differs from navigator.language")
    if headers.get("sec-fetch-mode") != "navigate" or headers.get("sec-fetch-dest") != "document":
        reasons.append("no Sec-Fetch headers of a navigation")
    if major := re.search(r"Chrome/(\d+)", agent):
        hints = headers.get("sec-ch-ua", "")
        if f'v="{major[1]}"' not in hints:
            reasons.append("Sec-CH-UA missing or with another version")
        platform = next((name for token, name in PLATFORMS.items() if token in agent), None)
        if platform and headers.get("sec-ch-ua-platform") != f'"{platform}"':
            reasons.append("Sec-CH-UA-Platform missing or contradicts the user agent")
    return reasons
