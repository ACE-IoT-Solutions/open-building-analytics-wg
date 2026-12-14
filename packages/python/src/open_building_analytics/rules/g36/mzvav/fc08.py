"""Supply/mixed temperature consistency in economizer state, with positive fan rise."""

from math import isfinite, sqrt


def predicate(values, params) -> bool | None:
    allowance = sqrt(params["supplyAirError"] ** 2 + params["mixedAirError"] ** 2)
    difference = (
        values["discharge_air_temperature"]
        - params["supplyFanTemperatureRise"]
        - values["mixed_air_temperature"]
    )
    return abs(difference) > allowance if isfinite(difference) else None
