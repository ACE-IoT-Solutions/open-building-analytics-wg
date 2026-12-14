"""Mixed air below both error-adjusted source temperatures (SI)."""


def predicate(values, params):
    return values["mixed_air_temperature"] + params["mixedAirError"] < min(
        values["return_air_temperature"] - params["returnAirError"],
        values["outdoor_air_temperature_reference"] - params["outdoorAirError"],
    )
