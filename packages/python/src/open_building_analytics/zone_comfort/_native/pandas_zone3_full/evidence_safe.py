"""Source-safe parameter serialization, preserving its natural unknown-type error."""

import numpy as np
import pandas as pd

from ..zone_shared.evidence import intervals, summary


class UnsafeEvidenceError(TypeError):
    """Source result/parameter value cannot be serialized without str()."""


def safe(value, role="", poll=300.0):
    if value is None or isinstance(value, (str, int, bool)):
        return value
    if isinstance(value, float):
        return None if value != value or np.isinf(value) else float(value)
    if isinstance(value, np.generic):
        return safe(value.item(), role, poll)
    if isinstance(value, pd.Timestamp):
        return str(value)
    if isinstance(value, pd.Series):
        name = role or str(value.name or "series")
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
        return {"columns": [str(column) for column in value.columns], "rows": int(len(value))}
    if isinstance(value, dict):
        return {str(key): safe(item, str(key), poll) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [safe(item, role, poll) for item in value]
    raise UnsafeEvidenceError(f"cannot serialize {type(value).__name__} without str()")
