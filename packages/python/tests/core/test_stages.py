"""Numeric examples independently specified in spec/semantics.md."""

import pandas as pd
import pytest

from open_building_analytics.core.confirm import Confirmation
from open_building_analytics.core.gates import finite, run_proof
from open_building_analytics.core.holdoff import commissioning_active, mode_change_suppressed
from open_building_analytics.core.smoothing import rolling_mean, rolling_values
from open_building_analytics.core.timebase import held_seconds, timestamps, utc_index


def test_held_intervals_and_gap_boundary():
    assert held_seconds([0, 60, 4000, 4060], 3600) == [60, 0, 60, 0]
    assert held_seconds([0, 3600], 3600) == [3600, 0]


@pytest.mark.parametrize("times", [[0, 60, 60], [60, 0]])
def test_time_rejects_duplicates_and_order(times):
    with pytest.raises(ValueError, match="strictly increasing"):
        timestamps(pd.DataFrame(index=pd.to_datetime(times, unit="s", utc=True)))


def test_time_rejects_naive():
    with pytest.raises(ValueError, match="timezone-aware"):
        timestamps(pd.DataFrame(index=pd.to_datetime([0, 60], unit="s")))


def test_confirmation_elapsed_time_and_reset():
    confirmation = Confirmation()
    assert [confirmation.step(t, True, 120) for t in [0, 60, 120, 180]] == [
        False,
        False,
        True,
        True,
    ]
    assert confirmation.step(240, None, 120) is None
    assert confirmation.step(300, True, 120) is False
    assert confirmation.step(301, False, 120) is False


def test_weighted_mean_and_warmup():
    history = [(0, 100), (60, 200), (120, 300)]
    assert rolling_mean(history, 120, 120) == 150
    assert rolling_mean(history, 120, 180) is None
    assert rolling_mean(history, 120, 0) == 300
    assert rolling_values(history, 120, 120) == [100, 200, 300]


def test_run_proof_and_nonfinite():
    assert run_proof(0.05) is False
    assert run_proof(0.051) is True
    assert run_proof(None) is None
    for value in [None, float("nan"), float("inf"), -float("inf")]:
        assert finite(value) is None


def test_commissioning_and_mode_exact_endpoints():
    assert not commissioning_active(99, 100, 7200)
    assert commissioning_active(100, 100, 7200)
    assert commissioning_active(7299, 100, 7200)
    assert not commissioning_active(7300, 100, 7200)
    assert not commissioning_active(0, -1, 7200)
    assert mode_change_suppressed(1799, 0, 1800)
    assert not mode_change_suppressed(1800, 0, 1800)


@pytest.mark.parametrize("value", ["2026-01-01T00:00:00+01:00", "2026-01-01T00:00:00", "NaT"])
def test_csv_utc_is_validated_before_normalization(value):
    with pytest.raises(ValueError, match="UTC"):
        utc_index([value])
