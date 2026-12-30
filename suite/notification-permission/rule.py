def check(signals: dict) -> list[str]:
    if not signals["supported"]:
        return ["no Notification or permissions API"]
    if signals["permission"] == "denied" and signals["state"] == "prompt":
        return ["Notification.permission contradicts permissions.query"]
    return []
