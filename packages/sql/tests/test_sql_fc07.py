"""FC07 hand oracles: processed SAT, current setpoint/command, percent-command eligibility."""

import importlib.util
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
FOLDER = ROOT / "rules/g36.mzvav/fc07"
SPEC = importlib.util.spec_from_file_location(
    "sql_fc07_rules", ROOT / "packages/sql/harness/run.py"
)
assert SPEC and SPEC.loader
HARNESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HARNESS)


@pytest.fixture(params=["duckdb", "postgres"])
def engine(request):
    if request.param == "postgres" and not os.environ.get("OBA_POSTGRES_DSN"):
        pytest.skip("PostgreSQL FC07 checks require OBA_POSTGRES_DSN")
    return request.param


def evaluate(case_id, engine):
    path = FOLDER / "vectors" / case_id
    card = json.loads((FOLDER / "card.yaml").read_text())
    case = json.loads((path / "case.json").read_text())
    return HARNESS.evaluate(
        card,
        HARNESS.load_rows(path / "input.csv", card),
        case.get("params", {}),
        engine,
        os.environ.get("OBA_POSTGRES_DSN"),
    )


@pytest.mark.parametrize(
    "path", sorted((FOLDER / "vectors").glob("*/case.json")), ids=lambda p: p.parent.name
)
def test_fc07_hand_oracle(engine, path):
    case = json.loads(path.read_text())
    expected = json.loads((path.parent / "expected.json").read_text())
    assert (
        HARNESS.compare(
            evaluate(case["id"], engine), expected, case["tolerance"]["absoluteSeconds"]
        )
        == []
    )


def test_invalid_command_preserves_sat_mean_and_existing_diagnostic_surface(engine):
    actual = evaluate("command-eligibility-retains-mean", engine)
    assert actual["diagnostics"] == {
        "averagedSupplyAirTemperature": [None, 10, 10, 10],
        "modeSuppressed": [0, 0, 0, 0],
        "testModeActive": [0, 0, 0, 0],
    }
    assert actual["raw"] == [None, None, True, True]
    assert actual["summary"]["activeSeconds"] == 420
    assert actual["summary"]["faultSeconds"] == 60


def test_valid_command_below_full_output_is_healthy_not_unknown(engine):
    actual = evaluate("command-below", engine)
    assert actual["raw"] == [False] * 4
    assert actual["summary"]["status"] == "pass"
    assert actual["summary"]["coveredSeconds"] == 180


def test_invalid_command_does_not_restart_startup_activation(engine):
    actual = evaluate("invalid-command-preserves-activation", engine)
    assert actual["raw"] == [None, None, True, True]
    assert actual["summary"]["faultSeconds"] == 60
