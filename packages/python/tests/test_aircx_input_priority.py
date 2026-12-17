"""Hand-derived administrative refusals from the existing escaped-pointer contract."""

import hashlib
import json
from pathlib import Path

import pytest

from open_building_analytics import aircx

PACKET = Path(__file__).resolve().parents[3] / "docs/evidence/aircx-input-priority-20261216"
INDEX = json.loads((PACKET / "controls.json").read_bytes())


@pytest.mark.parametrize("record", INDEX["cases"], ids=lambda record: record["id"])
def test_input_priority(record):
    body = (PACKET / record["path"]).read_bytes()
    assert hashlib.sha256(body).hexdigest() == record["sha256"]
    case = json.loads(body)
    request = case["request"]
    actual = aircx.evaluate_condition(
        request["conditionId"],
        request["frame"],
        aircx_binding=request["aircx_binding"],
        parameters=request["parameters"],
    )
    assert actual == case["expected"]
