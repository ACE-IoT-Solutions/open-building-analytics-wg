"""FC05 inclusive, state-gated native SQL checks against independent hand oracles."""

import importlib.util
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
FOLDER = ROOT / "rules/g36.mzvav/fc05"
SPEC = importlib.util.spec_from_file_location(
    "sql_fc05_rules", ROOT / "packages/sql/harness/run.py"
)
assert SPEC and SPEC.loader
HARNESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HARNESS)


@pytest.fixture(params=["duckdb", "postgres"])
def engine(request):
    if request.param == "postgres" and not os.environ.get("OBA_POSTGRES_DSN"):
        pytest.skip("PostgreSQL FC05 checks require OBA_POSTGRES_DSN")
    return request.param


def evaluate(case_id, engine):
    path = FOLDER / "vectors" / case_id
    case = json.loads((path / "case.json").read_text())
    card = json.loads((FOLDER / "card.yaml").read_text())
    rows = HARNESS.load_rows(path / "input.csv", card)
    return HARNESS.evaluate(
        card, rows, case.get("params", {}), engine, os.environ.get("OBA_POSTGRES_DSN")
    )


@pytest.mark.parametrize(
    "case_path", sorted((FOLDER / "vectors").glob("*/case.json")), ids=lambda path: path.parent.name
)
def test_fc05_hand_oracle(engine, case_path):
    case = json.loads(case_path.read_text())
    expected = json.loads((case_path.parent / "expected.json").read_text())
    assert (
        HARNESS.compare(
            evaluate(case["id"], engine), expected, case["tolerance"]["absoluteSeconds"]
        )
        == []
    )


def test_current_state_exclusion_preserves_independent_temperature_diagnostics(engine):
    actual = evaluate("unsupported-retains-means", engine)
    assert actual["diagnostics"] == {
        "averagedSupplyAirTemperature": [None, None, 10, 10],
        "averagedMixedAirTemperature": [None, None, 20, 20],
        "modeSuppressed": [0, 0, 0, 0],
        "testModeActive": [0, 0, 0, 0],
    }
    assert actual["raw"] == [None, None, True, True]
    assert actual["summary"]["activeSeconds"] == 120
    assert actual["summary"]["faultSeconds"] == 60


def test_equality_is_fault_with_complete_current_sensor_diagnostics(engine):
    actual = evaluate("comparison-equality-is-fault", engine)
    # S17+eS1 == M20-eM3+fanRise1: the published comparison is inclusive.
    assert actual["raw"] == [True, True]
    assert actual["diagnostics"]["averagedSupplyAirTemperature"] == [17, 17]
    assert actual["diagnostics"]["averagedMixedAirTemperature"] == [20, 20]


def test_fc05_state_binding_does_not_leak_into_existing_all_state_rules(engine):
    evaluate("unsupported-retains-means", engine)
    path = ROOT / "rules/g36.mzvav/fc02/vectors/fault"
    card = json.loads((path.parents[1] / "card.yaml").read_text())
    case = json.loads((path / "case.json").read_text())
    rows = HARNESS.load_rows(path / "input.csv", card)
    actual = HARNESS.evaluate(
        card, rows, case.get("params", {}), engine, os.environ.get("OBA_POSTGRES_DSN")
    )
    assert "averagedSupplyAirTemperature" not in actual["diagnostics"]
    assert len(actual["diagnostics"]) == 5
    assert HARNESS.compare(actual, json.loads((path / "expected.json").read_text()), 1e-9) == []
