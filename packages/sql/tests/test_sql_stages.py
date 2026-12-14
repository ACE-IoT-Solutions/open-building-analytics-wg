"""Hand-authored stage oracles; no native implementation generates expected outputs."""

from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SPEC = importlib.util.spec_from_file_location("sql_stages", ROOT / "packages/sql/harness/stages.py")
assert SPEC and SPEC.loader
STAGES = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STAGES)
CASES = sorted((ROOT / "classifiers/g36-mzvav/stages").glob("*/case.json"))


@pytest.fixture(params=["duckdb", "postgres"])
def engine(request):
    if request.param == "postgres" and not os.environ.get("OBA_POSTGRES_DSN"):
        pytest.skip("PostgreSQL independent-stage checks require OBA_POSTGRES_DSN")
    return request.param


@pytest.mark.parametrize("path", CASES, ids=lambda path: path.parent.name)
def test_independent_hand_oracle(engine, path):
    case = json.loads(path.read_text())
    expected = json.loads((path.parent / "expected.json").read_text())
    actual = STAGES.evaluate_csv(case, path.parent / "input.csv", engine)
    for field, value in expected.items():
        assert actual[field] == value, f"{case['id']}/{field}"


def config(name="independent-windows-without-state"):
    return json.loads((ROOT / f"classifiers/g36-mzvav/stages/{name}/case.json").read_text())


def test_missing_state_only_required_when_gate_present(engine):
    case = config()
    columns = {"fan": [1, 1, 1], "temperature": [10, 20, 30]}
    assert STAGES.evaluate_stage(case, [0, 60, 120], columns, engine)["raw"] == [None, None, True]
    case["allowedStates"] = [1]
    with pytest.raises(ValueError, match="missing required columns.*operating_state"):
        STAGES.evaluate_stage(case, [0, 60, 120], columns, engine)


def test_invocations_do_not_share_buffers_windows_or_mutate_inputs(engine):
    case = config()
    original = deepcopy(case)
    columns = {"fan": [1, 1, 1], "temperature": [10, 20, 30]}
    original_columns = deepcopy(columns)
    first = STAGES.evaluate_stage(case, [0, 60, 120], columns, engine)
    immediate = deepcopy(case)
    immediate["smoothingWindows"][0]["seconds"] = 0
    assert STAGES.evaluate_stage(immediate, [0, 60, 120], columns, engine)["raw"] == [True] * 3
    assert STAGES.evaluate_stage(case, [0, 60, 120], columns, engine) == first
    assert first["diagnostics"]["averagedTemperature"] == [None, None, 15]
    assert case == original and columns == original_columns


def test_reject_extra_misaligned_column_and_invalid_timestamp(engine):
    columns = {"fan": [1, 1], "temperature": [10, 20], "unused": [0]}
    with pytest.raises(ValueError, match="all input columns must align"):
        STAGES.evaluate_stage(config(), [0, 60], columns, engine)
    del columns["unused"]
    with pytest.raises(ValueError, match="original row 1"):
        STAGES.evaluate_stage(config(), [0, 0], columns, engine)


def test_unknown_predicate_cannot_execute_as_sql(engine):
    case = config()
    case["predicate"] = "DROP TABLE stage_rows"
    with pytest.raises(ValueError, match="unknown fixed SQL test kernel"):
        STAGES.evaluate_stage(case, [], {}, engine)


@pytest.mark.parametrize("value", [None, True, "120", float("inf"), -1])
def test_reject_invalid_measurement_window(engine, value):
    case = config()
    case["smoothingWindows"][0]["seconds"] = value
    with pytest.raises(ValueError, match="invalid measurement window"):
        STAGES.evaluate_stage(case, [], {}, engine)


def test_subsecond_window_does_not_overflow_safety_threshold(engine):
    case = config()
    case["smoothingWindows"][0]["seconds"] = 0.25
    actual = STAGES.evaluate_stage(
        case, [0, 0.25, 0.5], {"fan": [1, 1, 1], "temperature": [10, 20, 30]}, engine
    )
    assert actual["diagnostics"]["averagedTemperature"] == [None, 10, 20]
    assert actual["raw"] == [None, True, True]
    assert actual["summary"]["faultSeconds"] == 0.25
