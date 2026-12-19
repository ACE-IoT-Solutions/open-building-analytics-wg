"""Native Source-compatible forward-hold and confirmation arithmetic."""

from __future__ import annotations
import numpy as np
import pandas as pd


def eligible_holds(index):
    if not isinstance(index, pd.DatetimeIndex) or not len(index):
        return None
    current = index.to_series()
    seconds = current.shift(-1).sub(current).dt.total_seconds()
    return seconds.where((seconds > 0.0) & (seconds <= 3600.0), 0.0).fillna(0.0)


def confirm(raw, poll_seconds, confirm_seconds=300.0):
    raw = raw.fillna(False).astype(bool)
    if confirm_seconds <= 0:
        return raw
    held = eligible_holds(raw.index)
    if held is None:
        needed = max(1, int(np.ceil(confirm_seconds / max(poll_seconds, 1))))
        groups = (raw != raw.shift()).cumsum()
        return raw & (raw.groupby(groups).cumcount() + 1 >= needed)
    stamp = raw.index.to_series()
    delta = stamp.shift(-1).sub(stamp).dt.total_seconds()
    following_gap = (delta > 3600.0).fillna(False).shift(1, fill_value=False).astype(bool)
    groups = (raw.ne(raw.shift()) | following_gap).cumsum()
    total = held.where(raw, 0.0).groupby(groups).cumsum()
    return raw & (total >= float(confirm_seconds))


def hours_true(mask, poll_seconds):
    mask = mask.fillna(False).astype(bool)
    held = eligible_holds(mask.index)
    if held is None:
        return float(mask.sum()) * poll_seconds / 3600.0
    return float((mask.astype(float) * (held / 3600.0)).sum())
