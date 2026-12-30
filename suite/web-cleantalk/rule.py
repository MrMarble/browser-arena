import re


def check(signals: dict) -> list[str]:
    found = re.search(r'id="ct-bot-score"[^>]*>(\d+)<', signals["html"])
    if not found:
        raise ValueError("no score on the page")
    # The site's own thresholds: 80+ human, 50-79 needs review, below 50 bot.
    return [f"cleantalk: human score {found[1]}"] if int(found[1]) < 50 else []
