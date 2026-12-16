"""Separate canonical and source-tuner adapters; literal routes are never inferred."""

from dataclasses import dataclass
from math import ceil
from typing import Never

from ..openfdd_profile._codec import SqlLiteral
from .admission import Oa1Error
from .input import closed, finite

CONTROLS = {
    "confirm_min": (15.0, 0.0, 60.0),
    "min_oa_frac": (15.0, 5.0, 40.0),
    "oa_min_margin_pct": (5.0, 0.0, 20.0),
    "oat_rat_guard": (1.222222, 0.277778, 3.333333),
    "require_run_proof": (1.0, 0.0, 1.0),
}
CANONICAL = {
    "pollSeconds": (300.0, 1.0, None),
    "confirmationSeconds": (900.0, 0.0, 3600.0),
    "minimumOutdoorAirPercent": CONTROLS["min_oa_frac"],
    "minimumMarginPercentPoints": CONTROLS["oa_min_margin_pct"],
    "outdoorReturnGuardK": CONTROLS["oat_rat_guard"],
    "requireRunProof": CONTROLS["require_run_proof"],
}
# Pinned upstream catalog's OA-1 retired-parameter diagnostic, not a new policy.
RETIREMENT_NOTE = (
    "#1671: one user-facing timer per rule. The startup and mode-change delays, "
    "the active-coverage floor, the retired operational gate, join and gap plumbing "
    "are fixed internal constants (internal_constants; the shipped defaults, so "
    "results do not change). A saved value for a retired key is ignored when read "
    "and reported as a migration; new saves reject it."
)


@dataclass(frozen=True)
class Parameters:
    minimum: float
    margin: float
    guard: float
    require: float
    startup_rows: int
    confirmation: SqlLiteral


def _source_error(message) -> Never:
    raise Oa1Error("source_parameters", "/parameterization/overrides", message)


def _poll(value):
    poll = finite(value, "parameters", "/parameterization/pollSeconds")
    if poll < 1:
        raise Oa1Error(
            "parameters", "/parameterization/pollSeconds", "poll_seconds must be finite and >= 1"
        )
    return poll


def _source(overrides):
    if not isinstance(overrides, dict):
        raise Oa1Error(
            "parameters", "/parameterization/overrides", "Expected ordered source tuner object"
        )
    selected = {key: limits[0] for key, limits in CONTROLS.items()}
    overrides = overrides.copy()
    if "require_operational_gate" in overrides:
        legacy = overrides.pop("require_operational_gate")
        overrides.setdefault("require_run_proof", legacy)
    for retired in ("startup_delay_min", "minimum_active_coverage_pct"):
        if retired in overrides:
            _source_error(f"OA-1.{retired} was retired: {RETIREMENT_NOTE}")
    for key, value in overrides.items():
        if key not in CONTROLS:
            _source_error(
                f"Unknown tuner {key} for OA-1; use catalog keys (confirm_min is minutes)"
            )
        try:
            number = finite(value, "parameters", "")
        except Oa1Error as error:
            raise Oa1Error(
                "source_parameters",
                "/parameterization/overrides",
                f"{key} must be a finite number",
            ) from error
        _, low, high = CONTROLS[key]
        if not low <= number <= high:
            _source_error(f"{key} outside [{low}, {high}]")
        selected[key] = number
    return selected


def parameters(value):
    if not isinstance(value, dict):
        raise Oa1Error("parameters", "/parameterization", "Expected explicit parameter adapter")
    if value.get("adapter") == "source-tuner-v1":
        closed(
            value, ("adapter", "pollSeconds", "overrides"), (), "parameters", "/parameterization"
        )
        poll = _poll(value["pollSeconds"])
        selected = _source(value["overrides"])
    elif value.get("adapter") == "canonical-v1":
        closed(value, ("adapter", "values"), (), "parameters", "/parameterization")
        values = closed(value["values"], (), CANONICAL, "parameters", "/parameterization/values")
        canonical = {}
        for key, (default, low, high) in CANONICAL.items():
            number = finite(
                values.get(key, default), "parameters", "/parameterization/values/" + key
            )
            if number < low or (high is not None and number > high):
                raise Oa1Error(
                    "parameters",
                    "/parameterization/values/" + key,
                    "Canonical parameter outside range",
                )
            canonical[key] = number
        poll = canonical["pollSeconds"]
        selected = {
            "confirm_min": canonical["confirmationSeconds"] / 60.0,
            "min_oa_frac": canonical["minimumOutdoorAirPercent"],
            "oa_min_margin_pct": canonical["minimumMarginPercentPoints"],
            "oat_rat_guard": canonical["outdoorReturnGuardK"],
            "require_run_proof": canonical["requireRunProof"],
        }
    else:
        raise Oa1Error("parameters", "/parameterization/adapter", "Unknown parameter adapter")
    return Parameters(
        selected["min_oa_frac"],
        selected["oa_min_margin_pct"],
        selected["oat_rat_guard"],
        selected["require_run_proof"],
        max(1, ceil(600.0 / poll)),
        SqlLiteral.from_float(selected["confirm_min"] * 60.0),
    )
