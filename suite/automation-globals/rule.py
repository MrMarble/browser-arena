def check(signals: dict) -> list[str]:
    return [f"automation trace: {name}" for name in signals["globals"] + signals["attributes"]]
