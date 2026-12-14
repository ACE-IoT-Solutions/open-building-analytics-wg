"""Thermal outdoor-air estimate versus the current active minimum fraction (SI)."""

from math import isfinite

from ....core.operands import KernelResult, Operands

DIAGNOSTICS = (
    "temperatureSeparation",
    "estimatedOutdoorAirFraction",
    "minimumOutdoorAirFraction",
    "inputEligibility",
)


def finite(value: float) -> float | None:
    return value if isfinite(value) else None


def predicate(values: Operands, params) -> KernelResult:
    current, averaged = values.current, values.processed
    mixed = current["mixed_air_temperature"]
    returned = current["return_air_temperature"]
    outdoor = current["outdoor_air_temperature_reference"]
    minimum = current["active_minimum_outdoor_air_volume_flow_rate_setpoint"]
    total = current["air_handling_unit_total_air_volume_flow_rate"]
    denominator = finite(outdoor - returned)
    numerator = finite(mixed - returned)
    separation = finite(
        abs(averaged["return_air_temperature"] - averaged["outdoor_air_temperature_reference"])
    )
    estimated = (
        finite(100 * (numerator / denominator))
        if denominator is not None and denominator != 0 and numerator is not None
        else None
    )
    target = finite(100 * (minimum / total)) if total > 0 and minimum >= 0 else None
    domain_valid = outdoor != returned and total > 0 and minimum >= 0
    eligible = (
        False
        if not domain_valid
        else None
        if separation is None
        else separation >= params["minimumTemperatureSeparation"]
    )
    raw = None
    if eligible is True and estimated is not None and target is not None:
        difference = finite(abs(estimated - target))
        if difference is not None:
            raw = difference > params["outdoorAirFractionError"]
    return KernelResult(
        raw,
        {
            "temperatureSeparation": separation,
            "estimatedOutdoorAirFraction": estimated,
            "minimumOutdoorAirFraction": target,
            "inputEligibility": None if eligible is None else float(eligible),
        },
    )
