"""Signed heating-coil reference-station rise, including qualified fan heat."""

from math import isfinite, sqrt

from ....core.operands import Operands


def predicate(values: Operands, params) -> bool | None:
    difference = (
        values.processed["heating_coil_leaving_air_temperature_reference"]
        - values.processed["heating_coil_entering_air_temperature_reference"]
    )
    allowance = sqrt(params["enteringAirError"] ** 2 + params["leavingAirError"] ** 2)
    return (
        difference >= allowance + params["includedFanTemperatureRise"]
        if isfinite(difference)
        else None
    )
