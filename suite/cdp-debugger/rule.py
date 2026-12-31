def check(signals: dict) -> list[str]:
    reasons = []
    if signals["stackFormatted"]:
        reasons.append("a debugger client read a logged error")
    if signals["evalErrorSource"] == "":
        reasons.append("an error from eval has no source")
    return reasons
