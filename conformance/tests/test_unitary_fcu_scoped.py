"""Frozen source-scoped membership, qualification and declared comparison limits."""

from collections import Counter
from pathlib import Path
from typing import Any

import pytest

from conformance.unitary_fcu import IDS, copy_context
from conformance.unitary_fcu_scoped import _unique, cases, differences, scientific_projection

ROOT = Path(__file__).resolve().parents[2]


def test_source_scoped_membership_has_no_full_legacy_claim():
    rows = [case for rule in IDS for case in cases(ROOT, rule)]
    assert Counter(case["scope"] for case in rows) == {"scientific": 107, "transport": 118}
    assert len({case["id"] for case in rows}) == 225
    assert sum("#qualified-fixture" in case.get("inputIdentity", "") for case in rows) == 44
    assert all(case["id"].startswith(case["scope"] + ":") for case in rows)


def test_scientific_comparison_excludes_only_declared_diagnostic_variants():
    case = next(case for case in cases(ROOT, IDS[0]) if case["scope"] == "scientific")
    result: dict[str, Any] = {
        **case["expected"],
        "summary": {**case["expected"]["summary"], "reason": "variant"},
    }
    actual = {"result": result, "trace": {"state": "native variant"}}
    assert not differences(actual, case)
    result["summary"]["coveredSeconds"] += 1
    assert differences(actual, case)
    assert set(scientific_projection(result)["summary"]) == {
        "status",
        "activeSeconds",
        "coveredSeconds",
        "faultSeconds",
    }


def test_duplicate_scientific_identity_refuses():
    with pytest.raises(ValueError, match="Duplicate"):
        _unique([{"caseId": "same"}, {"caseId": "same"}])


def test_copied_source_context_preserves_exact_qualification(tmp_path):
    copy_context(ROOT, tmp_path)
    assert list(cases(tmp_path, IDS[3])) == list(cases(ROOT, IDS[3]))
    path = tmp_path / "conformance/_generated/unitary-fcu-scoped-v1/qualification-ledger.json"
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="checksum"):
        list(cases(tmp_path, IDS[3]))


def test_transport_scopes_are_not_full_response_comparisons():
    admitted = {"scope": "transport", "expected": {"kind": "admitted"}}
    assert not differences({"result": {}, "trace": {}}, admitted)
    assert differences({"error": {"code": "bad"}}, admitted)
    refused = {"scope": "transport", "expected": {"kind": "refusal", "code": "shape", "path": "/x"}}
    assert not differences({"error": {"code": "shape", "path": "/x"}}, refused)
    assert differences({"error": {"code": "shape", "path": "/y"}}, refused)


def test_full_registry_uniqueness_and_all_original_missing_flag_refusals():
    from conformance.unitary_fcu import loads, native_cases
    from conformance.unitary_fcu_scoped import DIRECTORY

    scoped = [case for rule in IDS for case in cases(ROOT, rule)]
    native = [case for rule in IDS for case in native_cases(ROOT, rule)]
    all_ids = [case["id"] for case in [*scoped, *native]]
    assert len(all_ids) == len(set(all_ids)) == 272
    requests = _unique(loads((ROOT / DIRECTORY / "requests.json").read_bytes()))
    ledger = _unique(loads((ROOT / DIRECTORY / "qualification-ledger.json").read_bytes()))
    transport = {case["id"]: case for case in scoped if case["scope"] == "transport"}
    for original_id in ledger:
        case = transport["transport:" + original_id]
        assert case["request"] == requests[original_id]["requestJson"]
        assert case["expected"] == {
            "kind": "refusal",
            "code": "invalid_configuration",
            "path": "/unitaryBinding/returnSensorInstalled",
        }


@pytest.mark.parametrize("rule", ["g36.fcu.fc99", "g36.szvav.fc01", True, None])
def test_unknown_rule_before_scoped_authority_access(tmp_path, rule):
    with pytest.raises(ValueError, match="Unknown canonical"):
        list(cases(tmp_path, rule))
