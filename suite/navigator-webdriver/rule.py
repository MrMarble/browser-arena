def check(signals: dict) -> list[str]:
    # An undefined value is dropped from the JSON; every current browser defines the property.
    if "webdriver" not in signals:
        return ["navigator.webdriver is missing"]
    return ["navigator.webdriver is true"] if signals["webdriver"] is True else []
