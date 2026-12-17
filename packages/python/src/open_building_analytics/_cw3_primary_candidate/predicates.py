"""Private exact primary pandas predicates, disjoint from SQL aggregate kernels.

Open-FDD16b cookbook_catalog.py1956–2025. This module receives the already prepared
frame, preserving its dtypes. In particular OPT's wet-bulb remains uncoerced.
"""

from collections.abc import Mapping
from typing import Any, cast

import pandas as pd

WATER = "supply_condenser_water_temperature"
WETBULB = "weather_service_air_wet_bulb_temperature"
FANS = ("cooling_tower_fan_command", "supply_fan_command")


def parameter_number(parameters: Mapping[str, Any], key: str, default: float) -> float:
    try:
        value = parameters.get(key, default)
        return float(default) if value is None else float(value)
    except (TypeError, ValueError):
        return float(default)


def false_mask(frame: pd.DataFrame) -> pd.Series:
    return pd.Series(False, index=frame.index)


def full_fan(frame: pd.DataFrame) -> pd.Series:
    for role in FANS:
        if role in frame.columns and frame[role].notna().any():
            # Explicit source fraction representation: no magnitude/percent guess.
            numeric = cast(pd.Series, pd.to_numeric(frame[role], errors="coerce")).astype(float)
            return numeric.fillna(0).gt(0.5)
    return false_mask(frame)


def raw(rule: str, frame: pd.DataFrame, parameters: Mapping[str, Any]) -> pd.Series:
    if rule not in {"CW-APR-1", "CW-FAN-1", "CW-OPT-1"}:
        raise KeyError(rule)
    if WATER not in frame.columns:
        return false_mask(frame)
    if WETBULB not in frame.columns or frame[WETBULB].notna().sum() == 0:
        return false_mask(frame)
    water_present = cast(pd.Series, frame[WATER].notna())
    wetbulb_present = cast(pd.Series, frame[WETBULB].notna())
    if rule == "CW-OPT-1":
        approach = parameter_number(parameters, "cw_approach", 3.888889)
        slack = parameter_number(parameters, "cw_slack", 1.111111)
        numeric_water = cast(pd.Series, pd.to_numeric(frame[WATER], errors="coerce"))
        # Parenthesization and raw wet-bulb are source semantics, including errors.
        target = frame[WETBULB] + approach - slack
        return water_present & wetbulb_present & numeric_water.lt(target)
    if not any(role in frame.columns and frame[role].notna().any() for role in FANS):
        return false_mask(frame)
    if rule == "CW-APR-1":
        limit = parameter_number(parameters, "approach_max", 4.444444)
    else:
        approach = parameter_number(parameters, "cw_approach", 3.888889)
        excess = parameter_number(parameters, "excess_beyond_approach", 2.777778)
        limit = approach + excess
    # Source subtraction is eager before fan selection; no false-fan shortcut.
    difference = cast(pd.Series, pd.to_numeric(frame[WATER], errors="coerce")) - cast(
        pd.Series, pd.to_numeric(frame[WETBULB], errors="coerce")
    )
    return water_present & wetbulb_present & full_fan(frame) & difference.gt(limit)
