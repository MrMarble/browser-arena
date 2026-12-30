def check(signals: dict) -> list[str]:
    return ["navigator.webdriver is true"] if signals["webdriver"] is True else []
