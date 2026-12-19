"""Finite semantic view and typed carrier diagnostics, independent of quality cleanup."""

import math
from numbers import Real
import numpy as np
import pandas as pd
from .catalog import OCCUPANCY


def cell(value, signal=False):
    if value is None or value is pd.NA or value is pd.NaT:
        return np.nan, "NULL"
    if isinstance(value, (bool, np.bool_)):
        return (value, "") if signal else (np.nan, "NON_NUMERIC")
    if not isinstance(value, Real):
        return np.nan, "NON_NUMERIC"
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return np.nan, "NON_NUMERIC"
    if not math.isfinite(number):
        return np.nan, "NON_FINITE"
    return number, ""


def prepare(frame, carriers):
    result = frame.copy()
    diagnostics, reasons = {}, {}
    for role in frame.columns:
        carrier = carriers.get(role, "numeric")
        if role in OCCUPANCY or carrier == "opaque":
            continue
        values, codes = [], []
        inherited = frame.attrs.get("_canonical_conversion_reasons", {}).get(role)
        for position, value in enumerate(frame[role].tolist()):
            number, code = cell(value, carrier == "signal")
            if inherited is not None and inherited.iloc[position]:
                code = inherited.iloc[position]
            values.append(number)
            codes.append(code)
        diagnostics[role] = frame[role].copy()
        reasons[role] = pd.Series(codes, index=frame.index, dtype=object)
        preserved_boolean = carrier == "signal" and any(
            isinstance(value, (bool, np.bool_)) for value in values
        )
        result[role] = pd.Series(
            values, index=frame.index, dtype=object if preserved_boolean else "float64", name=role
        )
    result.attrs.update(frame.attrs)
    result.attrs["_canonical_original_carriers"] = diagnostics
    result.attrs["_canonical_numeric_reasons"] = reasons
    return result


def column(frame, role):
    if role not in frame:
        return pd.Series(np.nan, index=frame.index, dtype="float64")
    return pd.to_numeric(frame[role], errors="coerce")
