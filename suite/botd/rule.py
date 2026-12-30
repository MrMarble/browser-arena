def check(signals: dict) -> list[str]:
    return [f"{name}: {found['botKind']}" for name, found in signals["detections"].items() if found["bot"]]
