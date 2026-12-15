"""Current APAR context and explicit normalization; no G36 state aliases."""

import math
from numbers import Real
from typing import TypedDict


class ContextResult(TypedDict):
    mode: int | None
    normalized: dict[str, float]
    reason: str | None


POLICY = "oba-apar-table-v1"
CLASSIFIER = "oba-apar-context-v1"


class APARError(ValueError):
    def __init__(self, code: str, path: str, message: str):
        self.code, self.path, self.message = code, path, message
        super().__init__(f"{code} {path}: {message}")


def scalar(value):
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (ValueError, OverflowError):
        return None


def normalize_commands(heating, cooling, mixing, minimum):
    """Normalize complete current command evidence, with explicit reason on failure."""
    h, c, d, endpoint = map(scalar, (heating, cooling, mixing, minimum))
    if h is None or c is None or d is None:
        return {}, "missing_command"
    if any(not 0 <= value <= 100 for value in (h, c, d)):
        return {}, "invalid_command"
    if endpoint is None:
        return {}, "missing_endpoint"
    if not 0 <= endpoint < 100:
        return {}, "invalid_endpoint"
    return {"h": h / 100, "c": c / 100, "d": (d - endpoint) / (100 - endpoint)}, None


def classify_context(
    occupied,
    heating=None,
    cooling=None,
    mixing=None,
    minimum=None,
    *,
    tolerances=None,
    supplied_mode=None,
    supplied=False,
) -> ContextResult:
    """Classify one row; supplied mode requires previously validated provenance."""
    t = tolerances if tolerances is not None else {"heating": 0.02, "cooling": 0.02, "mixing": 0.02}
    if not isinstance(t, dict) or set(t) != {"heating", "cooling", "mixing"}:
        raise APARError(
            "invalid_configuration", "/tolerances", "three explicit tolerances required"
        )
    if any(scalar(value) is None or not 0 <= value < 0.5 for value in t.values()):
        raise APARError(
            "invalid_configuration", "/tolerances", "finite tolerances in [0,.5) required"
        )
    occupancy = scalar(occupied)
    if occupancy is None:
        return {"mode": None, "normalized": {}, "reason": "unknown_occupancy"}
    if occupancy not in (0, 1):
        return {"mode": None, "normalized": {}, "reason": "invalid_occupancy"}
    if occupancy == 0:
        return {"mode": None, "normalized": {}, "reason": "unoccupied"}
    if supplied:
        mode = scalar(supplied_mode)
        reason = (
            "missing_mode" if mode is None else "invalid_mode" if mode not in range(1, 6) else None
        )
        return {
            "mode": int(mode) if mode is not None and reason is None else None,
            "normalized": {},
            "reason": reason,
        }
    values, reason = normalize_commands(heating, cooling, mixing, minimum)
    if reason:
        return {"mode": None, "normalized": {}, "reason": reason}
    h, c, d = values["h"], values["c"], values["d"]
    eh, ec, ed = t["heating"], t["cooling"], t["mixing"]
    if h > eh and d < ed and c < ec:
        mode = 1
    elif h < eh and ed < d < 1 - ed and c < ec:
        mode = 2
    elif h < eh and d > 1 - ed and c > ec:
        mode = 3
    elif h < eh and d < ed and c > ec:
        mode = 4
    else:
        mode = 5
    return {"mode": mode, "normalized": values, "reason": None}
