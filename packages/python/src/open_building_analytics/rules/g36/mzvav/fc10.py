"""Mixed/outdoor-air disagreement in mechanical plus economizer cooling."""

from math import isfinite, sqrt

from ....core.operands import Operands


def predicate(values: Operands, params) -> bool | None:
    difference = (
        values.processed["mixed_air_temperature"]
        - values.processed["outdoor_air_temperature_reference"]
    )
    allowance = sqrt(params["mixedAirError"] ** 2 + params["outdoorAirError"] ** 2)
    return abs(difference) > allowance if isfinite(difference) else None
