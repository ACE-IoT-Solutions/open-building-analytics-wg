"""Source-compatible positional as-of alignment; no sorting of caller equipment rows."""

import numpy as np
import pandas as pd


def utc_ns(index):
    index = pd.DatetimeIndex(index)
    if index.tz is None:
        index = index.tz_localize("UTC")
    return index.tz_convert("UTC").as_unit("ns").asi8


def asof(frame, index, bound_seconds=1500.0):
    output = pd.DataFrame(index=index)
    if (
        not isinstance(index, pd.DatetimeIndex)
        or not isinstance(frame.index, pd.DatetimeIndex)
        or not len(index)
    ):
        return frame.reindex(index)
    ticks = utc_ns(index)
    bound = np.int64(round(float(bound_seconds) * 1e9))
    for column in frame.columns:
        values = frame[column].dropna()
        if values.empty:
            output[column] = (
                pd.Series(np.nan, index=index, dtype=float)
                if frame[column].dtype.kind in "fiu"
                else None
            )
            continue
        values = values[~values.index.duplicated(keep="last")].sort_index()
        stamps = utc_ns(values.index)
        position = np.searchsorted(stamps, ticks, side="right") - 1
        valid = (position >= 0) & (ticks - stamps[np.clip(position, 0, None)] <= bound)
        selected = values.to_numpy()[np.clip(position, 0, None)]
        lane = pd.Series(
            selected, index=index, dtype=values.dtype if values.dtype.kind in "fiub" else object
        )
        output[column] = lane.where(valid)
    return output


def value_age(series, index):
    values = pd.to_numeric(series, errors="coerce").dropna()
    missing = pd.Series(np.nan, index=index, dtype=float)
    if values.empty or not len(index):
        return missing, missing.copy()
    values = values[~values.index.duplicated(keep="last")].sort_index()
    stamps, ticks = utc_ns(values.index), utc_ns(index)
    position = np.searchsorted(stamps, ticks, side="right") - 1
    valid, safe = position >= 0, np.clip(position, 0, None)
    result = pd.Series(values.to_numpy(dtype=float)[safe], index=index).where(valid)
    age = pd.Series((ticks - stamps[safe]) / 1e9, index=index).where(valid)
    return result, age
