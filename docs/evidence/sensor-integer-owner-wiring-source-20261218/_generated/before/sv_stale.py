"""SV-STALE: missing-data tails, independent of proof and value constancy."""

import pandas as pd
from .typing_helpers import column

from .context import SweepContext
from .timeline import Interval, numeric_history, observed_end, seconds


def intervals(context: SweepContext) -> dict[str, list[Interval]]:
    frame = context.frame
    if not len(frame.index):
        return {}
    threshold = (
        max(0.0, context.number("stale_after_hours", context.number("max_silence_hours", 0.5)))
        * 3600.0
    )
    datetime = isinstance(frame.index, pd.DatetimeIndex)
    start = float(seconds(pd.DatetimeIndex([frame.index.min()]))[0]) if datetime else 0.0
    end = observed_end(frame, context.poll)
    anchor = frame.index.min() if datetime else frame.index[0]
    declared = frame.attrs.get("sweep_series") or {}
    result = {}
    for role in context.roles:
        if role not in context.profiles or (role not in frame.columns and role not in declared):
            continue
        if role in frame.columns:
            history, ticks = numeric_history(column(frame, role), context.poll)
            samples = list(zip(history.index, ticks))
        else:
            samples = []
        low, high = map(float, declared[role]) if role in declared else (start, end)
        boundaries = [(low, anchor)]
        boundaries.extend(
            (float(tick), label) for label, tick in samples if low <= float(tick) <= high
        )
        boundaries.append((high, None))
        rows = []
        for (left, label), (right, _) in zip(boundaries, boundaries[1:]):
            delta = right - left
            if delta > 0.0:
                rows.append(
                    Interval(label, False, min(delta, threshold), max(0.0, delta - threshold))
                )
        result[role] = rows
    return result
