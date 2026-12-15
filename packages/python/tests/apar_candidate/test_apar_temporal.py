"""Frozen stage/hour/default controls projected onto equivalent handwritten rules."""

import pytest

from open_building_analytics.apar import evaluate
from .helpers import base, document, expand, frame

TEMPORAL = document("temporal-oracles.json")
SUMMARY = document("summary-precedence-oracles.json")
DEFAULTS = document("default-timing-oracles.json")
HOUR = document("transition-hour-oracles.json")


def stage_case(case, parameters):
    # For these nonnegative hand temperatures: Rule1 with S=0, fs=0, et=5
    # gives 0 < M-5. Rule25 with target0 gives abs(S)>5 and supports mode switches.
    number = 25 if parameters.get("allowedModes") == [1, 2] else 1
    card, binding, overrides = base(number)
    overrides.update({key: value for key, value in parameters.items() if key != "allowedModes"})
    overrides["temperatureAllowance"] = case.get("threshold", 5)
    if number == 1:
        overrides["supplyFanRise"] = 0
    data = frame(
        case["times"],
        case["occupied"],
        case["mode"],
        discharge_air_temperature=case["temperature"] if number == 25 else [0] * len(case["times"]),
        **(
            {"discharge_air_temperature_setpoint": [0] * len(case["times"])}
            if number == 25
            else {"mixed_air_temperature": case["temperature"]}
        ),
    )
    return evaluate(card, data, overrides, apar_binding=binding), number


@pytest.mark.parametrize("case", TEMPORAL["cases"], ids=lambda c: c["id"])
def test_frozen_temporal(case):
    parameters = {**TEMPORAL["parameters"], **case.get("parameters", {})}
    actual, number = stage_case(case, parameters)
    expected = case["expected"]
    for name in ("raw", "confirmed"):
        assert actual[name] == expected[name]
    key = "averagedSupplyAirTemperature" if number == 25 else "averagedMixedAirTemperature"
    assert actual["diagnostics"][key] == expected["mean"]
    for name in ("activeSeconds", "coveredSeconds", "faultSeconds", "status", "reason"):
        if name in expected:
            assert actual["summary"][name] == expected[name]


@pytest.mark.parametrize("case", SUMMARY["cases"], ids=lambda c: c["id"])
def test_frozen_summary_precedence(case):
    actual, _ = stage_case(case, SUMMARY["parameters"])
    for name in ("raw", "confirmed", "summary"):
        assert actual[name] == case[name]


@pytest.mark.parametrize("case", DEFAULTS["cases"], ids=lambda c: c["id"])
def test_frozen_default_clock(case):
    clock = case["times"]
    projected = {
        "times": [clock["start"] + i * clock["step"] for i in range(clock["count"])],
        **{key: expand(case[key]) for key in ("occupied", "mode", "temperature")},
    }
    actual, _ = stage_case(projected, DEFAULTS["parameters"])
    assert actual["raw"] == expand(case["expectedRaw"])
    assert actual["confirmed"] == expand(case["expectedConfirmed"])
    assert actual["summary"] == case["summary"]
    if "expectedMean" in case:
        assert actual["diagnostics"]["averagedSupplyAirTemperature"] == expand(case["expectedMean"])


@pytest.mark.parametrize("case", HOUR["cases"], ids=lambda c: c["id"])
def test_frozen_hour_counts(case):
    card, binding, parameters = base(28)
    parameters.update(
        {
            name: value
            for name, value in HOUR["parameters"].items()
            if name not in {"modeDelaySeconds", "ruleDelaySeconds"}
        }
    )
    # Historical hand controls explicitly show bypassed delays; Rule28 cards omit
    # those ineffective parameters rather than accepting misleading overrides.
    clock = case["times"]
    times = [clock["start"] + i * clock["step"] for i in range(clock["count"])]
    actual = evaluate(
        card,
        frame(times, expand(case["occupied"]), expand(case["mode"])),
        parameters,
        apar_binding=binding,
    )
    assert actual["raw"] == expand(case["expectedRaw"])
    assert actual["confirmed"] == expand(case["expectedConfirmed"])
    assert actual["summary"] == case["summary"]
    if "expectedCount" in case:
        expected = expand(case["expectedCount"])
        # The agreed output intentionally hides partial-hour diagnostic counts.
        for index, raw in enumerate(actual["raw"]):
            assert actual["diagnostics"]["transitionCount"][index] == (
                expected[index] if raw is not None else None
            )
    assert actual["diagnostics"]["trueElapsedSeconds"] == [None] * len(times)
