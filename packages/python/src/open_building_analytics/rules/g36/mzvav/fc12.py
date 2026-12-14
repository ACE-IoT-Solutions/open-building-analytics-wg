"""Supply/mixed-air consistency in cooling states, including equality."""

from ....core.operands import Operands


def predicate(values: Operands, params) -> bool:
    return (
        values.processed["discharge_air_temperature"]
        - params["supplyAirError"]
        - params["supplyFanTemperatureRise"]
        >= values.processed["mixed_air_temperature"] + params["mixedAirError"]
    )
