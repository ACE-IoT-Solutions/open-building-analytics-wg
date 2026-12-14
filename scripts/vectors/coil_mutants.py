"""Plausible cooling-command and signed reference-station predicate mistakes."""

from math import isfinite, sqrt


def command_mistake(kind):
    def mutant(values, params):
        command = values.current["cooling_valve_position_command"]
        if kind == "infer-command-fraction" and 0 <= command <= 1:
            command *= 100
        if not 0 <= command <= 100:
            return False if kind == "invalid-command-healthy" else None
        supply = (values.current if kind == "current-not-mean" else values.processed)[
            "discharge_air_temperature"
        ]
        bound = values.current["discharge_air_temperature_setpoint"] + params["supplyAirError"]
        hot = supply >= bound if kind == "temperature-inclusive" else supply > bound
        full = (
            command > params["fullCoolingCommand"]
            if kind == "command-strict"
            else command >= params["fullCoolingCommand"]
        )
        return hot and full

    return mutant


def station_mistake(kind, heating):
    coil = "heating" if heating else "cooling"
    entering_role = f"{coil}_coil_entering_air_temperature_reference"
    leaving_role = f"{coil}_coil_leaving_air_temperature_reference"

    def mutant(values, params):
        entering = (values.current if kind == "current-entering" else values.processed)[
            entering_role
        ]
        leaving = (values.current if kind == "current-leaving" else values.processed)[leaving_role]
        difference = leaving - entering if heating else entering - leaving
        if not isfinite(difference) and kind != "overflow-fault":
            return None
        if kind == "absolute":
            difference = abs(difference)
        errors = [params["enteringAirError"], params["leavingAirError"]]
        allowance = (
            sum(errors)
            if kind == "rss-as-sum"
            else max(errors)
            if kind == "rss-as-max"
            else sqrt(sum(error * error for error in errors))
        )
        sign = 1 if heating else -1
        if kind == "fan-sign":
            sign *= -1
        threshold = allowance + sign * params["includedFanTemperatureRise"]
        if kind == "floor-zero":
            threshold = max(0.0, threshold)
        return difference > threshold if kind == "comparison-strict" else difference >= threshold

    return mutant


KINDS = (
    "comparison-strict",
    "fan-sign",
    "absolute",
    "rss-as-sum",
    "rss-as-max",
    "current-entering",
    "current-leaving",
    "overflow-fault",
)
MUTANTS = [
    *[
        ("g36.mzvav.fc13", kind, command_mistake(kind))
        for kind in (
            "temperature-inclusive",
            "command-strict",
            "infer-command-fraction",
            "invalid-command-healthy",
            "current-not-mean",
        )
    ],
    *[("g36.mzvav.fc14", kind, station_mistake(kind, False)) for kind in (*KINDS, "floor-zero")],
    *[("g36.mzvav.fc15", kind, station_mistake(kind, True)) for kind in KINDS],
]
