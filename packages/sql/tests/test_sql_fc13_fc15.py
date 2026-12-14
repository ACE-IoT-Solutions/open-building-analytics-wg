"""FC13–FC15 handwritten native hand-oracle and diagnostic checks; no new source/native logic is generated."""

import importlib.util
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
FOLDERS = [ROOT / "rules/g36.mzvav" / stem for stem in ["fc13", "fc14", "fc15"]]
SPEC = importlib.util.spec_from_file_location(
    "sql_fc13_fc15_rules", ROOT / "packages/sql/harness/run.py"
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


@pytest.mark.parametrize("case", ["command-negative", "command-above-hundred"])
def test_fc13_bad_percent_is_unknown_not_healthy(engine, case):
    actual = evaluate(FOLDERS[0], case, engine)
    assert actual["raw"] == [None] * 4
    assert actual["summary"]["activeSeconds"] == 180
    assert actual["summary"]["coveredSeconds"] == 0


@pytest.mark.parametrize("folder", FOLDERS[1:], ids=lambda p: p.name)
@pytest.mark.parametrize("sign", ["positive", "negative"])
def test_signed_station_overflow_has_no_coverage(engine, folder, sign):
    actual = evaluate(folder, sign + "-signed-overflow", engine)
    assert actual["raw"] == [None] * 3
    assert actual["summary"]["activeSeconds"] == 120
    assert actual["summary"]["coveredSeconds"] == 0
    assert actual["summary"]["faultSeconds"] == 0


@pytest.mark.parametrize("folder", FOLDERS[1:], ids=lambda p: p.name)
def test_station_means_keep_reference_identity_and_survive_arithmetic_unknown(engine, folder):
    actual = evaluate(folder, "arithmetic-unknown-retains-banks", engine)
    coil = "Cooling" if folder.name == "fc14" else "Heating"
    assert set(actual["diagnostics"]) == {
        "averaged" + coil + "CoilEnteringAirTemperatureReference",
        "averaged" + coil + "CoilLeavingAirTemperatureReference",
        "modeSuppressed",
        "testModeActive",
    }
    assert actual["raw"] == [None, None, True, True, True]
    assert actual["summary"]["coveredSeconds"] == 90
    assert actual["summary"]["faultSeconds"] == 90


def test_fc14_negative_threshold_is_not_floored(engine):
    actual = evaluate(FOLDERS[1], "negative-threshold-not-clamped", engine)
    assert actual["raw"] == [True] * 4
    assert actual["summary"]["faultSeconds"] == 180


def test_fc15_negative_rise_does_not_use_absolute_value(engine):
    actual = evaluate(FOLDERS[2], "signed-not-absolute", engine)
    assert actual["raw"] == [False] * 4
    assert actual["summary"]["coveredSeconds"] == 180
    assert actual["summary"]["faultSeconds"] == 0
