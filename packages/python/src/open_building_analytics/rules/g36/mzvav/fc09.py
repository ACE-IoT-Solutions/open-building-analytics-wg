"""Outdoor-air mean cannot provide the current supply target in economizer state."""

from ....core.operands import Operands


def predicate(values: Operands, params) -> bool:
    return (
        values.processed["outdoor_air_temperature_reference"] - params["outdoorAirError"]
        > values.current["discharge_air_temperature_setpoint"]
        - params["supplyFanTemperatureRise"]
        + params["supplyAirError"]
    )
