"""Representation and clock tests; no VPACC scientific implementation is exercised."""

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import pytest

from scripts.vpacc_clock import ClockError, coordinate_microseconds, parse_utc_microseconds
from scripts.vpacc_fixture import load_fixture, typed_rows
from scripts.vpacc_profiles import fixture_admission
from scripts.vpacc_projection import validate_projection
from scripts.validate_cards import validator

ROOT = Path(__file__).resolve().parents[4]
REHEAT = ROOT / "rules/vpacc/reheat-differential"
EVIDENCE = ROOT / "docs/evidence/vpacc-native-contract-corrections"


def read(path):
    return json.loads(path.read_text())


def test_explicit_typed_route_preserves_numeric_text_and_csv_preimage():
    case_path = REHEAT / "vectors/invalid-command-0/case.json"
    case = read(case_path)
    original = read(EVIDENCE / "original-invalid-command-0.case.json")
    assert {k: v for k, v in case.items() if k != "typedInput"} == original
    table = read(case_path.parent / "input.typed.json")
    assert validator("vpacc-typed-input.schema.json", ROOT).is_valid(table)
    headers, rows = load_fixture(case_path)
    command = case["vpaccBinding"]["roles"]["reheatCommand"]["column"]
    assert all(type(row[command]) is str and row[command] == "0" for row in rows)
    _, companion = load_fixture(REHEAT / "vectors/sustained-fault/case.json")
    # The legacy CSV numeral remains an ordinary finite numeric token for a CSV adapter.
    assert all(float(row[command]) == 0 for row in companion)
    assert fixture_admission(read(REHEAT / "card.yaml"), case, headers, rows, ROOT) is None
    # Immutable copies from full commit 65e3d8c5e6def3cd20af3f0bc415d891ec4498a5
    # keep custody meaningful in shallow checkouts without consulting Git history.
    preimages = EVIDENCE / "_generated/shallow-checkout-preimages"
    pins = {
        "input.csv": "3f0c1e41105d405d09a702d14d278622b5a13d46fd63b53f671c8eddaa828de9",
        "expected.json": "8070ad83b8189c64c26eb7d43d3672964c05d10448e057a97496cc355845aa3f",
    }
    for filename, expected_sha256 in pins.items():
        old = (preimages / filename).read_bytes()
        assert hashlib.sha256(old).hexdigest() == expected_sha256
        assert (case_path.parent / filename).read_bytes() == old


@pytest.mark.parametrize("mutation", ["length", "column", "nested", "clock", "equipment"])
def test_typed_table_rejects_malformed_shape(mutation):
    table = {
        "timestamps": ["1970-01-01T00:00:00Z"],
        "columns": {"point": ["0"]},
        "equipment_ids": ["01"],
    }
    bad = deepcopy(table)
    if mutation == "length":
        bad["columns"]["point"] = []
    elif mutation == "column":
        bad["columns"]["alias"] = bad["columns"].pop("point")
    elif mutation == "nested":
        bad["columns"]["point"] = [{}]
    elif mutation == "clock":
        bad["timestamps"] = ["1970-01-01 00:00:00Z"]
    else:
        bad["equipment_ids"] = [1]
    with pytest.raises(ValueError):
        typed_rows(bad, ["point"])


def test_hand_freeze_and_all_literal_projections():
    freeze = read(EVIDENCE / "hand-freeze.json")
    for item in freeze["files"]:
        assert hashlib.sha256((ROOT / item["path"]).read_bytes()).hexdigest() == item["sha256"]
    assert not validate_projection(ROOT)


@pytest.mark.parametrize("fraction", [".5", ",5", ".5000000000", ",5000000000"])
def test_fractional_origin_is_exact_and_admitted(fraction):
    case_path = ROOT / "rules/vpacc/airflow/vectors/sustained-fault/case.json"
    case = read(case_path)
    headers, rows = load_fixture(case_path)
    rows = rows[:3]
    for minute, row in enumerate(rows):
        row["timestamp_utc"] = f"1970-01-01T00:0{minute}:00{fraction}Z"
    card = read(case_path.parents[2] / "card.yaml")
    assert fixture_admission(card, case, headers, rows, ROOT) is None
    assert parse_utc_microseconds(rows[0]["timestamp_utc"]) == 500_000


@pytest.mark.parametrize(
    "token",
    [
        "1970-01-01T00:00:00.0000001Z",
        "1970-01-01 00:00:00Z",
        "19700101T000000Z",
        "1970-01-01T00:00:00-00:00",
        "1970-01-01T00:00:60Z",
        "0000-01-01T00:00:00Z",
        "2000-02-30T00:00:00Z",
        "1970-01-01T00:00:00,5junkZ",
    ],
)
def test_exact_grammar_refuses_before_any_normalization(token):
    with pytest.raises(ClockError):
        parse_utc_microseconds(token)


def test_iso_calendar_domain_is_broader_than_binary64_coordinate_domain():
    assert parse_utc_microseconds("0001-01-01T00:00:00Z") == -62_135_596_800_000_000
    assert parse_utc_microseconds("9999-12-31T23:59:59.999999Z") == 253_402_300_799_999_999
    assert coordinate_microseconds(0.5) == 500_000
    assert (
        coordinate_microseconds(datetime(1970, 1, 1, microsecond=500000, tzinfo=timezone.utc))
        == 500_000
    )
    for value in [True, float("nan"), 1e30, 253402300799.0, datetime(1970, 1, 1)]:
        with pytest.raises(ClockError):
            coordinate_microseconds(value)


def test_separate_native_schema_requires_rich_diagnostics_and_string_microticks():
    native = validator("vpacc-native-result.schema.json", ROOT)
    original = read(REHEAT / "vectors/healthy/expected.json")
    assert validator("vpacc-vector-expected.schema.json", ROOT).is_valid(original)
    assert not native.is_valid(original)
    fields = read(ROOT / "spec/vpacc-native-result.schema.json")["oneOf"][0]["properties"][
        "diagnostics"
    ]["properties"]
    assert fields["occupiedElapsedMicroseconds"]["items"]["type"] == ["string", "null"]
    assert "validSampleCount" in fields
    refused = {
        "policyId": "oba-vpacc-6964-corrected-60s-v1",
        "error": {"code": "invalid_timestamp", "path": "/frame/timestamps/1"},
    }
    assert native.is_valid(refused)
    assert validator("vpacc-vector-expected.schema.json", ROOT).is_valid(refused)
    assert not validator("vector-expected.schema.json", ROOT).is_valid(refused)
