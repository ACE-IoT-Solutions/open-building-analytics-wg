"""Trailing windows use held values and require a full window of history."""


def rolling_mean(history: list[tuple[float, float]], now: float, window: float) -> float | None:
    """Integrate held intervals over (now-window, now], excluding future data."""
    if not history:
        return None
    if window == 0:
        return history[-1][1]
    left = now - window
    if history[0][0] > left:
        return None
    total = 0.0
    for (start, value), (end, _) in zip(history, history[1:]):
        total += max(0.0, min(now, end) - max(left, start)) * value
    return total / window


def rolling_values(
    history: list[tuple[float, float]], now: float, window: float
) -> list[float] | None:
    """Include the held value at the left boundary and all subsequent samples."""
    left = now - window
    if not history or history[0][0] > left:
        return None
    anchor = max(i for i, (timestamp, _) in enumerate(history) if timestamp <= left)
    return [value for _, value in history[anchor:]]
