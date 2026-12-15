"""Literal calendar-grid boundaries; no unitary fault evaluation."""

import pytest

from scripts.unitary_metadata import clock_error


@pytest.mark.parametrize(
    "tokens, expected",
    [
        (["1000-01-01T00:00:00Z", "2000-01-01T00:00:00Z"], None),
        (["1000-01-01T00:00:00Z", "2000-01-01T00:00:00.000001Z"], 1),
        (["1000-01-01T00:00:00Z", "2000-01-01T00:00:00.999999Z"], 1),
        (["1000-01-01T00:00:00.000001Z", "2000-01-01T00:00:00Z"], 1),
        (["1000-01-01T00:00:00.000001Z", "2000-01-01T00:00:00.000001Z"], None),
        (["2000-01-01T00:00:00Z", "1000-01-01T00:00:00Z"], 1),
        (["2026-01-01T00:00:00Z", "2026-01-01T00:02:00Z"], None),
        (["2026-01-01T00:00:00Z", "2026-01-01T00:01:00.0000001Z"], 1),
        (["2026-01-01T00:00:00Z", "2026-01-01T00:01:00,0000001Z"], 1),
    ],
)
def test_exact_microsecond_grid_before_any_float_duration_projection(tokens, expected):
    # Whole days are divisible by60 seconds. A lone microsecond changes the remainder.
    assert clock_error([{"timestamp_utc": value} for value in tokens]) == expected
