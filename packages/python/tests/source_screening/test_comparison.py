"""Pure report-shape/type controls; not fault expectations or numerical oracles."""

from copy import deepcopy
from typing import Any
import pytest
from open_building_analytics.source_screening.comparison import compare_five_fields

RECORD: dict[str, Any] = {
    "profileId": "example",
    "raw": [True],
    "confirmed": [False],
    "summary": {
        "status": "pass",
        "reason": None,
        "activeSeconds": 0.0,
        "coveredSeconds": 0.0,
        "faultSeconds": 0.0,
    },
    "sourceSummary": {"faultHours": "0.0", "coveredHours": "0.0", "faultPercent": None},
}


@pytest.mark.parametrize(
    "mutation",
    [
        "missing",
        "numeric_boolean",
        "null_boolean",
        "decimal_number",
        "source_extra",
        "signed_zero",
        "boolean_seconds",
        "huge_seconds",
    ],
)
def test_strict_comparison_refuses_type_shape_or_bit_changes(mutation):
    actual = deepcopy(RECORD)
    if mutation == "missing":
        del actual["profileId"]
    elif mutation == "numeric_boolean":
        actual["raw"][0] = 1
    elif mutation == "null_boolean":
        actual["confirmed"][0] = None
    elif mutation == "decimal_number":
        actual["sourceSummary"]["faultHours"] = 0
    elif mutation == "source_extra":
        actual["sourceSummary"]["activeHours"] = "0.0"
    elif mutation == "signed_zero":
        actual["summary"]["activeSeconds"] = -0.0
    elif mutation == "boolean_seconds":
        actual["summary"]["activeSeconds"] = False
    else:
        actual["summary"]["activeSeconds"] = 10**400
    assert compare_five_fields(actual, RECORD)


def test_strict_comparison_accepts_declared_sdk_transport_fields():
    actual = {**deepcopy(RECORD), "timeline": {}, "diagnostics": {}}
    assert compare_five_fields(actual, RECORD) == []
