"""Private handwritten CHW candidate against pre-existing complete source wires."""

import hashlib
import json
import os
from pathlib import Path
from typing import Any

import pytest

from open_building_analytics._chw1_candidate import run
from open_building_analytics._chw1_candidate.admission import RULE, DraftAdmission
from open_building_analytics._chw1_candidate.bound import UNITS, evaluate_bound
from open_building_analytics._chw1_candidate.errors import Chw1Error

REPO = Path(__file__).resolve().parents[3]
FIXTURES = REPO / "docs/evidence/chw1-private-native-20261216/_generated"
ADMISSION = DraftAdmission(enabled=True)


def raw(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False).encode()


def healthy():
    path = FIXTURES / "source-observations/healthy/frozen-input-and-expectation.json"
    return json.loads(path.read_bytes())["request"]


def check_error(value, code, path=None, **kwargs):
    with pytest.raises(Chw1Error) as caught:
        run(RULE, value, ADMISSION, **kwargs)
    assert caught.value.code == code
    if path is not None:
        assert caught.value.path == path
    return caught.value


def test_all67_complete_original_source_observations():
    index = json.loads((FIXTURES / "source-fixtures-index.json").read_bytes())
    assert len(index["records"]) == 67
    for item in index["records"]:
        folder = FIXTURES / "source-observations" / item["id"]
        for name, pin in item["files"].items():
            assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == pin["sha256"]
        frozen = json.loads((folder / "frozen-input-and-expectation.json").read_bytes())
        expected = json.loads((folder / "actual-original-source.json").read_bytes())
        request = raw(frozen["request"])
        options = {"missing_relation_column": frozen.get("omitHistoryColumn")}
        output = None
        try:
            output = run(RULE, request, ADMISSION, **options)
            actual = {
                "envelope": output.envelope,
                "raw_request_sha256": hashlib.sha256(output.raw_request).hexdigest(),
            }
        except Chw1Error as error:
            actual = {
                "code": error.code,
                "path": error.path,
                "sqlstate": error.sqlstate,
                "message": str(error),
            }
        if target := os.environ.get("OBA_CHW_PRIVATE_ACTUAL"):
            destination = Path(target)
            destination.mkdir(parents=True, exist_ok=True)
            (destination / (item["id"] + ".json")).write_text(json.dumps(actual, indent=2) + "\n")
        if expected["error"] is not None:
            assert actual["code"] == "source_execution_error", item["id"]
            assert actual["sqlstate"] == expected["error"]["sqlState"], item["id"]
        else:
            assert [c["typeOid"] for c in expected["types"]] == [25, 1700, 1700, 1700, 1700]
            assert output is not None
            assert output.raw_request == request

            def by_identity(rows):
                return {row["equipment_id"]: row for row in rows}

            assert by_identity(output.envelope["aggregates"]) == by_identity(expected["rows"]), (
                item["id"]
            )


def test_unavailable_and_selector_precede_payload():
    poison = object()
    for admission in [None, DraftAdmission(), DraftAdmission(profile_id="other", enabled=True)]:
        with pytest.raises(Chw1Error, match="unavailable") as caught:
            run("bad", poison, admission)
        assert caught.value.code == "candidate_unavailable"
    with pytest.raises(Chw1Error) as caught:
        run("bad", poison, ADMISSION)
    assert caught.value.code == "rule_identity"


@pytest.mark.parametrize(
    "value",
    [
        b'{"a":0,"a":1}',
        b'{"x":{"a":0,"\\u0061":1}}',
        b'{"x":NaN}',
        b'{"x":Infinity}',
        b"\xff",
        b'{"x":"\\ud800"}',
        '"\ud800"',
    ],
)
def test_strict_json_before_shape(value):
    check_error(value, "strict_json", "")


def test_depth96_ignored_alias_and_significance():
    value = healthy()
    prefix = (
        raw(value)
        .decode()
        .replace(
            '"sourceTunerOverrides": {}',
            '"sourceTunerOverrides": {"require_run_proof":0,"require_operational_gate":TOKEN}',
        )
    )
    for count, passed in [(94, True), (95, False)]:
        request = prefix.replace("TOKEN", "[" * count + '"[\\"quoted]"' + "]" * count).encode()
        if passed:
            assert run(RULE, request, ADMISSION).raw_request == request
        else:
            check_error(request, "strict_json")
    for old in ["1e400", '"[ ] { }"', "false"]:
        request = prefix.replace("TOKEN", old).encode()
        assert run(RULE, request, ADMISSION).raw_request == request
    check_error(prefix.replace("TOKEN", "NaN").encode(), "strict_json")


@pytest.mark.parametrize("value", [True, {}, {"$serde_json::private::Number": "300"}])
def test_poll_kind(value):
    request = healthy()
    request["pollSeconds"] = value
    check_error(raw(request), "source_parameters", "/pollSeconds")


def test_alias_order_and_numeric_guard():
    value = healthy()
    value["sourceTunerOverrides"] = {"require_operational_gate": {}, "require_run_proof": 0}
    run(RULE, raw(value), ADMISSION)
    value["sourceTunerOverrides"] = {"require_operational_gate": 0, "require_run_proof": {}}
    check_error(raw(value), "source_parameters", "/sourceTunerOverrides/require_run_proof")
    for overrides, first in [
        ({"min_dt": None, "confirm_min": None}, "min_dt"),
        ({"confirm_min": None, "min_dt": None}, "confirm_min"),
    ]:
        value["sourceTunerOverrides"] = overrides
        check_error(raw(value), "source_parameters", "/sourceTunerOverrides/" + first)


def test_row_domain_and_exact_raw_bytes():
    value = healthy()
    value["rows"][1]["timestamp_utc"] = value["rows"][0]["timestamp_utc"]
    check_error(raw(value), "timestamp", "/rows/1/timestamp_utc")
    value = healthy()
    value["rows"][0]["equipment_id"] = "\0"
    check_error(raw(value), "equipment_identity")
    for bad in [True, "6", {"$serde_json::private::Number": "6"}]:
        value = healthy()
        value["rows"][0]["supply_chilled_water_temperature"] = bad
        check_error(raw(value), "numeric_cell")
    value = healthy()
    del value["rows"][0]["operating_status"]
    check_error(raw(value), "columns")
    value = healthy()
    for row in value["rows"]:
        row["equipment_id"] = "CHW-\u00e9"
    request = (
        b" \n"
        + raw(value).replace(b'"pump_operating_status": 1', b'"pump_operating_status": -0')
        + b"\n"
    )
    assert run(RULE, request, ADMISSION).raw_request == request


def test_bound_facade_no_inference_or_sorting():
    value = healthy()
    binding: dict[str, Any] = {
        "hardwareRef": "qualified-water-loop",
        "sourceIdentity": "CHW-HAND",
        "roles": {role: {"sourceColumn": role, "sourceUnit": unit} for role, unit in UNITS.items()},
    }
    assert (
        evaluate_bound(RULE, raw(value), binding, ADMISSION)["equipmentId"]
        == "qualified-water-loop"
    )
    value["rows"].reverse()
    with pytest.raises(Chw1Error) as caught:
        evaluate_bound(RULE, raw(value), binding, ADMISSION)
    assert caught.value.code == "timestamp"
    value["rows"] = []
    assert evaluate_bound(RULE, raw(value), binding, ADMISSION)["aggregate"] is None
    binding["roles"]["chiller_electric_power"]["sourceUnit"] = "W"
    with pytest.raises(Chw1Error) as caught:
        evaluate_bound(RULE, raw(value), binding, ADMISSION)
    assert caught.value.code == "binding"


def test_bound_hardware_unicode25_and_identity_kind():
    value = healthy()
    value["rows"] = []
    binding: dict[str, Any] = {
        "hardwareRef": "\x1c",
        "sourceIdentity": None,
        "roles": {role: {"sourceColumn": role, "sourceUnit": unit} for role, unit in UNITS.items()},
    }
    assert evaluate_bound(RULE, raw(value), binding, ADMISSION)["equipmentId"] == "\x1c"
    for blank in ["\x85", "\u3000"]:
        binding["hardwareRef"] = blank
        with pytest.raises(Chw1Error) as caught:
            evaluate_bound(RULE, raw(value), binding, ADMISSION)
        assert caught.value.path == "/binding/hardwareRef"
    binding["hardwareRef"] = "valid"
    binding["sourceIdentity"] = {}
    with pytest.raises(Chw1Error) as caught:
        evaluate_bound(RULE, raw(value), binding, ADMISSION)
    assert caught.value.path == "/binding/sourceIdentity"
