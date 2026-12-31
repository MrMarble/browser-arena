def check(signals: dict) -> list[str]:
    reasons = []
    if signals["popupOpened"]:
        reasons.append("a popup opened without a click: popup blocking is off")
    if signals["historyUnlimited"]:
        reasons.append("no limit on history changes: IPC flooding protection is off")
    return reasons
