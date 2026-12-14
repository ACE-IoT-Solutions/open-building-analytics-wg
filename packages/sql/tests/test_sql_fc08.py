"""FC08 independent mean/RSS hand oracles; no new source/native logic is generated."""

import importlib.util
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
FOLDER = ROOT / "rules/g36.mzvav/fc08"
SPEC = importlib.util.spec_from_file_location(
    "sql_fc08_rules", ROOT / "packages/sql/harness/run.py"
)
assert SPEC and SPEC.loader
HARNESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HARNESS)


@pytest.fixture(params=["duckdb", "postgres"])
def engine(request):
    if request.param == "postgres" and not os.environ.get("OBA_POSTGRES_DSN"):
        pytest.skip("PostgreSQL FC08 checks require OBA_POSTGRES_DSN")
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
def test_fc08_hand_oracle(engine, path):
    case = json.loads(path.read_text())
    expected = json.loads((path.parent / "expected.json").read_text())
    assert (
        HARNESS.compare(
            evaluate(case["id"], engine), expected, case["tolerance"]["absoluteSeconds"]
        )
        == []
    )


@pytest.mark.parametrize("case", ["positive-equality", "negative-equality"])
def test_root_sum_square_equality_is_healthy_on_both_residual_sides(engine, case):
    actual = evaluate(case, engine)
    assert actual["raw"] == [False] * 4
    assert actual["summary"]["coveredSeconds"] == 180
    assert actual["summary"]["faultSeconds"] == 0


def test_independent_mean_values_and_diagnostic_surface(engine):
    actual = evaluate("independent-changing-means", engine)
    assert actual["diagnostics"] == {
        "averagedSupplyAirTemperature": [None, 20, 40, 40],
        "averagedMixedAirTemperature": [None, None, 22, 24],
        "modeSuppressed": [0, 0, 0, 0],
        "testModeActive": [0, 0, 0, 0],
    }
    assert actual["raw"] == [None, None, True, True]
    assert actual["summary"]["faultSeconds"] == 60


@pytest.mark.parametrize("sign", [-1, 1])
def test_unrepresentable_literal_residual_is_unknown_preserving_means(engine, sign):
    case = "positive-residual-overflow" if sign == 1 else "negative-residual-overflow"
    actual = evaluate(case, engine)
    assert actual["raw"] == [None] * 3
    assert actual["confirmed"] == [None] * 3
    assert actual["diagnostics"]["averagedSupplyAirTemperature"] == [sign * 1e308] * 3
    assert actual["diagnostics"]["averagedMixedAirTemperature"] == [-sign * 1e308] * 3
    assert actual["summary"] == {
        "status": "not_assessed",
        "reason": "no_coverage",
        "activeSeconds": 120,
        "coveredSeconds": 0,
        "faultSeconds": 0,
    }
