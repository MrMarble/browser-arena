# Maximised windows stick out of the screen by a few pixels on some systems.
MARGIN = 32


def check(signals: dict) -> list[str]:
    inner, outer, screen = signals["inner"], signals["outer"], signals["screen"]
    reasons = []
    if 0 in outer:
        reasons.append("window has no outer size")
    elif any(size > limit + MARGIN for size, limit in zip(outer, screen, strict=True)):
        reasons.append("window larger than the screen")
    # Zoom also makes the page wider than the window, but it changes the pixel ratio.
    elif signals["pixelRatio"] == 1 and any(a > b for a, b in zip(inner, outer, strict=True)):
        reasons.append("page larger than its window")
    if signals["colorDepth"] < 24:
        reasons.append("colour depth below 24")
    return reasons
