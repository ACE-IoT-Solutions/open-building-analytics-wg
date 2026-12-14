"""Supply/mixed-air consistency in heating state, including positive fan rise."""


def predicate(values, params):
    return (
        values["discharge_air_temperature"] + params["supplyAirError"]
        <= values["mixed_air_temperature"]
        - params["mixedAirError"]
        + params["supplyFanTemperatureRise"]
    )
