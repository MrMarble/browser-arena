def check(signals: dict) -> list[str]:
    reasons = []
    pixel = signals["canvas"]
    # A small tolerance, as some browsers add noise to canvas readback.
    if not pixel or any(abs(got - drawn) > 5 for got, drawn in zip(pixel, (200, 100, 50, 255), strict=True)):
        reasons.append("canvas does not draw")
    widths = signals["textWidths"]
    if not widths or not 0 < widths[0] < widths[1]:
        reasons.append("canvas does not measure text")
    layout = signals["layout"]
    if not layout or abs(layout["box"] - 123) > 1 or not 0 < layout["inline"][0] < layout["inline"][1]:
        reasons.append("no real layout")
    if not signals["audioPeak"]:
        reasons.append("audio does not render")
    if "Chrome/" in signals["userAgent"]:
        if not signals["chromeObject"]:
            reasons.append("claims Chrome without window.chrome")
        if not signals["userAgentData"]:
            reasons.append("claims Chrome without userAgentData")
        if not signals["plugins"]:
            reasons.append("claims Chrome without plugins")
    return reasons
