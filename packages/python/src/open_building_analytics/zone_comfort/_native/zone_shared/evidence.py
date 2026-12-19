"""Native result summaries and indexed serialization for the pandas sweep ABI."""

from .text import source_text
from .typing_helpers import numeric, series as typed_series
from .duration import series_seconds
import math
import numpy as np
import pandas as pd


def holds(index: pd.Index) -> pd.Series | None:
    if not isinstance(index, pd.DatetimeIndex) or not len(index):
        return None
    labels = index.to_series()
    delta = series_seconds(typed_series(labels.shift(-1).sub(labels)))
    return delta.where((delta > 0.0) & (delta <= 3600.0), 0.0).fillna(0.0)


def hours(mask: pd.Series, poll: float) -> float:
    flags = mask.fillna(False).astype(bool)
    elapsed = holds(flags.index)
    if elapsed is None:
        return float(flags.sum()) * poll / 3600.0
    return float((flags.astype(float) * (elapsed / 3600.0)).sum())


def confirm(mask: pd.Series, poll: float, delay: float) -> pd.Series:
    flags = mask.fillna(False).astype(bool)
    if delay <= 0:
        return flags
    elapsed = holds(flags.index)
    if elapsed is None:
        required = max(1, int(np.ceil(delay / max(poll, 1))))
        groups = flags.ne(flags.shift()).cumsum()
        return flags & (flags.groupby(groups).cumcount() + 1 >= required)
    labels = flags.index.to_series()
    delta = series_seconds(typed_series(labels.shift(-1).sub(labels)))
    previous_gap = (delta > 3600.0).fillna(False).shift(1, fill_value=False).astype(bool)
    groups = (flags.ne(flags.shift()) | previous_gap).cumsum()
    accumulation = elapsed.where(flags, 0.0).groupby(groups).cumsum()
    return flags & (accumulation >= float(delay))


def timestamp(label) -> str | None:
    if label is None or (isinstance(label, float) and math.isnan(label)):
        return None
    return str(pd.Timestamp(label))


def intervals(mask: pd.Series, poll: float = 300.0) -> list[dict]:
    flags = mask.fillna(False).astype(bool)
    if not flags.any():
        return []
    groups = flags.ne(flags.shift()).cumsum()
    records = []
    for _, group in typed_series(flags[flags]).groupby(groups):
        records.append(
            dict(
                first=timestamp(group.index[0]),
                last=timestamp(group.index[-1]),
                count=int(len(group)),
                duration=round(hours(group.reindex(flags.index).fillna(False), poll), 4),
            )
        )
    return records


def summary(series: pd.Series, role: str, poll: float = 300.0) -> dict:
    numbers = numeric(series)
    present = numbers.notna().reindex(series.index).fillna(False).astype(bool)
    samples = typed_series(numbers[present])
    first = last = None
    if present.any() and isinstance(series.index, pd.DatetimeIndex):
        selected = series.index[present]
        first, last = (timestamp(selected[0]), timestamp(selected[-1]))
    return dict(
        role=role,
        count=int(present.sum()),
        duration=round(hours(present, poll), 4),
        first=first,
        last=last,
        min=float(samples.min()) if len(samples) else None,
        max=float(samples.max()) if len(samples) else None,
        median=float(samples.median()) if len(samples) else None,
        valid_coverage=round(float(present.mean()) if len(present) else 0.0, 4),
    )


def safe(value, role: str = "", poll: float = 300.0):
    if value is None or isinstance(value, (str, int, bool)):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, np.generic):
        return safe(value.item(), role, poll)
    if isinstance(value, pd.Timestamp):
        return str(value)
    if isinstance(value, pd.Series):
        name = role or source_text(value.name or "series")
        boolean = value.dtype == bool or set(pd.unique(value.dropna().astype(str))) <= {
            "0",
            "1",
            "True",
            "False",
            "true",
            "false",
        }
        record = summary(value.astype(float) if boolean else value, name, poll)
        if boolean:
            record["fault_intervals"] = intervals(value.fillna(False).astype(bool), poll)
        return record
    if isinstance(value, pd.DataFrame):
        return dict(columns=[source_text(column) for column in value.columns], rows=int(len(value)))
    if isinstance(value, dict):
        return {source_text(key): safe(item, source_text(key), poll) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [safe(item, role, poll) for item in value]
    raise TypeError("Unsupported native evidence carrier " + type(value).__name__)
