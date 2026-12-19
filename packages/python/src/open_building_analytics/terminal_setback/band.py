"""Reached stored zone-band owner; Source-defined clamps are not new API guards."""

import math
from collections.abc import Mapping

LOW = (65.0 - 32.0) * 5.0 / 9.0
HIGH = (80.0 - 32.0) * 5.0 / 9.0
DEFAULT_LOW = (69.0 - 32.0) * 5.0 / 9.0
DEFAULT_HIGH = (75.0 - 32.0) * 5.0 / 9.0
DEADBAND = 10.0 / 9.0
EPSILON = 1e-9
PAIRS = (("zone_t_lo", "zone_t_hi"), ("comfort_low", "comfort_high"), ("zone_lo", "zone_hi"))


def number(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value) if math.isfinite(value) else None
    if isinstance(value, str) and value.strip():
        try:
            parsed = float(value)
        except ValueError:
            return None
        return parsed if math.isfinite(parsed) else None
    return None


def validate(raw):
    if raw is None:
        raise ValueError("zone_band is missing (expected {lo_c, hi_c} in degC)")
    if not isinstance(raw, Mapping):
        raise ValueError("zone_band must be {lo_c, hi_c} in degC")
    low, high = number(raw.get("lo_c")), number(raw.get("hi_c"))
    if low is None or high is None:
        raise ValueError("zone_band lo_c and hi_c must both be finite numbers (degC)")
    if low > high:
        raise ValueError(f"zone_band is inverted: lo_c ({low}) is above hi_c ({high})")
    low, high = min(HIGH, max(LOW, low)), min(HIGH, max(LOW, high))
    if high - low < DEADBAND - EPSILON:
        if low + DEADBAND <= HIGH + EPSILON:
            high = min(HIGH, low + DEADBAND)
        else:
            low, high = HIGH - DEADBAND, HIGH
    return dict(lo_c=low, hi_c=high)


def resolve(raw):
    if raw is None:
        return dict(lo_c=DEFAULT_LOW, hi_c=DEFAULT_HIGH, source="default", reason="no saved band")
    try:
        return dict(**validate(raw), source="saved")
    except ValueError as error:
        return dict(lo_c=DEFAULT_LOW, hi_c=DEFAULT_HIGH, source="default", reason=str(error))


def apply(params, band, explicit=()):
    output = dict(params)
    if not band:
        return output
    tuned = set(explicit)
    low, high = float(band["lo_c"]), float(band["hi_c"])
    for low_key, high_key in PAIRS:
        if low_key not in output or high_key not in output:
            continue
        left, right = low_key in tuned, high_key in tuned
        if left and right:
            continue
        if not left and not right:
            output[low_key], output[high_key] = low, high
        elif left:
            if high - float(output[low_key]) >= DEADBAND - EPSILON:
                output[high_key] = high
        elif float(output[high_key]) - low >= DEADBAND - EPSILON:
            output[low_key] = low
    return output
