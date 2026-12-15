"""The artifact proof must reject JSON equality aliases without a numerical oracle."""

import math

import pytest

from scripts.rust_package.compare import exact, output_field


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        (True, 1),
        (False, 0),
        (1.0, 1),
        (-0.0, 0.0),
        ([True], [1]),
        ({"value": 1}, {"value": 1.0}),
        ({"value": 1}, {"other": 1}),
        (math.nan, math.nan),
        (math.nextafter(0.3, math.inf), 0.3),
    ],
)
def test_metadata_comparison_rejects_aliases(actual: object, expected: object) -> None:
    assert not exact(actual, expected)


def test_metadata_comparison_preserves_types_and_bits() -> None:
    assert exact(
        {"value": [None, True, "1", 1, 1.0, -0.0]}, {"value": [None, True, "1", 1, 1.0, -0.0]}
    )


@pytest.mark.parametrize(
    ("actual", "expected", "field"),
    [
        ([1, None], [True, None], "raw"),
        ([False], [0], "confirmed"),
        ({"activeSeconds": True}, {"activeSeconds": 1}, "summary"),
        ({"activeSeconds": -0.0}, {"activeSeconds": 0}, "summary"),
        ({"activeSeconds": math.nextafter(1.0, math.inf)}, {"activeSeconds": 1}, "summary"),
        ({"faultHours": 1.0}, {"faultHours": "1.0"}, "sourceSummary"),
    ],
)
def test_output_comparison_rejects_malformed_evidence(
    actual: object, expected: object, field: str
) -> None:
    assert not output_field(actual, expected, field)


def test_counter_literals_project_to_binary64_only() -> None:
    assert output_field(
        {"activeSeconds": 1.0, "reason": None}, {"activeSeconds": 1, "reason": None}, "summary"
    )
