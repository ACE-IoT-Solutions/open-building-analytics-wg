"""Handwritten shared Source-unit numeric primitives for the raw zone rules."""

import pandas as pd


def parameter(parameters, key, default):
    """Preserve the original float/get order and its narrow recovery classes."""
    try:
        value = parameters.get(key, default)
        return float(value) if value is not None else float(default)
    except (TypeError, ValueError):
        return float(default)


def numeric_column(frame, name):
    if name in frame.columns:
        return pd.to_numeric(frame[name], errors="coerce")
    return pd.Series(float("nan"), index=frame.index, dtype=float)


def fraction_command(series):
    """This role is explicitly fractional; no magnitude guess or /100 stage."""
    if series is None:
        return pd.Series(dtype=float)
    return pd.to_numeric(series, errors="coerce").astype(float)
