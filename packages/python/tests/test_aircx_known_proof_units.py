"""Later frozen selector/unit controls; no scientific observation rows."""

import hashlib
import json
import os
from pathlib import Path
import pytest
from open_building_analytics import aircx

PACKET = Path(__file__).resolve().parents[3] / "docs/evidence/aircx-known-proof-units-20261217"
INDEX = json.loads((PACKET / "controls.json").read_bytes())


@pytest.mark.parametrize("record", INDEX["cases"], ids=lambda item: item["id"])
def test_known_proof_unit(record):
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
    if directory := os.environ.get("OBA_AIRCX_KNOWN_UNIT_PROOF"):
        output = Path(directory) / "python"
        output.mkdir(parents=True, exist_ok=True)
        (output / (case["id"] + ".json")).write_text(json.dumps(actual, indent=2) + "\n")
    assert actual == case["expected"]
