"""ABI/schema and source-witness checks only; no scientific evaluator or new goldens."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

import pytest

from scripts.validate_cards import validator
from scripts.vpacc_profiles import validate_binding

ROOT = Path(__file__).resolve().parents[4]
EVIDENCE = ROOT / "docs/evidence/vpacc-native-contract-corrections"


def read(path):
    return json.loads(path.read_text())


def test_positive_covered_branch_pins_original_insufficient_coverage_witness():
    pin = read(EVIDENCE / "contract-clarification/coverage-witness-pin.json")
    source = ROOT / pin["sourcePath"]
    assert hashlib.sha256(source.read_bytes()).hexdigest() == pin["sourceSha256"]
    case = read(source)["cases"][int(pin["jsonPointer"].rsplit("/", 1)[1])]
    assert case["id"] == pin["caseId"] == "coverage-below-floor"
    canonical = json.dumps(case, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(canonical).hexdigest() == pin["caseSemanticSha256"]
    assert case["expected"] == {
        "active": 120,
        "covered": 60,
        "fault": 0,
        "status": "not_assessed",
        "reason": "insufficient_coverage",
    }
    contract = " ".join((EVIDENCE / "native-contract-preparation.md").read_text().split())
    assert "otherwise not_assessed/insufficient_coverage" in contract
    assert contract.index("coveredSeconds>0") < contract.index("ONLY coveredSeconds=0")


def test_existing_semantic_role_error_precedes_conditional_calibration_error():
    folder = ROOT / "rules/vpacc/airflow"
    card = read(folder / "card.yaml")
    binding = read(folder / "vectors/healthy/case.json")["vpaccBinding"]
    binding["roles"]["flow"]["unit"] = "wrong-unit"
    binding["calibration"]["sigma"] = 0
    errors = validate_binding(card, binding, ROOT)
    assert errors[0].startswith("invalid_binding:")
    assert any(error.startswith("invalid_calibration:") for error in errors)
    # Running the entire conditional schema at the common phase would preempt
    # this semantic unit failure with a calibration failure. It is not that phase.
    schema_errors = list(validator("vpacc-binding.schema.json", ROOT).iter_errors(binding))
    assert schema_errors and all(error.path[0] == "calibration" for error in schema_errors)
    binding["structural"]["pressureIndependent"] = False
    binding["roles"] = "conditional value not inspected for absent channel"
    binding["calibration"] = "conditional value not inspected for absent channel"
    assert validate_binding(card, binding, ROOT) == []


@pytest.mark.parametrize(
    "error_path",
    [
        path
        for path in sorted((ROOT / "rules/vpacc").glob("*/vectors/*/expected.json"))
        if "error" in read(path)
    ],
)
def test_original_code_only_refusal_is_projection_not_actual_native_abi(error_path):
    expected = read(error_path)
    assert validator("vpacc-vector-expected.schema.json", ROOT).is_valid(expected)
    native = validator("vpacc-native-result.schema.json", ROOT)
    assert not native.is_valid(expected)
    example = deepcopy(expected)
    example["error"]["path"] = "/frame/timestamps/2"
    assert native.is_valid(example)


@pytest.mark.parametrize("path", [None, 1, "not/a/pointer", "/bad~escape"])
def test_actual_native_refusal_rejects_missing_or_malformed_path(path):
    envelope = {
        "policyId": "oba-vpacc-6964-corrected-60s-v1",
        "error": {"code": "invalid_timestamp", "path": path},
    }
    native = validator("vpacc-native-result.schema.json", ROOT)
    assert not native.is_valid(envelope)
    envelope["error"].pop("path")
    assert not native.is_valid(envelope)


@pytest.mark.parametrize(
    "code,path", [("unknown_rule", "/ruleId"), ("invalid_parameter", "/params/coverageFloor")]
)
def test_selector_and_parameter_codes_are_actual_abi_only(code, path):
    envelope = {
        "policyId": "oba-vpacc-6964-corrected-60s-v1",
        "error": {"code": code, "path": path},
    }
    assert validator("vpacc-native-result.schema.json", ROOT).is_valid(envelope)
    assert not validator("vpacc-vector-expected.schema.json", ROOT).is_valid(envelope)


@pytest.mark.parametrize(
    "token", ["1970-01-01T00:00:00.000000001Z", "1970-01-01T00:00:00.000001001Z"]
)
def test_timestamp_subclass_rejects_submicroseconds_before_calendar_extraction(token):
    import pandas as pd
    from scripts.vpacc_clock import ClockError, coordinate_microseconds

    value = pd.Timestamp(token)
    assert value.nanosecond == 1
    with pytest.raises(ClockError, match="submicrosecond"):
        coordinate_microseconds(value)


def test_timestamp_subclass_exact_one_microsecond_is_accepted():
    import pandas as pd
    from scripts.vpacc_clock import coordinate_microseconds

    assert coordinate_microseconds(pd.Timestamp("1970-01-01T00:00:00.000001Z")) == 1


@pytest.mark.parametrize(
    "token,tick",
    [
        ("0001-01-01T00:00:00Z", -62_135_596_800_000_000),
        ("9999-12-31T23:59:59.999999Z", 253_402_300_799_999_999),
    ],
)
def test_timestamp_subclass_does_not_impose_pandas_nanosecond_range(token, tick):
    import pandas as pd
    from scripts.vpacc_clock import coordinate_microseconds

    assert coordinate_microseconds(pd.Timestamp(token)) == tick
