"""FC10–FC12 handwritten native hand-oracle and diagnostic checks; no new source/native logic is generated."""

import importlib.util
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
FOLDERS = [ROOT / "rules/g36.mzvav" / stem for stem in ["fc10", "fc11", "fc12"]]
SPEC = importlib.util.spec_from_file_location(
    "sql_fc10_fc12_rules", ROOT / "packages/sql/harness/run.py"
)
assert SPEC and SPEC.loader
HARNESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HARNESS)


@pytest.fixture(params=["duckdb", "postgres"])
def engine(request):
    if request.param == "postgres" and not os.environ.get("OBA_POSTGRES_DSN"):
        pytest.skip("PostgreSQL FC09 checks require OBA_POSTGRES_DSN")
    return request.param


def evaluate(folder, case_id, engine):
    path = folder / "vectors" / case_id
    card = json.loads((folder / "card.yaml").read_text())
    case = json.loads((path / "case.json").read_text())
    return HARNESS.evaluate(
        card,
        HARNESS.load_rows(path / "input.csv", card),
        case.get("params", {}),
        engine,
        os.environ.get("OBA_POSTGRES_DSN"),
    )


@pytest.mark.parametrize(
    "path",
    sorted(p for folder in FOLDERS for p in (folder / "vectors").glob("*/case.json")),
    ids=lambda p: p.parents[2].name + "/" + p.parent.name,
)
def test_hand_oracle(engine, path):
    case = json.loads(path.read_text())
    expected = json.loads((path.parent / "expected.json").read_text())
    assert (
        HARNESS.compare(
            evaluate(path.parents[2], case["id"], engine),
            expected,
            case["tolerance"]["absoluteSeconds"],
        )
        == []
    )


@pytest.mark.parametrize("sign", ["positive", "negative"])
def test_fc10_unrepresentable_residual_is_uncovered(engine, sign):
    actual = evaluate(FOLDERS[0], sign + "-residual-overflow", engine)
    assert actual["raw"] == [None] * 3
    assert actual["summary"]["activeSeconds"] == 120
    assert actual["summary"]["coveredSeconds"] == 0
    assert actual["summary"]["faultSeconds"] == 0
    assert set(actual["diagnostics"]) == {
        "averagedMixedAirTemperature",
        "averagedOutdoorAirTemperature",
        "modeSuppressed",
        "testModeActive",
    }


@pytest.mark.parametrize("stem", ["fc11", "fc12"])
@pytest.mark.parametrize("side", ["fault", "healthy"])
def test_separately_corrected_extreme_sides_remain_known(engine, stem, side):
    folder = ROOT / "rules/g36.mzvav" / stem
    actual = evaluate(folder, "finite-sides-" + side, engine)
    assert actual["raw"] == [side == "fault"] * 3
    assert actual["summary"]["coveredSeconds"] == 120
    assert actual["summary"]["faultSeconds"] == (120 if side == "fault" else 0)


@pytest.mark.parametrize("state", [2, 3, 4])
def test_fc12_equality_is_fault_in_every_supported_state(engine, state):
    actual = evaluate(FOLDERS[2], "equality-state-" + str(state), engine)
    assert actual["raw"] == [True] * 4
    assert actual["summary"]["faultSeconds"] == 180


def test_fc12_supported_state_changes_preserve_confirmation(engine):
    actual = evaluate(FOLDERS[2], "supported-transitions-preserve-streak", engine)
    assert actual["confirmed"] == [False, False, True, True]
    assert actual["summary"]["faultSeconds"] == 60
