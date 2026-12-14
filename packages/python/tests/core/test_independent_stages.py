"""Literal stage oracles, independent of every native stage implementation."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from open_building_analytics.core.csv_ingress import read_numeric_csv
from open_building_analytics.core.stages import (
    FanProof,
    StageConfig,
    StateGate,
    WindowSpec,
    evaluate_stages,
)
from test_operating_state import csv_inputs

ROOT = Path(__file__).resolve().parents[4]
STAGES = ROOT / "classifiers/g36-mzvav/stages"
DIAGNOSTICS = {
    "temperature": "averagedTemperature",
    "temperature_a": "averagedTemperatureA",
    "temperature_b": "averagedTemperatureB",
}


def test_csv_mixed_text_keeps_neighboring_numeric_observations(tmp_path):
    from open_building_analytics.core.timebase import timestamps, utc_index

    path = tmp_path / "mixed.csv"
    path.write_text(
        "timestamp_utc,fan,temperature\n"
        "1970-01-01T00:00:00Z,1,10\n"
        "1970-01-01T00:01:00Z,True,bad\n"
        "1970-01-01T00:02:00Z,1,12\n"
    )
    frame = read_numeric_csv(path)
    frame.index = utc_index(frame.pop("timestamp_utc"))
    config = StageConfig(
        FanProof("fan", "status", 0.05),
        (WindowSpec("temperature", 0, "averagedTemperature"),),
        None,
        ("temperature",),
        3600,
        0,
        0,
    )
    result = evaluate_stages(
        {"timestamps": timestamps(frame), "columns": frame.to_dict("list")},
        config,
        lambda operands: operands["temperature"] > 0,
    ).as_dict()
    assert result["raw"] == [True, None, True]
    assert result["confirmed"] == [True, None, True]
    assert result["summary"] == {
        "status": "fault",
        "reason": None,
        "faultSeconds": 60,
        "coveredSeconds": 60,
        "activeSeconds": 60,
    }


def configuration(case):
    windows = case.get(
        "smoothingWindows",
        [{"role": case.get("smoothedRole"), "seconds": case.get("windowSeconds")}],
    )
    proof = case["fanProof"]
    return StageConfig(
        FanProof(proof["column"], proof["source"], proof["threshold"]),
        tuple(WindowSpec(w["role"], w["seconds"], DIAGNOSTICS[w["role"]]) for w in windows),
        StateGate("operating_state", tuple(case["allowedStates"]))
        if "allowedStates" in case
        else None,
        tuple(case.get("currentRequiredRoles", [])),
        case["maxGapSeconds"],
        case["confirmationSeconds"],
        case["coverageFloor"],
    )


def predicate(kind):
    # Three fixed handwritten test kernels; no dynamic expression or oracle evaluation.
    if kind == "processed_temperature > 0":
        return lambda values: values["temperature"] > 0
    if kind == "processed_temperature > target":
        return lambda values: values["temperature"] > values["target"]
    if kind == "processed_temperature_a > 0 AND processed_temperature_b > 0":
        return lambda values: values["temperature_a"] > 0 and values["temperature_b"] > 0
    raise ValueError(f"unsupported test kernel: {kind}")


@pytest.mark.parametrize(
    "case_path", sorted(STAGES.glob("*/case.json")), ids=lambda p: p.parent.name
)
def test_hand_derived_stage_oracle(case_path):
    case = json.loads(case_path.read_text())
    expected = json.loads((case_path.parent / "expected.json").read_text())
    actual = evaluate_stages(
        csv_inputs(case_path.parent / "input.csv"),
        configuration(case),
        predicate(case["predicate"]),
    ).as_dict()
    # Hand diagnostics are asserted where authored; all series/summary fields are exact.
    assert {key: actual[key] for key in expected} == expected


def simple_config():
    return StageConfig(
        FanProof("fan", "status", 0.05),
        (WindowSpec("temperature", 0, "mean"),),
        None,
        (),
        3600,
        0,
        0,
    )


def test_zero_is_known_and_false_still_has_coverage():
    result = evaluate_stages(
        {"timestamps": [0, 60], "columns": {"fan": [1, 1], "temperature": [0, 0]}},
        simple_config(),
        lambda values: values["temperature"] > 0,
    )
    assert result.raw == [False, False]
    assert result.diagnostics["mean"] == [0, 0]
    assert result.summary == {
        "status": "pass",
        "reason": None,
        "activeSeconds": 60,
        "coveredSeconds": 60,
        "faultSeconds": 0,
    }


def test_unknown_callback_result_is_not_a_healthy_interval():
    result = evaluate_stages(
        {"timestamps": [0, 60], "columns": {"fan": [1, 1], "temperature": [10, 10]}},
        simple_config(),
        lambda _: None,
    )
    assert result.raw == [None, None]
    assert result.summary["reason"] == "no_coverage"
    assert result.summary["activeSeconds"] == 60


def test_unbound_columns_still_need_aligned_shapes():
    with pytest.raises(ValueError, match="length"):
        evaluate_stages(
            {"timestamps": [0], "columns": {"fan": [1], "temperature": [10], "unused": []}},
            simple_config(),
            lambda _: True,
        )


def test_duplicate_diagnostic_does_not_silently_overwrite_a_measurement():
    config = replace(
        simple_config(),
        windows=(WindowSpec("temperature", 0, "mean"), WindowSpec("other", 0, "mean")),
    )
    with pytest.raises(ValueError, match="duplicate"):
        evaluate_stages({"timestamps": [], "columns": {}}, config, lambda _: True)
