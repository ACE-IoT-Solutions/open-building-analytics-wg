"""Independent fixture coordinate controls; no detector arithmetic or expected inference."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

from conformance.aircx import decode_case, decode_expected

CONTROLS = json.loads(
    (Path(__file__).parent / "data/aircx_fixture_clock_controls.json").read_text()
)


def packed():
    return {
        "encoding": "rle-observations",
        "envelope": {"observationEligibility": []},
        "observationBlocks": [{"repeat": 1, "value": {"proof": "on"}}],
    }


@pytest.mark.parametrize("control", CONTROLS["positive"])
def test_exact_original_utc_coordinate(control):
    frame = {"rows": [{"timestampUtc": control["timestampUtc"], "values": {}}]}
    expected = packed()
    original = deepcopy((frame, expected))
    assert (
        decode_expected(expected, frame)["observationEligibility"][0]["timestampMicros"]
        == control["timestampMicros"]
    )
    assert (frame, expected) == original


@pytest.mark.parametrize("token", CONTROLS["negative"])
def test_fixture_conversion_refuses_invalid_or_inexact_utc(token):
    with pytest.raises(ValueError):
        decode_expected(packed(), {"rows": [{"timestampUtc": token}]})


@pytest.mark.parametrize("utc", [False, True])
@pytest.mark.parametrize("rle", [False, True])
def test_input_expected_representation_matrix(utc, rle):
    clock = {"timestampUtc": "1969-12-31T23:59:59.999999Z"} if utc else {"epochMicroseconds": "-1"}
    case = {"input": {"columns": [], "rows": [{**clock, "values": {}}]}}
    literal = {"observationEligibility": [{"proof": "on", "timestampMicros": "-1"}]}
    assert decode_expected(packed() if rle else literal, decode_case(case)) == literal


def test_literal_typed_refusal_does_not_project_invalid_clock():
    expected = {"error": {"code": "invalid_timestamp", "path": "/input/rows/0/timestamp"}}
    frame = {"rows": [{"timestampUtc": "1970-01-01T00:00:00.0000001Z"}]}
    assert decode_expected(expected, frame) == expected
