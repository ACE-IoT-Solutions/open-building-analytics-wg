"""Private lossless evidence summaries/parameter JSON, not source-engine wrappers.

Witness16b evidence.py16–114 and base.py88–96. Series metrics deliberately use
source hours ordering; complete data remain owned separately by the rule result.
"""

import hashlib
import json
from typing import Any, cast

import numpy as np
import pandas as pd

from .time import hours


class UnsafeEvidenceError(TypeError):
    """Private source-compatible unrepresentable-evidence category."""


def timestamp(value: Any) -> str | None:
    if value is None or isinstance(value, float) and np.isnan(value):
        return None
    return str(pd.Timestamp(value))


def intervals(mask: pd.Series, poll_seconds: float = 300.0) -> list[dict[str, Any]]:
    flags = mask.fillna(False).astype(bool)
    if not flags.any():
        return []
    groups = flags.ne(flags.shift()).cumsum()
    result = []
    for _, group in cast(pd.Series, flags[flags]).groupby(groups):
        restored = group.reindex(flags.index).fillna(False)
        result.append(
            {
                "first": timestamp(group.index[0]),
                "last": timestamp(group.index[-1]),
                "count": int(len(group)),
                "duration": round(hours(restored, poll_seconds), 4),
            }
        )
    return result


def series_summary(
    series: pd.Series,
    role: str,
    valid: pd.Series | None = None,
    poll_seconds: float = 300.0,
) -> dict[str, Any]:
    numeric = cast(pd.Series, pd.to_numeric(series, errors="coerce"))
    flags = numeric.notna() if valid is None else valid
    flags = flags.reindex(series.index).fillna(False).astype(bool)
    sample = cast(pd.Series, numeric[flags])
    first = last = None
    if flags.any() and isinstance(series.index, pd.DatetimeIndex):
        selected = series.index[flags]
        first, last = timestamp(selected[0]), timestamp(selected[-1])
    return {
        "role": role,
        "count": int(flags.sum()),
        "duration": round(hours(flags, poll_seconds), 4),
        "first": first,
        "last": last,
        "min": float(sample.min()) if len(sample) else None,
        "max": float(sample.max()) if len(sample) else None,
        "median": float(sample.median()) if len(sample) else None,
        "valid_coverage": round(float(flags.mean()) if len(flags) else 0.0, 4),
    }


def safe(value: Any, poll_seconds: float = 300.0, role: str = "") -> Any:
    if value is None or isinstance(value, (str, int, bool)):
        return value
    if isinstance(value, float):
        return None if value != value or np.isinf(value) else float(value)
    if isinstance(value, np.generic):
        return safe(value.item(), poll_seconds, role)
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
            summary = series_summary(value.astype(float), name, poll_seconds=poll_seconds)
            summary["fault_intervals"] = intervals(value.fillna(False).astype(bool), poll_seconds)
            return summary
        return series_summary(value, name, poll_seconds=poll_seconds)
    if isinstance(value, pd.DataFrame):
        return {"columns": [str(column) for column in value.columns], "rows": int(len(value))}
    if isinstance(value, dict):
        return {str(key): safe(item, poll_seconds, str(key)) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [safe(item, poll_seconds, role) for item in value]
    raise UnsafeEvidenceError(f"cannot serialize {type(value).__name__} without str()")


def fingerprint(rule: str, parameters: dict) -> str:
    payload = {"rule_id": rule, "params": safe(parameters), "gates": True}
    return hashlib.sha1(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()[:12]
