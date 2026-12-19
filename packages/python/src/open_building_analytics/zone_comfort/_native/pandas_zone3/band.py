"""Reachable stored-calendar band reader; original16b arithmetic/error order.

The three raw predicates do not consume its temperatures. Calendar construction
still reaches this reader, so its failures must not be erased as unused work.
"""

import math
from collections.abc import Mapping

LOWER_LIMIT = (65.0 - 32.0) * 5.0 / 9.0
UPPER_LIMIT = (80.0 - 32.0) * 5.0 / 9.0
DEFAULT_LOWER = (69.0 - 32.0) * 5.0 / 9.0
DEFAULT_UPPER = (75.0 - 32.0) * 5.0 / 9.0
DEADBAND = 10.0 / 9.0
EPSILON = 1e-9


def _number(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        # math.isfinite's integer conversion/OverflowError is source-visible.
        return float(value) if math.isfinite(value) else None
    if isinstance(value, str) and value.strip():
        try:
            number = float(value)
        except ValueError:
            return None
        return number if math.isfinite(number) else None
    return None


def validate(raw):
    if raw is None:
        raise ValueError("zone_band is missing (expected {lo_c, hi_c} in degC)")
    if not isinstance(raw, Mapping):
        raise ValueError("zone_band must be {lo_c, hi_c} in degC")
    lower, upper = _number(raw.get("lo_c")), _number(raw.get("hi_c"))
    if lower is None or upper is None:
        raise ValueError("zone_band lo_c and hi_c must both be finite numbers (degC)")
    if lower > upper:
        raise ValueError(f"zone_band is inverted: lo_c ({lower}) is above hi_c ({upper})")
    lower = min(UPPER_LIMIT, max(LOWER_LIMIT, lower))
    upper = min(UPPER_LIMIT, max(LOWER_LIMIT, upper))
    if upper - lower < DEADBAND - EPSILON:
        if lower + DEADBAND <= UPPER_LIMIT + EPSILON:
            upper = min(UPPER_LIMIT, lower + DEADBAND)
        else:
            lower, upper = UPPER_LIMIT - DEADBAND, UPPER_LIMIT
    return {"lo_c": lower, "hi_c": upper}


def resolve(raw):
    default = {"lo_c": DEFAULT_LOWER, "hi_c": DEFAULT_UPPER}
    if raw is None:
        return {**default, "source": "default", "reason": "no saved band"}
    try:
        return {**validate(raw), "source": "saved"}
    except ValueError as error:
        return {**default, "source": "default", "reason": str(error)}
