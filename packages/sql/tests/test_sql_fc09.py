"""FC09 mean/current-setpoint hand oracles; no new source/native logic is generated."""

import importlib.util
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
FOLDER = ROOT / "rules/g36.mzvav/fc09"
SPEC = importlib.util.spec_from_file_location(
    "sql_fc09_rules", ROOT / "packages/sql/harness/run.py"
)
assert SPEC and SPEC.loader
HARNESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HARNESS)


@pytest.fixture(params=["duckdb", "postgres"])
def engine(request):
    if request.param == "postgres" and not os.environ.get("OBA_POSTGRES_DSN"):
        pytest.skip("PostgreSQL FC09 checks require OBA_POSTGRES_DSN")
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
def test_fc09_hand_oracle(engine, path):
    case = json.loads(path.read_text())
    expected = json.loads((path.parent / "expected.json").read_text())
    assert (
        HARNESS.compare(
            evaluate(case["id"], engine), expected, case["tolerance"]["absoluteSeconds"]
        )
        == []
    )


def test_outdoor_mean_and_current_setpoint_are_distinct_bindings(engine):
    actual = evaluate("outdoor-mean-not-current", engine)
    assert actual["diagnostics"] == {
        "averagedOutdoorAirTemperature": [None, 24, 22.4],
        "modeSuppressed": [0, 0, 0],
        "testModeActive": [0, 0, 0],
    }
    assert actual["raw"] == [None, True, True]
    assert actual["summary"]["faultSeconds"] == 60
    current = evaluate("current-setpoint-not-mean", engine)
    assert current["diagnostics"]["averagedOutdoorAirTemperature"] == [None, 24, 24]
    assert current["raw"] == [None, False, False]
    assert current["summary"]["faultSeconds"] == 0


def test_no_measured_supply_or_mixed_air_role_is_required(engine):
    actual = evaluate("strict-equality", engine)
    assert actual["raw"] == [False] * 4
    card = json.loads((FOLDER / "card.yaml").read_text())
    roles = {role["name"] for role in card["roles"]["required"]}
    assert "discharge_air_temperature" not in roles
    assert "mixed_air_temperature" not in roles
