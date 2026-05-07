MAX_TRAIL_PCT = 15.0
DEFAULT_TRAIL_PCT = 10.0

def normalize_trail_pct(value: float | None) -> float:
    trail = DEFAULT_TRAIL_PCT if value is None else float(value)
    if trail > MAX_TRAIL_PCT:
        raise ValueError("trailing stop cannot be wider than 15%")
    if trail <= 0:
        raise ValueError("trailing stop must be positive")
    return trail
