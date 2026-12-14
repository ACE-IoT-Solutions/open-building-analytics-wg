"""Signed cooling-coil reference-station drop, using the later Addendum p fan sign."""

from math import isfinite, sqrt

from ....core.operands import Operands


def predicate(values: Operands, params) -> bool | None:
    difference = (
        values.processed["cooling_coil_entering_air_temperature_reference"]
        - values.processed["cooling_coil_leaving_air_temperature_reference"]
    )
    allowance = sqrt(params["enteringAirError"] ** 2 + params["leavingAirError"] ** 2)
    return (
        difference >= allowance - params["includedFanTemperatureRise"]
        if isfinite(difference)
        else None
    )
