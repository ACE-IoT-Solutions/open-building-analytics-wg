"""Separately frozen pre-native bank, arithmetic and eligibility witnesses."""

import json

import pytest

from open_building_analytics.apar import evaluate
from .helpers import ROOT, base, document, frame
from .test_apar_temporal import stage_case

SUPPLEMENTS = document("review-supplement/temporal-oracles.json")["cases"]
ARITHMETIC = document("arithmetic-eligibility-oracles.json")["cases"]


def test_gap_reseeds_nonconstant_bank():
    case = json.loads(
        (ROOT / "docs/evidence/apar-s5-supplement/bank-reset-oracle.json").read_text()
    )["case"]
    actual, _ = stage_case({**case, "threshold": 80}, case["parameters"])
    assert actual["diagnostics"]["averagedMixedAirTemperature"] == case["expected"]["mean"]
    for name in ("raw", "confirmed", "summary"):
        assert actual[name] == case["expected"][name]


def test_dynamic_minimum_is_normalized_before_ewma():
    case = SUPPLEMENTS[0]
    card, binding, params = base(24)
    # The frozen normalization witness explicitly includes heating even though
    # Rule24 does not need a heating bank. Bind it honestly for its current diagnostic.
    binding["commands"]["heatingColumn"] = "heating_valve_position_command"
    params.update(
        {
            {"damperAllowance": "damperTolerance", "coolingAllowance": "coolingTolerance"}.get(
                k, k
            ): v
            for k, v in case["parameters"].items()
        }
    )
    data = frame(
        case["times"],
        case["occupied"],
        case["mode"],
        heating_valve_position_command=case["heatingCommandPercent"],
        cooling_valve_position_command=case["coolingCommandPercent"],
        outdoor_air_intake_damper_position_command=case["mixingCommandPercent"],
        effective_minimum_mixing_command_position=case["minimumMixingCommandPercent"],
    )
    actual = evaluate(card, data, params, apar_binding=binding)
    expected = case["expected"]
    for name in ("raw", "confirmed", "summary"):
        assert actual[name] == expected[name]
    for diagnostic, name in (
        ("normalizedHeatingCommand", "normalizedHeating"),
        ("normalizedCoolingCommand", "normalizedCooling"),
        ("normalizedMixingCommand", "normalizedMixing"),
        ("averagedMixingCommand", "mixingMean"),
        ("averagedCoolingCommand", "coolingMean"),
    ):
        assert actual["diagnostics"][diagnostic] == expected[name]


@pytest.mark.parametrize("case", [SUPPLEMENTS[1], ARITHMETIC[0]], ids=lambda c: c["id"])
def test_overflow_retains_banks_and_clocks(case):
    card, binding, params = base(7)
    params.update(case["parameters"])
    actual = evaluate(
        card,
        frame(
            case["times"],
            case["occupied"],
            case["mode"],
            discharge_air_temperature=case["supply"],
            mixed_air_temperature=case["mixed"],
        ),
        params,
        apar_binding=binding,
    )
    expected = case.get("expected", case)
    for name in ("raw", "confirmed", "summary"):
        assert actual[name] == expected[name]
    supply_mean = expected.get("supplyMean", case.get("expectedSupplyMean"))
    mixed_mean = expected.get("mixedMean", case.get("expectedMixedMean"))
    assert actual["diagnostics"]["averagedSupplyAirTemperature"] == supply_mean
    assert actual["diagnostics"]["averagedMixedAirTemperature"] == mixed_mean
    flags = [int(value is not None) for value in expected["arithmeticDiagnostic"]]
    assert actual["diagnostics"]["unrepresentableArithmetic"] == flags


@pytest.mark.parametrize("case", ARITHMETIC[1:3], ids=lambda c: c["id"])
def test_fraction_eligibility_is_not_healthy(case):
    card, binding, params = base(2)
    params.update(case["parameters"])
    actual = evaluate(
        card,
        frame(
            case["times"],
            case["occupied"],
            case["mode"],
            mixed_air_temperature=case["mixed"],
            return_air_temperature=case["return"],
            outdoor_air_intake_temperature=case["outdoor"],
        ),
        params,
        apar_binding=binding,
    )
    for name in ("raw", "confirmed", "summary"):
        assert actual[name] == case[name]
    assert actual["diagnostics"]["inputEligibility"] == list(map(int, case["inputEligibility"]))
