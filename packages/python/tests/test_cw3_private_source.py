"""Complete original source groups/decimal text and the declared SQLSTATE control."""

from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
from typing import Any

import pytest

from open_building_analytics._cw3_candidate import CwError, Row, evaluate

PACKET = Path(__file__).resolve().parents[3] / "docs/evidence/cw3-source-intake-20261216"
HAND = json.loads((PACKET / "hand-index.json").read_bytes())["records"]
ORACLE = {
    (r["ruleId"], r["id"]): r
    for r in json.loads((PACKET / "_generated/source-observations/index.json").read_bytes())[
        "records"
    ]
}
SUPPLEMENT = PACKET / "supplement/fan-overflow"
HAND += json.loads((SUPPLEMENT / "index.json").read_bytes())["records"]
ORACLE.update(
    {
        (r["ruleId"], r["id"]): r
        for r in json.loads((SUPPLEMENT / "_generated/oracle-index.json").read_bytes())["records"]
    }
)
ROLES = [
    "supply_condenser_water_temperature",
    "weather_service_air_wet_bulb_temperature",
    "cooling_tower_fan_command",
    "pump_operating_status",
    "chiller_operating_status",
    "chilled_water_volume_flow_rate",
    "chilled_water_pump_command",
    "operating_status",
]
ORIGIN = (datetime(2026, 1, 1) - datetime(1970, 1, 1)).days * 86_400_000_000


@pytest.mark.parametrize("record", HAND, ids=lambda r: r["ruleId"] + "/" + r["id"])
def test_private_complete_source_groups(record):
    body = (PACKET / record["path"]).read_bytes()
    assert hashlib.sha256(body).hexdigest() == record["sha256"]
    case = json.loads(body)
    oracle = ORACLE[(record["ruleId"], record["id"])]
    source_body = (PACKET / oracle["path"]).read_bytes()
    assert hashlib.sha256(source_body).hexdigest() == oracle["sha256"]
    expected = json.loads(source_body)
    request = case["request"]
    rows = [
        Row(
            row["equipment_id"],
            ORIGIN + row["seconds"] * 1_000_000,
            tuple(row["values"][role] for role in ROLES),
        )
        for row in request["rows"]
    ]
    actual: dict[str, Any]
    try:
        actual = {
            "rows": evaluate(
                record["ruleId"], rows, request["pollSeconds"], request["sourceTunerOverrides"]
            ),
            "sqlstate": None,
        }
    except CwError as error:
        if error.sqlstate is None:
            raise
        actual = {"rows": [], "sqlstate": error.sqlstate, "message": str(error)}
    if destination := os.environ.get("OBA_CW3_ACTUAL"):
        path = Path(destination) / record["ruleId"] / (record["id"] + ".json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(actual, indent=2) + "\n")
    assert actual["sqlstate"] == expected["sqlstate"]

    def key(row: dict[str, Any]) -> tuple[bool, str]:
        return (row["equipment_id"] is not None, row["equipment_id"] or "")

    assert sorted(actual["rows"], key=key) == sorted(expected["rows"], key=key)
