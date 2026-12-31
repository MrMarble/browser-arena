import re

# Google's suggested default: below it, treat the visitor as a bot.
THRESHOLD = 0.5


def check(signals: dict) -> list[str]:
    """The reCAPTCHA v3 score. The Turnstile widget on the page is interactive, so it is not read."""
    if "limit reached" in signals["text"]:
        raise ValueError("the tool's limit of 5 checks per hour is reached")
    # This sentence appears only once a score is in; the page also prints the scale of possible scores.
    found = re.search(r"\b([01]\.\d) means\b", signals["text"])
    if not found:
        raise ValueError("no score on the page")
    return [] if float(found[1]) >= THRESHOLD else [f"reCAPTCHA v3 score {found[1]}"]
