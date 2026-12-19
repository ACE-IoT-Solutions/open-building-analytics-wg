"""Authored canonical numeric-display owner; raw/admitted signal semantics stay separate."""

import numpy as np
import pandas as pd


def signal(series, role):
    """Project an already admitted signal into fresh numeric display storage only."""
    # Keep dispatch explicit: no truth coercion or arithmetic on finite numbers/negativezero.
    values = []
    for value in series.tolist():
        if isinstance(value, (bool, np.bool_)):
            values.append(1.0 if value else 0.0)
        else:
            values.append(value)
    result = pd.Series(values, index=series.index, dtype="float64", name=series.name)
    result.attrs.update(series.attrs)
    units = dict(series.attrs.get("role_units", {}))
    units[role] = "1"
    result.attrs["role_units"] = units
    return result


def indicator(series):
    """Stamp newly derived motor-on's unit without mutating the command/raw unit map."""
    result = series.copy()
    result.attrs.update(series.attrs)
    units = dict(series.attrs.get("role_units", {}))
    units["motor-on"] = "1"
    result.attrs["role_units"] = units
    return result
