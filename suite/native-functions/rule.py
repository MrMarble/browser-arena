def check(signals: dict) -> list[str]:
    reasons = [f"{name} is not native code" for name in signals["rewritten"]]
    return reasons + [f"navigator.{name} redefined on the object" for name in signals["ownProperties"]]
