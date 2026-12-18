"""Unlinked Source-compatible vector duration primitive, not epoch conversion.

This consumes owned int64 timedelta storage in the four pandas-supported units.
It never changes NumPy error policy or supplies a scalar Timedelta contract.
"""

import numpy as np
import pandas as pd
from typing import cast

PER_SECOND = {"s": 1, "ms": 1000, "us": 1_000_000, "ns": 1_000_000_000}


def total_seconds(storage: np.ndarray, unit: str) -> np.ndarray:
    if type(storage) is not np.ndarray or storage.dtype != np.dtype("int64") or storage.ndim != 1:
        raise TypeError("Duration primitive requires one-dimensional owned int64 storage")
    if type(unit) is not str or unit not in PER_SECOND:
        raise ValueError("Duration primitive requires s, ms, us or ns storage")
    divisor = PER_SECOND[unit]
    whole, remainder = np.divmod(storage, divisor)
    # Keep the Source's separately rounded division, int-to-float conversion
    # and addition. This is intentionally not storage/divisor or epoch casting.
    floor_values = whole.astype(np.float64)
    seconds = floor_values + remainder / divisor
    if np.any(storage > 2**53) or np.any(storage < -(2**53)):
        eligible = (remainder != 0) & (np.abs(whole) < 2**52)
        up = eligible & (seconds == floor_values)
        down = eligible & (seconds == floor_values + 1.0)
        if np.any(up):
            seconds = np.where(up, np.nextafter(seconds, seconds + 1.0), seconds)
        if np.any(down):
            seconds = np.where(down, np.nextafter(seconds, seconds - 1.0), seconds)
    # NaT is masked after the same arithmetic, as in the Source method.
    return np.where(storage == -(1 << 63), np.nan, seconds)


def series_seconds(values: pd.Series) -> pd.Series:
    """Package an actual owned timedelta Series, preserving its index/name/attrs.

    This is internal to the three declared callers, not a new public Series API.
    The subtraction/diff has already happened before entering this function.
    """
    if type(values) is not pd.Series or values.dtype.kind != "m":
        raise TypeError("Duration consumer requires an owned timedelta Series")
    unit = np.datetime_data(cast("np.dtype[np.timedelta64]", values.dtype))[0]
    result = total_seconds(cast("pd.arrays.TimedeltaArray", values.array).asi8, unit)
    return pd.Series(result, index=values.index, name=values.name).__finalize__(values)
