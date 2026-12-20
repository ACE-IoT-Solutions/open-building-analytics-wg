"""Native evidence and Source-compatible publication; never use object repr fallback."""

from __future__ import annotations
import numpy as np
import pandas as pd
from .clock import hours_true


class UnsafeEvidenceError(TypeError):
    """Own real native class; compared to the original through an explicit logical pair."""


def timestamp(value):
    if value is None or isinstance(value, float) and np.isnan(value):
        return None
    return str(pd.Timestamp(value))


def intervals(mask, poll_seconds=300.0):
    mask = mask.fillna(False).astype(bool)
    if not mask.any():
        return []
    groups = (mask != mask.shift()).cumsum()
    rows = []
    for _, group in mask[mask].groupby(groups):
        rows.append(
            dict(
                first=timestamp(group.index[0]),
                last=timestamp(group.index[-1]),
                count=int(len(group)),
                duration=round(
                    hours_true(group.reindex(mask.index, fill_value=False), poll_seconds), 4
                ),
            )
        )
    return rows


def series_summary(series, *, role, valid=None, poll_seconds=300.0):
    numeric = pd.to_numeric(series, errors="coerce")
    valid = numeric.notna() if valid is None else valid
    valid = valid.reindex(series.index).fillna(False).astype(bool)
    sample = numeric[valid]
    first = last = None
    if valid.any() and isinstance(series.index, pd.DatetimeIndex):
        index = series.index[valid]
        first, last = timestamp(index[0]), timestamp(index[-1])
    stats: dict[str, float | None] = dict(min=None, max=None, median=None)
    if len(sample):
        stats["min"] = float(sample.min())
        stats["max"] = float(sample.max())
        stats["median"] = float(sample.median())
    return dict(
        role=role,
        count=int(valid.sum()),
        duration=round(hours_true(valid, poll_seconds), 4),
        first=first,
        last=last,
        min=stats["min"],
        max=stats["max"],
        median=stats["median"],
        valid_coverage=round(float(valid.mean()) if len(valid) else 0.0, 4),
    )


def json_safe(value, *, poll_seconds=300.0, role=""):
    if value is None or isinstance(value, (str, int, bool)):
        return value
    if isinstance(value, float):
        return None if value != value or np.isinf(value) else float(value)
    if isinstance(value, np.generic):
        return json_safe(value.item(), poll_seconds=poll_seconds, role=role)
    if isinstance(value, pd.Timestamp):
        return str(value)
    if isinstance(value, pd.Series):
        name = role or str(value.name or "series")
        binary = value.dtype == bool or set(pd.unique(value.dropna().astype(str))) <= {
            "0",
            "1",
            "True",
            "False",
            "true",
            "false",
        }
        if binary:
            summary = series_summary(value.astype(float), role=name, poll_seconds=poll_seconds)
            summary["fault_intervals"] = intervals(value.fillna(False).astype(bool), poll_seconds)
            return summary
        return series_summary(value, role=name, poll_seconds=poll_seconds)
    if isinstance(value, pd.DataFrame):
        return dict(columns=[str(column) for column in value.columns], rows=int(len(value)))
    if isinstance(value, dict):
        return {
            str(key): json_safe(item, poll_seconds=poll_seconds, role=str(key))
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [json_safe(item, poll_seconds=poll_seconds, role=role) for item in value]
    raise UnsafeEvidenceError(f"cannot serialize {type(value).__name__} without str()")
