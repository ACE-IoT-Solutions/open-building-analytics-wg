"""Handwritten original condenser-water source tuner selection."""

from dataclasses import dataclass
from math import ceil, isfinite
from ..openfdd_profile._codec import SqlLiteral


class CwError(ValueError):
    def __init__(self, code: str, message: str, sqlstate: str | None = None):
        super().__init__(message)
        self.code, self.sqlstate = code, sqlstate


CONTROLS = {
    "CW-APR-1": {"approach_max": (4.444444, 2.777778, 8.333333)},
    "CW-FAN-1": {
        "cw_approach": (3.888889, 1.666667, 8.333333),
        "excess_beyond_approach": (2.777778, 1.111111, 11.111111),
    },
    "CW-OPT-1": {
        "cw_approach": (3.888889, 1.666667, 8.333333),
        "cw_slack": (1.111111, 0.277778, 3.333333),
    },
}


@dataclass(frozen=True)
class Parameters:
    rule: str
    values: dict[str, float]
    startup: int
    confirmation: SqlLiteral


def finite(value: object) -> float:
    if type(value) not in (int, float):
        raise CwError("invalid_input", "Finite numeric scalar required")
    assert isinstance(value, (int, float))
    try:
        result = float(value)
    except (OverflowError, ValueError) as error:
        raise CwError("invalid_input", "Finite numeric scalar required") from error
    if not isfinite(result):
        raise CwError("invalid_input", "Finite numeric scalar required")
    return result


def prepare(rule: str, poll: object, overrides: object) -> Parameters:
    if rule not in CONTROLS:
        raise CwError("unknown_rule", "Exact CW rule identity required")
    cadence = finite(poll)
    if cadence < 1:
        raise CwError("source_parameters", "poll_seconds must be at least one")
    if type(overrides) is not dict:
        raise CwError("source_parameters", "Ordered tuner object required")
    raw = overrides.copy()
    if "require_operational_gate" in raw:
        legacy = raw.pop("require_operational_gate")
        raw.setdefault("require_run_proof", legacy)
    retired = ["minimum_active_coverage_pct", "startup_delay_min"]
    if rule != "CW-OPT-1":
        retired.append("tower_fan_hi")
    if any(name in raw for name in retired):
        raise CwError("source_parameters", "Retired source tuner")
    controls = {
        **CONTROLS[rule],
        "confirm_min": (15.0, 0.0, 60.0),
        "require_run_proof": (1.0, 0.0, 1.0),
    }
    selected = {key: bounds[0] for key, bounds in controls.items()}
    for key, value in raw.items():
        if key not in controls:
            raise CwError("source_parameters", "Unknown source tuner")
        number = finite(value)
        _, low, high = controls[key]
        if not low <= number <= high:
            raise CwError("source_parameters", "Source tuner outside range")
        selected[key] = number
    return Parameters(
        rule,
        selected,
        max(1, ceil(600.0 / cadence)) if rule == "CW-OPT-1" else 0,
        SqlLiteral.from_float(selected["confirm_min"] * 60.0),
    )
