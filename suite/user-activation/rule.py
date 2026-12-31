def check(signals: dict) -> list[str]:
    return ["the page is active although nobody clicked or typed"] if signals["hasBeenActive"] else []
