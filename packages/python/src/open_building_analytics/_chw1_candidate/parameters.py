"""Handwritten CHW source-tuner adapter, preserving legacy removal and insertion order."""

from dataclasses import dataclass
from math import ceil

from ..openfdd_profile._codec import SqlLiteral
from .errors import Chw1Error
from .input import finite

CONTROLS = {
    "min_dt": (2.222222, 0.555556, 6.666667),
    "confirm_min": (15.0, 0.0, 60.0),
    "require_run_proof": (1.0, 0.0, 1.0),
}


@dataclass(frozen=True)
class Parameters:
    minimum: float
    require: float
    startup_rows: int
    confirmation: SqlLiteral


def prepare(root):
    poll = finite(root["pollSeconds"], "source_parameters", "/pollSeconds")
    if poll < 1:
        raise Chw1Error("source_parameters", "/pollSeconds", "poll_seconds must be finite and >= 1")
    raw = root["sourceTunerOverrides"]
    if not isinstance(raw, dict):
        raise Chw1Error(
            "source_parameters", "/sourceTunerOverrides", "Expected ordered tuner object"
        )
    overrides = raw.copy()
    if "require_operational_gate" in overrides:
        legacy = overrides.pop("require_operational_gate")
        overrides.setdefault("require_run_proof", legacy)
    for retired in ("startup_delay_min", "minimum_active_coverage_pct"):
        if retired in overrides:
            raise Chw1Error(
                "source_parameters", "/sourceTunerOverrides", f"CHW-1.{retired} was retired"
            )
    selected = {key: bounds[0] for key, bounds in CONTROLS.items()}
    for key, value in overrides.items():
        if key not in CONTROLS:
            raise Chw1Error(
                "source_parameters", "/sourceTunerOverrides", f"Unknown tuner {key} for CHW-1"
            )
        number = finite(value, "source_parameters", "/sourceTunerOverrides/" + key)
        _, low, high = CONTROLS[key]
        if not low <= number <= high:
            raise Chw1Error(
                "source_parameters", "/sourceTunerOverrides/" + key, "Tuner outside range"
            )
        selected[key] = number
    return Parameters(
        selected["min_dt"],
        selected["require_run_proof"],
        max(1, ceil(900.0 / poll)),
        SqlLiteral.from_float(selected["confirm_min"] * 60.0),
    )
