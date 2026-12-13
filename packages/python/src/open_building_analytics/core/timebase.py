"""Validate UTC time and measure held-forward intervals."""

from datetime import timedelta

import pandas as pd

from .gates import finite


def utc_index(values) -> pd.DatetimeIndex:
    """Parse CSV timestamps without silently converting non-UTC offsets."""
    parsed = [pd.Timestamp(value) for value in values]
    if any(
        pd.isna(value) or value.tzinfo is None or value.utcoffset() != timedelta(0)
        for value in parsed
    ):
        raise ValueError("timestamp_utc must contain explicit UTC timestamps")
    return pd.DatetimeIndex(pd.to_datetime(parsed, utc=True))


def timestamps(frame: pd.DataFrame) -> list[float]:
    """Reject ambiguous, duplicated or out-of-order timestamps."""
    index = frame.index
    if not isinstance(index, pd.DatetimeIndex) or index.tz is None:
        raise ValueError("input requires a timezone-aware UTC DatetimeIndex")
    if str(index.tz) not in {"UTC", "UTC+00:00"}:
        raise ValueError("timestamps must be UTC")
    if index.hasnans or index.has_duplicates or not index.is_monotonic_increasing:
        raise ValueError("timestamps must be finite and strictly increasing")
    return [value.timestamp() for value in index]


def held_seconds(times: list[float], max_gap: float) -> list[float]:
    """Last samples and intervals longer than max_gap have zero duration."""
    return [
        end - start if end - start <= max_gap else 0.0 for start, end in zip(times, times[1:])
    ] + ([0.0] if times else [])


def timer_events(frame: pd.DataFrame, card: dict, params: dict) -> tuple[pd.DataFrame, list[int]]:
    """Insert known control-timer boundaries inside covered held intervals.

    Returned positions identify original observations; synthetic events affect duration
    accounting and state only. No event bridges a data gap.
    """
    times = timestamps(frame)
    test = card["pipeline"].get("testMode")
    mode = card["pipeline"].get("modeChangeSuppression")
    if len(times) < 2 or not (test or mode):
        return frame, list(range(len(times)))
    deadlines = []
    if test:
        start = params[test["startedAtParameter"]]
        if start >= 0:
            deadlines = [start, start + params[test["durationParameter"]]]
    rows, indexes, original_positions = [], [], []
    for index, now in enumerate(times):
        original_positions.append(len(rows))
        observation = frame.iloc[index].copy()
        if mode:
            changed = finite(observation[mode["lastChangedRole"]])
            if changed is not None and changed > now:
                observation[mode["lastChangedRole"]] = None
        rows.append(observation.to_dict())
        indexes.append(frame.index[index])
        if index + 1 == len(times) or times[index + 1] - now > params["maxGapSeconds"]:
            continue
        events = list(deadlines)
        if mode:
            changed = finite(observation[mode["lastChangedRole"]])
            if changed is not None and changed <= now:
                events.append(changed + params[mode["secondsParameter"]])
        for event in sorted(set(events)):
            if now < event < times[index + 1]:
                rows.append(observation.to_dict())
                indexes.append(pd.Timestamp(event, unit="s", tz="UTC"))
    return pd.DataFrame(
        rows, index=pd.DatetimeIndex(indexes), columns=frame.columns
    ), original_positions
