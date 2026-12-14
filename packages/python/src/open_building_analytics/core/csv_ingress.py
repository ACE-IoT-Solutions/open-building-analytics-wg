"""Explicit numeric CSV parsing before the native typed-input boundary."""

from pathlib import Path

import pandas as pd

from .operating_state import _scalar


def _cell(value):
    if isinstance(value, str):
        try:
            value = float(value)
        except (ValueError, OverflowError):
            return None
    return _scalar(value)


def read_numeric_csv(path: str | Path) -> pd.DataFrame:
    # Keep the authored decimal-to-f64 parser; normalize only mixed/text role columns.
    # pandas' bundled stubs omit this supported parser flag.
    # pyrefly: ignore [no-matching-overload]
    frame = pd.read_csv(path, float_precision="round_trip")
    for name in frame.columns:
        if name != "timestamp_utc" and not pd.api.types.is_numeric_dtype(frame[name].dtype):
            frame[name] = frame[name].map(_cell)
    return frame
