"""Resolve reviewed card plans into the native independent-measurement pipeline."""

from .core.stage_controls import ModeChange, Startup, TestMode
from .core.stages import FanProof, StageConfig, StateGate, WindowSpec, evaluate_stages
from .core.timebase import timestamps
from .rules.g36.mzvav.fc06 import DIAGNOSTICS as FC06_DIAGNOSTICS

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


def evaluate(frame, card, parameters, predicate):
    """Bind explicit card fields; handwritten predicates remain native Python."""
    pipeline = card["pipeline"]
    proof = pipeline["runProof"]
    mode = pipeline.get("modeChangeSuppression")
    test = pipeline.get("testMode")
    gate = pipeline.get("operatingStateGate")
    required = tuple(item["name"] for item in card["roles"]["required"])
    config = StageConfig(
        fan=FanProof(proof["statusRole"], "status", proof["threshold"]),
        windows=tuple(
            WindowSpec(item["role"], parameters[item["secondsParameter"]], MEANS[item["role"]])
            for item in pipeline["smoothing"]["windows"]
        ),
        gate=StateGate(gate["role"], tuple(gate["allowedStates"])) if gate else None,
        current_required=required,
        max_gap_seconds=parameters[pipeline["maxGap"]["secondsParameter"]],
        confirmation_seconds=parameters[pipeline["confirmation"]["secondsParameter"]],
        coverage_floor=parameters[pipeline["coverageFloor"]["fractionParameter"]],
        startup=Startup(parameters[pipeline["holdoff"]["secondsParameter"]]),
        mode_change=ModeChange(mode["lastChangedRole"], parameters[mode["secondsParameter"]])
        if mode
        else None,
        test_mode=TestMode(
            parameters[test["startedAtParameter"]], parameters[test["durationParameter"]]
        )
        if test
        else None,
        computed_diagnostics=FC06_DIAGNOSTICS if card["id"] == "g36.mzvav.fc06" else (),
    )
    return evaluate_stages(
        {"timestamps": timestamps(frame), "columns": frame.to_dict("list")},
        config,
        lambda values: predicate(values, parameters),
    )
