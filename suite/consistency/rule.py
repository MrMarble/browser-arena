def check(signals: dict) -> list[str]:
    window = signals["window"]
    reasons = []
    for scope in ("iframe", "worker"):
        other = signals[scope]
        if other is None:
            reasons.append(f"could not read the {scope}")
            continue
        # A value missing on one side is not a contradiction.
        reasons += [
            f"{key} differs in the {scope}"
            for key, value in other.items()
            if value is not None and window.get(key) is not None and value != window[key]
        ]
    return reasons
