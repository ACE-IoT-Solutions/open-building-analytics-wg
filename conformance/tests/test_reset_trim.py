"""Custody, literal identity and exact response comparison; no evaluator/capability mocks."""

from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import shutil
from typing import Any

import pytest

from conformance.build_matrix import build_matrix
from conformance.reset_trim import PROFILE, compare, decode_case, request_json

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "rules/openfdd/reset-1/vectors/R-fault/case.json"


def miniature(root):
    target = root / SOURCE.relative_to(ROOT)
    target.parent.mkdir(parents=True)
    shutil.copyfile(SOURCE, target)
    ledger = root / "spec/profiles" / PROFILE / "reset-1-corpus.json"
    ledger.parent.mkdir(parents=True)
    original = json.loads((ROOT / ledger.relative_to(root)).read_text())
    original["cases"] = [row for row in original["cases"] if row["id"] == "R-fault"]
    ledger.write_text(json.dumps(original))
    return target, ledger


def test_all_70_original_literal_composites_and_request_text():
    count = 0
    for slug in ("reset-1", "trim-1"):
        kinds = set()
        for path in (ROOT / "rules/openfdd" / slug).glob("vectors/*/case.json"):
            original = json.loads(path.read_text())
            decoded = decode_case(path, root=ROOT)
            assert decoded == original
            assert json.loads(request_json(path, root=ROOT)) == original["request"]
            assert not compare(decoded["expected"], original["expected"])
            kinds.add(original["kind"])
            count += 1
        assert kinds == {"fault", "healthy", "boundary", "missing", "irregular", "gap", "gate-off"}
    assert count == 70


def test_request_extraction_preserves_original_number_lexemes_and_key_order(tmp_path):
    path, ledger = miniature(tmp_path)
    content = path.read_text().replace('"poll_seconds": 300', '"poll_seconds": 3.00e2')
    path.write_text(content)
    record = json.loads(ledger.read_text())
    record["cases"][0]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    ledger.write_text(json.dumps(record))
    raw = request_json(path, root=tmp_path)
    assert '"poll_seconds": 3.00e2' in raw
    assert raw.index('"profile_id"') < raw.index('"rule_id"') < raw.index('"parameters"')


@pytest.mark.parametrize(
    "mutation", ["bytes", "duplicate", "missing", "extra", "identity", "profile", "duplicate-json"]
)
def test_custody_and_membership_refuse_changed_authority(tmp_path, mutation):
    path, ledger = miniature(tmp_path)
    records = json.loads(ledger.read_text())
    if mutation == "bytes":
        path.write_bytes(path.read_bytes() + b"\n")
    elif mutation == "duplicate":
        records["cases"].append(deepcopy(records["cases"][0]))
    elif mutation == "missing":
        records["cases"] = []
    elif mutation == "extra":
        sibling = path.parent.with_name("extra") / "case.json"
        sibling.parent.mkdir()
        sibling.write_bytes(path.read_bytes())
    else:
        case = json.loads(path.read_text())
        if mutation == "identity":
            case["case_id"] = "different"
        elif mutation == "profile":
            case["request"]["profile_id"] = "different"
        content = json.dumps(case)
        if mutation == "duplicate-json":
            content = content.replace(
                '"case_id": "R-fault"', '"case_id":"R-fault","case_id":"R-fault"'
            )
        path.write_text(content)
        records["cases"][0]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    ledger.write_text(json.dumps(records))
    with pytest.raises(ValueError):
        decode_case(path, root=tmp_path)


def rich() -> dict[str, Any]:
    return {
        "timeline": [
            {"equipment_id": "a", "raw_fault": 1, "held_seconds": 0.0},
            {"equipment_id": "b", "raw_fault": 0, "held_seconds": 1.0},
        ],
        "source_summary": [
            {"equipment_id": "a", "fault_hours": "0.0", "fault_pct": None},
            {"equipment_id": "b", "fault_hours": "1.000", "fault_pct": "100.0"},
        ],
    }


def test_only_unique_summary_equipment_order_is_unordered():
    expected = rich()
    actual = deepcopy(expected)
    actual["source_summary"].reverse()
    assert not compare(actual, expected)
    actual["timeline"].reverse()
    assert compare(actual, expected)


@pytest.mark.parametrize("value", [True, 1.0, "1", None])
def test_flag_kinds_are_exact(value):
    expected = rich()
    actual = deepcopy(expected)
    actual["timeline"][0]["raw_fault"] = value
    assert compare(actual, expected)


@pytest.mark.parametrize(
    "mutation",
    [
        "duplicate",
        "missing-id",
        "numeric-id",
        "empty-id",
        "not-array",
        "keys",
        "text-scale",
        "null",
    ],
)
def test_summary_identity_keys_text_and_null_are_exact(mutation):
    expected = rich()
    actual = deepcopy(expected)
    if mutation == "duplicate":
        actual["source_summary"][1] = actual["source_summary"][0]
    elif mutation == "missing-id":
        del actual["source_summary"][0]["equipment_id"]
    elif mutation == "numeric-id":
        actual["source_summary"][0]["equipment_id"] = 1
    elif mutation == "empty-id":
        actual["source_summary"][0]["equipment_id"] = ""
    elif mutation == "not-array":
        actual["source_summary"] = {}
    elif mutation == "keys":
        actual["source_summary"][0]["extra"] = None
    elif mutation == "text-scale":
        actual["source_summary"][0]["fault_hours"] = "0"
    else:
        actual["source_summary"][0]["fault_pct"] = "null"
    assert compare(actual, expected)


@pytest.mark.parametrize("value", [-0.0, math.inf, -math.inf, math.nan, True])
def test_elapsed_numbers_require_finite_binary64_bits_and_signed_zero(value):
    actual = rich()
    actual["timeline"][0]["held_seconds"] = value
    assert compare(actual, rich())


def test_one_ulp_change_is_not_a_tolerance_match():
    actual = rich()
    actual["timeline"][1]["held_seconds"] = math.nextafter(1.0, 2.0)
    assert compare(actual, rich())


def test_matrix_requires_all_literal_case_identities_without_basis_projection():
    matrix = build_matrix([], root=ROOT)
    rows = {row["id"]: row for row in matrix["rules"]}
    for rule, count in (("openfdd.reset-1", 43), ("openfdd.trim-1", 27)):
        for cell in rows[rule]["languages"].values():
            assert cell["casesRequired"] == (0 if cell["status"] == "not applicable" else count)


def test_installed_rust_inputs_are_json_lines_with_literal_request_ownership(tmp_path):
    from scripts.rust_package.acceptance import prepare

    expected = prepare(tmp_path)
    lines = (tmp_path / "requests.jsonl").read_text().splitlines()
    requests = [json.loads(line) for line in lines]
    assert len(requests) == len(expected) + 1
    literal = [row for row in requests if "resetTrimRequest" in row]
    assert len(literal) == 70
    for row in literal:
        slug = row["ruleId"].removeprefix("openfdd.")
        path = ROOT / "rules/openfdd" / slug / "vectors" / row["caseId"] / "case.json"
        original = decode_case(path, row["ruleId"], root=ROOT)
        assert row["resetTrimRequest"] == original["request"]
        assert list(row["resetTrimRequest"]) == list(original["request"])
        assert list(row["resetTrimRequest"]["parameters"]) == list(
            original["request"]["parameters"]
        )
        assert expected[(row["ruleId"], row["caseId"])] == original["expected"]
