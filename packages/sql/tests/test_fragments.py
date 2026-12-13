"""Independent numeric examples for shared SQL time, mean, streak and coverage fragments."""

from datetime import datetime, timedelta, timezone
import importlib.util
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
SPEC = importlib.util.spec_from_file_location("sql_harness", ROOT / "packages/sql/harness/run.py")
assert SPEC and SPEC.loader
HARNESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HARNESS)
CARD = json.loads((ROOT / "rules/g36.mzvav/fc01/card.yaml").read_text())


@pytest.fixture(params=["duckdb", "postgres"])
def engine(request):
    if request.param == "postgres" and not os.environ.get("OBA_POSTGRES_DSN"):
        pytest.skip("PostgreSQL fragment verification requires OBA_POSTGRES_DSN")
    return request.param


def evaluate(engine, times, pressures, overrides=None, proofs=None, mode_changes=None):
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    rows = []
    for index, (seconds, pressure) in enumerate(zip(times, pressures)):
        proof = 1 if proofs is None else proofs[index]
        rows.append(
            (
                "equipment",
                start + timedelta(seconds=seconds),
                proof,
                pressure,
                250,
                100,
                None,
                None,
                0 if mode_changes is None else start.timestamp() + mode_changes[index],
            )
        )
    params = {"smoothingSeconds": 0, "confirmationSeconds": 120}
    params.update(overrides or {})
    return HARNESS.evaluate(CARD, rows, params, engine, os.environ.get("OBA_POSTGRES_DSN"))


def test_held_intervals_and_confirmation(engine):
    # First true at0, confirmation120 first reached at130, only [130,200) counts.
    result = evaluate(engine, [0, 50, 130, 200], [100] * 4)
    assert result["confirmed"] == [False, False, True, True]
    assert result["summary"]["faultSeconds"] == 70
    assert result["summary"]["coveredSeconds"] == 200


def test_window_mean_uses_overlap(engine):
    # At120: (100*30 + 200*90)/120 =175<225. Current value999 holds zero past time.
    result = evaluate(
        engine,
        [0, 30, 120, 180],
        [100, 200, 999, 999],
        {"smoothingSeconds": 120, "confirmationSeconds": 0},
    )
    assert result["raw"][:3] == [None, None, True]


def test_gap_resets_streak(engine):
    result = evaluate(engine, [0, 60, 4000, 4060, 4120, 4180], [100] * 6)
    assert result["confirmed"] == [False, False, False, False, True, True]
    assert result["summary"]["faultSeconds"] == 60
    assert result["summary"]["activeSeconds"] == 240


def test_holdoff_and_coverage_floor(engine):
    # Holdoff suppresses [0,60); active180, covered120. Floor.75 rejects2/3 coverage.
    result = evaluate(
        engine,
        [0, 60, 120, 180],
        [100] * 4,
        {"holdoffSeconds": 60, "confirmationSeconds": 0, "coverageFloor": 0.75},
    )
    assert result["raw"] == [None, True, True, True]
    assert result["summary"]["status"] == "not_assessed"
    assert result["summary"]["reason"] == "insufficient_coverage"
    assert result["summary"]["faultSeconds"] == 0


def test_off_is_not_coverage(engine):
    result = evaluate(engine, [0, 60], [100, 100], proofs=[0, 0])
    assert result["raw"] == [None, None]
    assert result["summary"]["status"] == "not_applicable"
    assert result["summary"]["coveredSeconds"] == 0


def test_empty_and_single_row(engine):
    assert evaluate(engine, [], [])["summary"]["reason"] == "no_data"
    assert evaluate(engine, [0], [100])["summary"]["reason"] == "no_active_time"


def test_mode_suppression_delays_predicate_without_losing_history(engine):
    # Mode changed at t0. Delay120 permits raw at120; confirmation60 first reaches180.
    result = evaluate(
        engine,
        [0, 60, 120, 180, 240],
        [100] * 5,
        {"modeDelaySeconds": 120, "confirmationSeconds": 60},
        mode_changes=[0] * 5,
    )
    assert result["raw"] == [None, None, True, True, True]
    assert result["confirmed"] == [None, None, False, True, True]
    assert result["summary"]["faultSeconds"] == 60


def test_commissioning_half_open_interval_and_expiry_restore_mode_delay(engine):
    # Test [60,180) bypasses mode300 and confirmation120 only while active.
    epoch = datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp()
    result = evaluate(
        engine,
        [0, 60, 120, 180, 240, 300, 360, 420],
        [100] * 8,
        {"modeDelaySeconds": 300, "testModeStartedAt": epoch + 60, "testModeDurationSeconds": 120},
        mode_changes=[0] * 8,
    )
    assert result["raw"] == [None, True, True, None, None, True, True, True]
    assert result["confirmed"] == [None, True, True, None, None, False, False, True]
    assert result["summary"]["faultSeconds"] == 120


def test_commissioning_expiry_preserves_unbroken_raw_streak(engine):
    # Raw remains true from0; at test expiry180 normal120 confirmation already elapsed.
    epoch = datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp()
    result = evaluate(
        engine,
        [0, 60, 120, 180, 240],
        [100] * 5,
        {"modeDelaySeconds": 0, "testModeStartedAt": epoch + 60, "testModeDurationSeconds": 120},
        mode_changes=[0] * 5,
    )
    assert result["confirmed"] == [False, True, True, True, True]
    assert result["summary"]["faultSeconds"] == 180


def test_sparse_mode_expiry_integrates_only_remaining_interval(engine):
    # Original interval[0,60): mode delay ends25; zero confirmation covers/faults[25,60)=35.
    result = evaluate(
        engine,
        [0, 60],
        [100, 100],
        {"modeDelaySeconds": 25, "confirmationSeconds": 0},
        mode_changes=[0, 0],
    )
    assert result["raw"] == [None, True]
    assert result["confirmed"] == [None, True]
    assert result["summary"]["faultSeconds"] == 35
    assert result["summary"]["coveredSeconds"] == 35


def test_sparse_test_interval_integrates_control_events_without_extra_series(engine):
    # Raw remains true; test[10,30) overrides120 confirmation for exactly20 elapsed seconds.
    epoch = datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp()
    result = evaluate(
        engine,
        [0, 60],
        [100, 100],
        {"modeDelaySeconds": 0, "testModeStartedAt": epoch + 10, "testModeDurationSeconds": 20},
        mode_changes=[0, 0],
    )
    assert result["raw"] == [True, True]
    assert result["confirmed"] == [False, False]
    assert result["summary"]["faultSeconds"] == 20
    assert result["summary"]["coveredSeconds"] == 60
