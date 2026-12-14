"""Static reviewed role/diagnostic names; no expression or numerical generation."""

MEANS = {
    "discharge_air_temperature": "averagedSupplyAirTemperature",
    "mixed_air_temperature": "averagedMixedAirTemperature",
    "return_air_temperature": "averagedReturnAirTemperature",
    "outdoor_air_temperature_reference": "averagedOutdoorAirTemperature",
    "cooling_coil_entering_air_temperature_reference": "averagedCoolingCoilEnteringAirTemperatureReference",
    "cooling_coil_leaving_air_temperature_reference": "averagedCoolingCoilLeavingAirTemperatureReference",
    "heating_coil_entering_air_temperature_reference": "averagedHeatingCoilEnteringAirTemperatureReference",
    "heating_coil_leaving_air_temperature_reference": "averagedHeatingCoilLeavingAirTemperatureReference",
}
EXTRAS = [
    "temperatureSeparation",
    "estimatedOutdoorAirFraction",
    "minimumOutdoorAirFraction",
    "inputEligibility",
]


def diagnostics(card):
    legacy = {
        "g36.mzvav.fc01": ["averagedPressure", "rawInstant", "modeSuppressed", "testModeActive"],
        "g36.mzvav.fc04": ["transitionCount", "modeSuppressed", "testModeActive"],
        "oba.sensor.flatline": ["rollingRange"],
    }
    if card["id"] in legacy:
        return legacy[card["id"]]
    names = [MEANS[w["role"]] for w in card["pipeline"]["smoothing"]["windows"]]
    return (
        names
        + ["modeSuppressed", "testModeActive"]
        + (EXTRAS if card["id"] == "g36.mzvav.fc06" else [])
    )
