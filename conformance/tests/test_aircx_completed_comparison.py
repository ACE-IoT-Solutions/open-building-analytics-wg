"""Completed-result conformance must reject values hidden by five-field projection."""

from copy import deepcopy
from typing import Any

import pytest

from conformance.aircx import compare, decode_case, decode_expected


@pytest.mark.parametrize(
    ("actual", "expected"),
    [
        ({"pendingState": []}, {"pendingState": [], "abortedBanks": []}),
        ({"completedRecords": [], "extra": None}, {"completedRecords": []}),
        ({"inputCount": True}, {"inputCount": 1}),
        ({"reason": False}, {"reason": None}),
        ({"value": -0.0}, {"value": 0.0}),
        ({"value": True}, {"value": 1.0}),
        ({"wireHex": "0x0.0p+0"}, {"wireHex": "-0x0.0p+0"}),
        ({"timestampMicros": "9007199254740992"}, {"timestampMicros": "9007199254740993"}),
        ({"members": ["B", "A"]}, {"members": ["A", "B"]}),
    ],
)
def test_completed_result_negative_controls(actual, expected):
    assert compare(actual, expected)


def test_literal_decoder_keeps_original_clock_and_scalar_types():
    case = {
        "input": {
            "columns": ["equipment_id", "proof"],
            "blocks": [
                {
                    "startMicroseconds": "9007199254740993",
                    "stepMicroseconds": "1",
                    "repeat": 2,
                    "values": {"equipment_id": "AHU-A", "proof": True},
                }
            ],
        }
    }
    original = deepcopy(case)
    frame = decode_case(case)
    assert [r["epochMicroseconds"] for r in frame["rows"]] == [
        "9007199254740993",
        "9007199254740994",
    ]
    assert frame["rows"][0]["values"]["proof"] is True
    frame["rows"][0]["values"]["proof"] = None
    assert frame["rows"][1]["values"]["proof"] is True
    assert case == original
    expected = {
        "encoding": "rle-observations",
        "envelope": {"observationEligibility": []},
        "observationBlocks": [],
    }
    with pytest.raises(ValueError, match="complete input"):
        decode_expected(expected, frame)


def test_literal_rows_preserve_clock_and_do_not_alias():
    case: dict[str, Any] = {
        "input": {
            "columns": ["equipment_id"],
            "rows": [
                {
                    "timestampUtc": "9999-12-31T23:59:59.999999Z",
                    "values": {"equipment_id": "AHU-A"},
                }
            ],
        }
    }
    frame = decode_case(case)
    assert frame == case["input"]
    frame["rows"][0]["values"]["equipment_id"] = "changed"
    assert case["input"]["rows"][0]["values"]["equipment_id"] == "AHU-A"


@pytest.mark.parametrize(
    "expected",
    [
        {"error": {"code": "invalid_shape", "path": "/input"}},
        {
            "profileId": "oba-aircx-pnnl27338-corrected-v1",
            "conditionId": "aircx.air.low-sat",
            "groupId": "airside",
            "equipmentId": "AHU-A",
            "inputCount": 0,
            "completedRecords": [],
            "observationEligibility": [],
            "pendingState": [],
            "abortedBanks": [],
            "parameterEvidence": {},
        },
    ],
)
def test_literal_expected_and_refusal_are_unmodified_copies(expected):
    actual = decode_expected(expected, {"columns": [], "rows": []})
    assert actual == expected
    actual["new"] = True
    assert "new" not in expected
