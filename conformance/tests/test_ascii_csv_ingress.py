"""Pre-authored ASCII CSV evidence; no runtime output is used as an oracle."""

import json
import math
import os
from pathlib import Path
import re
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from open_building_analytics.core.csv_ingress import _cell, read_numeric_csv  # noqa: E402 - direct pytest repository bootstrap
from open_building_analytics.core.stages import FanProof, StageConfig, WindowSpec, evaluate_stages  # noqa: E402 - direct pytest repository bootstrap
from open_building_analytics.core.timebase import timestamps, utc_index  # noqa: E402 - direct pytest repository bootstrap
from packages.axon.harness.run import csv_number as axon_number, input_rows  # noqa: E402 - direct pytest repository bootstrap
from packages.axon.harness.utilities import csv_inputs, scalar as axon_utility_number  # noqa: E402 - direct pytest repository bootstrap
from packages.sql.harness.classifier_config import csv_number as sql_number  # noqa: E402 - direct pytest repository bootstrap
from packages.sql.harness.stages import evaluate_csv  # noqa: E402 - direct pytest repository bootstrap
from packages.sql.harness.run import load_rows, ROLES  # noqa: E402 - direct pytest repository bootstrap

FIXTURE = ROOT / "conformance/fixtures/ascii-decimal"
EXPECTED = json.loads((FIXTURE / "expected.json").read_text())


@pytest.mark.parametrize("parse", [_cell, sql_number, axon_number, axon_utility_number])
@pytest.mark.parametrize(
    "lexeme,expected",
    [("10", 10), ("  -1.25e+2 \t", -125), (".5", 0.5), ("3.", 3), ("+12", 12)],
)
def test_ascii_decimal_forms_remain_supported(parse, lexeme, expected):
    assert parse(lexeme) == expected


@pytest.mark.parametrize("parse", [_cell, sql_number, axon_number, axon_utility_number])
@pytest.mark.parametrize(
    "lexeme",
    ["1_000", "١.٢", "１２", "0x10", "true", "False", "NaN", "Infinity", "1e999", ""],
)
def test_unsupported_numeric_inference_is_missing(parse, lexeme):
    assert parse(lexeme) is None


def test_pre_authored_mixed_csv_values_and_native_python_stage():
    frame = read_numeric_csv(FIXTURE / "input.csv")
    assert [None if math.isnan(v) else v for v in frame.temperature] == EXPECTED[
        "parsedTemperature"
    ]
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
    actual = evaluate_stages(
        {"timestamps": timestamps(frame), "columns": frame.to_dict("list")},
        config,
        lambda operands: operands["temperature"] > 0,
    ).as_dict()
    for key in ("raw", "confirmed", "summary"):
        assert actual[key] == EXPECTED[key]


def test_actual_axon_csv_grid_and_utility_use_the_same_pre_authored_cells():
    card = {
        "roles": {"required": [{"name": "fan", "unit": "1"}, {"name": "temperature", "unit": "1"}]}
    }
    text = input_rows(FIXTURE / "input.csv", card)
    assert re.findall(r'"temperature": ([^,}]+)', text) == ["10.0", "null", "null", "12.0"]
    assert (
        csv_inputs(FIXTURE / "input.csv")["columns"]["temperature"] == EXPECTED["parsedTemperature"]
    )


@pytest.mark.parametrize("engine", ["duckdb", "postgres"])
def test_native_sql_stage_uses_the_pre_authored_hand_result(engine):
    dsn = os.environ.get("OBA_POSTGRES_DSN")
    if engine == "postgres" and not dsn:
        pytest.skip("PostgreSQL requires an explicit isolated test DSN")
    case = {
        "predicate": "processed_temperature > 0",
        "smoothedRole": "temperature",
        "windowSeconds": 0,
        "fanProof": {"column": "fan", "source": "status", "threshold": 0.05},
        "currentRequiredRoles": ["temperature"],
        "maxGapSeconds": 3600,
        "confirmationSeconds": 0,
        "coverageFloor": 0,
    }
    actual = evaluate_csv(case, FIXTURE / "input.csv", engine, dsn)
    for key in ("raw", "confirmed", "summary"):
        assert actual[key] == EXPECTED[key]


@pytest.mark.parametrize("mixed", [False, True])
def test_pandas_round_trip_numeric_neighbors_are_not_reparsed_or_rounded(tmp_path, mixed):
    path = tmp_path / "neighbors.csv"
    lexemes = ["0.10000000000000002", "0.10000000000000003", "1.0000000000000002"]
    if mixed:
        lexemes.insert(1, "1_000")
    path.write_text(
        "timestamp_utc,value\n"
        + "\n".join(f"1970-01-01T00:00:0{i}Z,{v}" for i, v in enumerate(lexemes))
        + "\n"
    )
    actual = read_numeric_csv(path).value.tolist()
    for value, lexeme in zip(actual, lexemes, strict=True):
        if lexeme == "1_000":
            assert math.isnan(value)
        else:
            assert value.hex() == float(lexeme).hex()


@pytest.mark.parametrize("lexeme", ["True", "Infinity", "-Infinity"])
def test_pandas_uniform_boolean_or_nonfinite_columns_are_missing(tmp_path, lexeme):
    path = tmp_path / "uniform.csv"
    path.write_text(f"timestamp_utc,value\n1970-01-01T00:00:00Z,{lexeme}\n")
    assert read_numeric_csv(path).value.isna().all()


def test_axon_utility_timestamp_fraction_does_not_infer_unicode_digits(tmp_path):
    path = tmp_path / "clock.csv"
    path.write_text("timestamp_utc,temperature\n1970-01-01T00:00:00.١Z,10\n")
    assert csv_inputs(path)["timestamps"] == [None]


def test_legacy_sql_csv_loader_uses_same_ascii_boundary(tmp_path):
    path = tmp_path / "legacy.csv"
    path.write_text(
        (FIXTURE / "input.csv")
        .read_text()
        .replace("fan,temperature", "supply_fan_operating_status,sensor_value")
    )
    card = {
        "id": "oba.sensor.flatline",
        "roles": {"required": [{"name": "supply_fan_operating_status"}, {"name": "sensor_value"}]},
    }
    actual = load_rows(path, card)
    assert [row[2 + ROLES.index("sensor_value")] for row in actual] == EXPECTED["parsedTemperature"]
