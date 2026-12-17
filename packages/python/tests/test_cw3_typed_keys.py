"""Typed keys match PG UTF8 scalar domain, without coercion or normalization."""

import json
from pathlib import Path
import pytest
from open_building_analytics._cw3_candidate import CwError, Row, evaluate

PACKET = Path(__file__).resolve().parents[3] / "docs/evidence/cw3-source-intake-20261216"
CONTROL = json.loads((PACKET / "supplement/typed-keys/controls.json").read_bytes())
BASE = json.loads((PACKET / "hand/cw-apr-1/healthy.json").read_bytes())["request"]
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


def rows(identity):
    return [
        Row(
            identity,
            1_767_225_600_000_000 + r["seconds"] * 1_000_000,
            tuple(r["values"][key] for key in ROLES),
        )
        for r in BASE["rows"]
    ]


@pytest.mark.parametrize("codepoints", CONTROL["invalidTypedCodepoints"])
def test_invalid_typed_key_is_not_coerced(codepoints):
    identity = "".join(chr(point) for point in codepoints)
    if "\x00" not in identity:
        with pytest.raises(UnicodeEncodeError):
            identity.encode("utf8", errors="strict")
    with pytest.raises(CwError) as caught:
        evaluate("CW-APR-1", rows(identity))
    assert caught.value.code == CONTROL["expectedError"]


def test_valid_json_pair_preserves_original_pg_group():
    identity = json.loads(CONTROL["validJsonToken"])
    assert [ord(char) for char in identity] == CONTROL["validScalarCodepoints"]
    expected = json.loads(
        (PACKET / "supplement/typed-keys/_generated/source-unicode.json").read_bytes()
    )
    assert expected["sqlstate"] is None
    assert evaluate("CW-APR-1", rows(identity)) == expected["rows"]
