"""FC06 hand oracles and separately masked eligibility/fraction SQL diagnostics."""

import importlib.util
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
FOLDER = ROOT / "rules/g36.mzvav/fc06"
SPEC = importlib.util.spec_from_file_location(
    "sql_fc06_rules", ROOT / "packages/sql/harness/run.py"
)
assert SPEC and SPEC.loader
HARNESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HARNESS)
EXTRA = {
    "temperatureSeparation",
    "estimatedOutdoorAirFraction",
    "minimumOutdoorAirFraction",
    "inputEligibility",
}


@pytest.fixture(params=["duckdb", "postgres"])
def engine(request):
    if request.param == "postgres" and not os.environ.get("OBA_POSTGRES_DSN"):
        pytest.skip("PostgreSQL FC06 checks require OBA_POSTGRES_DSN")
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
def test_fc06_hand_oracle(engine, path):
    case = json.loads(path.read_text())
    expected = json.loads((path.parent / "expected.json").read_text())
    assert (
        HARNESS.compare(
            evaluate(case["id"], engine), expected, case["tolerance"]["absoluteSeconds"]
        )
        == []
    )


def test_flow_domain_false_is_unassessed_and_preserves_other_computed_quantities(engine):
    actual = evaluate("zero-total-flow", engine)
    diagnostics = actual["diagnostics"]
    assert len(diagnostics) == 8
    assert diagnostics["temperatureSeparation"] == [10] * 4
    assert diagnostics["estimatedOutdoorAirFraction"] == [60] * 4
    assert diagnostics["minimumOutdoorAirFraction"] == [None] * 4
    assert diagnostics["inputEligibility"] == [0] * 4
    assert actual["raw"] == [None] * 4
    assert actual["summary"]["activeSeconds"] == 180
    assert actual["summary"]["coveredSeconds"] == 0


def test_basic_startup_block_masks_only_computed_quantities_not_measurement_means(engine):
    diagnostics = evaluate("startup-holdoff", engine)["diagnostics"]
    assert all(diagnostics[name][:2] == [None, None] for name in EXTRA)
    assert diagnostics["averagedReturnAirTemperature"] == [20] * 4
    assert diagnostics["averagedOutdoorAirTemperature"] == [10] * 4
    assert diagnostics["inputEligibility"] == [None, None, 1, 1]


def test_zero_current_denominator_does_not_hide_known_past_separation(engine):
    diagnostics = evaluate("current-denominator-zero-with-valid-means", engine)["diagnostics"]
    assert diagnostics["temperatureSeparation"][1] == 10
    assert diagnostics["estimatedOutdoorAirFraction"][1] is None
    assert diagnostics["minimumOutdoorAirFraction"][1] == 20
    assert diagnostics["inputEligibility"][1] == 0


def test_tiny_nonzero_denominator_is_not_replaced_by_an_epsilon_floor(engine):
    actual = evaluate("tiny-nonzero-denominator", engine)
    assert actual["diagnostics"]["estimatedOutdoorAirFraction"][1] == -629145600
    assert actual["diagnostics"]["inputEligibility"][1] == 1
    assert actual["summary"]["faultSeconds"] == 60


def test_finite_above_hundred_percent_target_is_unclamped(engine):
    diagnostics = evaluate("min-above-total-unclamped", engine)["diagnostics"]
    assert diagnostics["minimumOutdoorAirFraction"] == [150] * 4
    assert diagnostics["inputEligibility"] == [1] * 4


def test_fc06_computed_diagnostics_do_not_leak_into_old_kernels(engine):
    evaluate("healthy", engine)
    path = ROOT / "rules/g36.mzvav/fc05/vectors/healthy"
    card = json.loads((path.parents[1] / "card.yaml").read_text())
    case = json.loads((path / "case.json").read_text())
    actual = HARNESS.evaluate(
        card,
        HARNESS.load_rows(path / "input.csv", card),
        case.get("params", {}),
        engine,
        os.environ.get("OBA_POSTGRES_DSN"),
    )
    assert not EXTRA.intersection(actual["diagnostics"])
    assert len(actual["diagnostics"]) == 4
