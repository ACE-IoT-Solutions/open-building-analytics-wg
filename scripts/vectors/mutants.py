"""Require independent slice vectors to kill plausible predicate mistakes."""

import json
import sys

import pandas as pd

from open_building_analytics import engine
from open_building_analytics.cards import repository_root
from open_building_analytics.conformance import compare
from open_building_analytics.core.operands import KernelResult
from open_building_analytics.rules.g36.mzvav.fc06 import predicate as fc6

ROOT = repository_root()


def fc1_inclusive(values, params):
    return (
        values["discharge_air_static_pressure"]
        <= values["discharge_air_static_pressure_setpoint"] - params["pressureError"]
        and values["supply_fan_speed_command"]
        >= params["fullLoadThreshold"] - params["fanSpeedError"]
    )


def fc1_drop_tolerance(values, params):
    return (
        values["discharge_air_static_pressure"] < values["discharge_air_static_pressure_setpoint"]
        and values["supply_fan_speed_command"]
        >= params["fullLoadThreshold"] - params["fanSpeedError"]
    )


def fc1_strict_fan(values, params):
    return (
        values["discharge_air_static_pressure"]
        < values["discharge_air_static_pressure_setpoint"] - params["pressureError"]
        and values["supply_fan_speed_command"]
        > params["fullLoadThreshold"] - params["fanSpeedError"]
    )


def fc2_raw_first(values, params):
    # Incorrectly choose a sensor before applying its distinct allowance.
    if values["return_air_temperature"] <= values["outdoor_air_temperature_reference"]:
        bound = values["return_air_temperature"] - params["returnAirError"]
    else:
        bound = values["outdoor_air_temperature_reference"] - params["outdoorAirError"]
    return values["mixed_air_temperature"] + params["mixedAirError"] < bound


def fc3_raw_first(values, params):
    if values["return_air_temperature"] >= values["outdoor_air_temperature_reference"]:
        bound = values["return_air_temperature"] + params["returnAirError"]
    else:
        bound = values["outdoor_air_temperature_reference"] + params["outdoorAirError"]
    return values["mixed_air_temperature"] - params["mixedAirError"] > bound


def fc6_mistake(kind):
    """Handwritten plausible mistakes applied around the native diagnostic interface."""

    def mutant(values, params):
        result = fc6(values, params)
        diagnostics = dict(result.diagnostics)
        if kind == "eligibility-false-healthy" and diagnostics["inputEligibility"] == 0:
            return KernelResult(False, diagnostics)
        if (
            kind == "epsilon-denominator"
            and abs(
                values.current["outdoor_air_temperature_reference"]
                - values.current["return_air_temperature"]
            )
            < 1e-6
        ):
            return KernelResult(None, diagnostics)
        actual = diagnostics["estimatedOutdoorAirFraction"]
        target = diagnostics["minimumOutdoorAirFraction"]
        if diagnostics["inputEligibility"] != 1 or actual is None or target is None:
            return result
        if kind == "fraction-from-means":
            returned = values["return_air_temperature"]
            outdoor = values["outdoor_air_temperature_reference"]
            if outdoor == returned:
                return KernelResult(None, diagnostics)
            actual = 100 * (
                (values.current["mixed_air_temperature"] - returned) / (outdoor - returned)
            )
        elif kind == "clamp-estimate":
            actual = min(100.0, max(0.0, actual))
        elif kind == "clamp-minimum":
            target = min(100.0, max(0.0, target))
        difference = abs(actual - target)
        raw = (
            difference >= params["outdoorAirFractionError"]
            if kind == "comparison-inclusive"
            else difference > params["outdoorAirFractionError"]
        )
        return KernelResult(raw, diagnostics)

    return mutant


MUTANTS = [
    ("g36.mzvav.fc01", "pressure-inclusive", fc1_inclusive),
    ("g36.mzvav.fc01", "drop-pressure-tolerance", fc1_drop_tolerance),
    ("g36.mzvav.fc01", "fan-strict", fc1_strict_fan),
    ("g36.mzvav.fc02", "raw-first-bound", fc2_raw_first),
    ("g36.mzvav.fc03", "raw-first-bound", fc3_raw_first),
    (
        "g36.mzvav.fc02",
        "comparison-inclusive",
        lambda v, p: v["mixed_air_temperature"] + p["mixedAirError"]
        <= min(
            v["return_air_temperature"] - p["returnAirError"],
            v["outdoor_air_temperature_reference"] - p["outdoorAirError"],
        ),
    ),
    (
        "g36.mzvav.fc03",
        "comparison-inclusive",
        lambda v, p: v["mixed_air_temperature"] - p["mixedAirError"]
        >= max(
            v["return_air_temperature"] + p["returnAirError"],
            v["outdoor_air_temperature_reference"] + p["outdoorAirError"],
        ),
    ),
    (
        "g36.mzvav.fc04",
        "count-inclusive",
        lambda v, p: v["transition_count"] >= p["maxTransitions"],
    ),
    ("g36.mzvav.fc04", "count-reversed", lambda v, p: v["transition_count"] < p["maxTransitions"]),
    (
        "g36.mzvav.fc05",
        "comparison-strict",
        lambda v, p: v["discharge_air_temperature"] + p["supplyAirError"]
        < v["mixed_air_temperature"] - p["mixedAirError"] + p["supplyFanTemperatureRise"],
    ),
    (
        "g36.mzvav.fc05",
        "fan-rise-sign",
        lambda v, p: v["discharge_air_temperature"] + p["supplyAirError"]
        <= v["mixed_air_temperature"] - p["mixedAirError"] - p["supplyFanTemperatureRise"],
    ),
    *[
        ("g36.mzvav.fc06", kind, fc6_mistake(kind))
        for kind in (
            "comparison-inclusive",
            "fraction-from-means",
            "clamp-estimate",
            "clamp-minimum",
            "epsilon-denominator",
            "eligibility-false-healthy",
        )
    ],
    ("oba.sensor.flatline", "range-strict", lambda v, p: v["rolling_range"] < p["rangeTolerance"]),
    (
        "oba.sensor.flatline",
        "range-reversed",
        lambda v, p: v["rolling_range"] >= p["rangeTolerance"],
    ),
]


def cases(rule_id):
    for card_path in (ROOT / "rules").rglob("card.yaml"):
        if json.loads(card_path.read_text())["id"] != rule_id:
            continue
        yield from sorted(card_path.parent.glob("vectors/*/case.json"))


def main():
    survivors = []
    for rule_id, name, mutant in MUTANTS:
        original = engine.PREDICATES[rule_id]
        engine.PREDICATES[rule_id] = mutant
        killed_by = []
        try:
            for path in cases(rule_id):
                case = json.loads(path.read_text())
                expected = json.loads((path.parent / "expected.json").read_text())
                # pandas supports round_trip; bundled parser stubs omit that valid option.
                # pyrefly: ignore [no-matching-overload]
                frame = pd.read_csv(path.parent / "input.csv", float_precision="round_trip")
                frame.index = pd.DatetimeIndex(pd.to_datetime(frame.pop("timestamp_utc"), utc=True))
                if compare(engine.run(rule_id, frame, case.get("params")).as_dict(), expected, 0):
                    killed_by.append(case["id"])
        finally:
            engine.PREDICATES[rule_id] = original
        print(
            f"{rule_id}/{name}: {'killed by ' + ', '.join(killed_by) if killed_by else 'SURVIVED'}"
        )
        if not killed_by:
            survivors.append(name)
    return bool(survivors)


if __name__ == "__main__":
    sys.exit(main())
