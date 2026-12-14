"""Explicit numeric CSV parsing before the native typed-input boundary."""

from pathlib import Path
import re

import numpy as np

import pandas as pd

from .operating_state import _scalar

_DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def _cell(value):
    if isinstance(value, str):
        value = value.strip()
        if _DECIMAL.fullmatch(value) is None:
            return None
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
        if name == "timestamp_utc":
            continue
        if pd.api.types.is_bool_dtype(frame[name].dtype) or not pd.api.types.is_numeric_dtype(
            frame[name].dtype
        ):
            frame[name] = frame[name].map(_cell)
        else:
            frame[name] = frame[name].where(np.isfinite(frame[name]))
    return frame
