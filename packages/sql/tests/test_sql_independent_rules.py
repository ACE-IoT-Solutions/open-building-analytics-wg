"""Independent FC2/FC3 literal vectors and original/expanded SQL API contracts."""

import importlib.util
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SPEC = importlib.util.spec_from_file_location("sql_rules", ROOT / "packages/sql/harness/run.py")
assert SPEC and SPEC.loader
HARNESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HARNESS)
CASES = sorted(
    path
    for rule in ("fc02", "fc03")
    for path in (ROOT / f"rules/g36.mzvav/{rule}/vectors").glob("*/case.json")
)


@pytest.fixture(params=["duckdb", "postgres"])
def engine(request):
    if request.param == "postgres" and not os.environ.get("OBA_POSTGRES_DSN"):
        pytest.skip("PostgreSQL independent-rule checks require OBA_POSTGRES_DSN")
    return request.param


def evaluate(path, engine):
    case = json.loads(path.read_text())
    card = json.loads((path.parents[2] / "card.yaml").read_text())
    rows = HARNESS.load_rows(path.parent / "input.csv", card)
    return HARNESS.evaluate(
        card, rows, case.get("params", {}), engine, os.environ.get("OBA_POSTGRES_DSN")
    )


@pytest.mark.parametrize(
    "path", CASES, ids=lambda path: f"{path.parents[2].name}/{path.parent.name}"
)
def test_independent_rule_hand_oracle(engine, path):
    expected = json.loads((path.parent / "expected.json").read_text())
    case = json.loads(path.read_text())
    assert (
        HARNESS.compare(evaluate(path, engine), expected, case["tolerance"]["absoluteSeconds"])
        == []
    )


@pytest.mark.parametrize("rule,values", [("fc02", [0, 20, 10]), ("fc03", [40, 20, 30])])
def test_sparse_control_events_preserve_original_diagnostics_and_full_timeline(
    engine, rule, values
):
    path = ROOT / f"rules/g36.mzvav/{rule}/vectors/sparse-mode-expiry/case.json"
    actual = evaluate(path, engine)
    assert actual["diagnostics"] == {
        "averagedMixedAirTemperature": [values[0]] * 2,
        "averagedReturnAirTemperature": [values[1]] * 2,
        "averagedOutdoorAirTemperature": [values[2]] * 2,
        "modeSuppressed": [1, 0],
        "testModeActive": [0, 0],
    }
    timeline = actual["timeline"]
    origin = timeline["timestamps"][0]
    assert timeline["timestamps"] == [origin, origin + 120, origin + 300]
    assert timeline["raw"] == [None, True, True]
    assert timeline["confirmed"] == [None, True, True]
    assert len(actual["raw"]) == 2
    assert actual["summary"]["faultSeconds"] == 180


@pytest.mark.parametrize("rule", ["fc02", "fc03"])
def test_synthetic_test_event_cannot_rehabilitate_original_future_mode_claim(engine, rule):
    path = ROOT / f"rules/g36.mzvav/{rule}/vectors/future-mode-not-rehabilitated-by-test/case.json"
    actual = evaluate(path, engine)
    assert actual["diagnostics"]["modeSuppressed"][0] is None
    assert actual["raw"][0] is None
    assert all(value is None for value in actual["timeline"]["raw"][:-1])


def test_legacy_layout_and_results_remain_isolated_from_independent_adapter(engine):
    original = ROOT / "rules/g36.mzvav/fc01/vectors/fault/case.json"
    before = evaluate(original, engine)
    current = ROOT / "rules/g36.mzvav/fc02/vectors/fault/case.json"
    evaluate(current, engine)
    assert evaluate(original, engine) == before
    assert len(HARNESS.ROLES) == 7
