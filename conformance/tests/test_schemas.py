"""Required-field and type rejection checks for the actual shared contract schemas."""

import copy
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.validate_cards import validate, validator  # noqa: E402

CARD = json.loads((ROOT / "rules/g36.mzvav/fc01/card.yaml").read_text())
CASE_PATH = ROOT / "rules/g36.mzvav/fc01/vectors/fault"
CASE = json.loads((CASE_PATH / "case.json").read_text())
EXPECTED = json.loads((CASE_PATH / "expected.json").read_text())
SCHEMAS = {
    name: json.loads((ROOT / "spec" / name).read_text())
    for name in ["rule-card.schema.json", "vector-case.schema.json", "vector-expected.schema.json"]
}


@pytest.fixture(scope="module")
def validators():
    return {name: validator(name) for name in SCHEMAS}


@pytest.mark.parametrize("field", SCHEMAS["rule-card.schema.json"]["required"])
def test_every_card_required_field_rejected_by_name(validators, field):
    value = {key: val for key, val in CARD.items() if key != field}
    errors = list(validators["rule-card.schema.json"].iter_errors(value))
    assert any(field in error.message for error in errors), field


@pytest.mark.parametrize("field", SCHEMAS["vector-case.schema.json"]["required"])
def test_every_case_required_field_rejected_by_name(validators, field):
    value = {key: val for key, val in CASE.items() if key != field}
    assert any(
        field in error.message for error in validators["vector-case.schema.json"].iter_errors(value)
    ), field


EXPECTED_SCHEMA = SCHEMAS["vector-expected.schema.json"]
CANONICAL_EXPECTED_SCHEMA = EXPECTED_SCHEMA.get("oneOf", [EXPECTED_SCHEMA])[0]


def messages(error):
    yield error.message
    for child in error.context:
        yield from messages(child)


@pytest.mark.parametrize("field", CANONICAL_EXPECTED_SCHEMA["required"])
def test_every_expected_required_field_rejected_by_name(validators, field):
    value = {key: val for key, val in EXPECTED.items() if key != field}
    assert any(
        field in message
        for error in validators["vector-expected.schema.json"].iter_errors(value)
        for message in messages(error)
    ), field


@pytest.mark.parametrize("invalid", [0, 1, 0.5, "true", "null", [], {}])
def test_series_accept_only_booleans_and_null(validators, invalid):
    value = copy.deepcopy(EXPECTED)
    value["raw"][0] = invalid
    assert list(validators["vector-expected.schema.json"].iter_errors(value))


def test_nullable_series_and_fractional_seconds_are_valid(validators):
    value = copy.deepcopy(EXPECTED)
    value["raw"] = [True, False, None]
    value["confirmed"] = [False, False, None]
    value["summary"].update(faultSeconds=0.125, coveredSeconds=0.25, activeSeconds=0.5)
    assert not list(validators["vector-expected.schema.json"].iter_errors(value))
    case = copy.deepcopy(CASE)
    case["params"]["confirmationSeconds"] = 0.125
    assert not list(validators["vector-case.schema.json"].iter_errors(case))


@pytest.mark.parametrize("invalid", [None, -1, True, "60", [], {}])
def test_duration_must_be_nonnegative_number(validators, invalid):
    value = copy.deepcopy(EXPECTED)
    value["summary"]["coveredSeconds"] = invalid
    assert list(validators["vector-expected.schema.json"].iter_errors(value))


@pytest.mark.parametrize("invalid", [None, True, "25", [], {}])
def test_parameter_overrides_are_numeric_not_nullable(validators, invalid):
    value = copy.deepcopy(CASE)
    value["params"]["pressureError"] = invalid
    assert list(validators["vector-case.schema.json"].iter_errors(value))


@pytest.fixture
def copied_corpus(tmp_path):
    shutil.copytree(ROOT / "spec", tmp_path / "spec")
    for path in (ROOT / "rules").glob("*/*/card.yaml"):
        destination = tmp_path / path.parent.relative_to(ROOT)
        shutil.copytree(path.parent, destination)
    from conformance.tests.reset_trim_admission_support import copy_custody_inputs

    copy_custody_inputs(ROOT, tmp_path)
    from conformance.tests.schedule_runtime_admission_support import (
        copy_custody_inputs as copy_schedule_custody,
    )

    copy_schedule_custody(ROOT, tmp_path)
    return tmp_path


@pytest.mark.parametrize(
    "mutation, message",
    [
        ("logic-parameter", "undeclared parameter: absent"),
        ("logic-role", "undeclared role: absent"),
        ("pipeline-parameter", "undeclared pipeline parameter absent"),
        ("pipeline-role", "undeclared pipeline role absent"),
        ("role-register", "unregistered role absent"),
        ("symbol-role", "undeclared symbol role absent"),
        ("symbol-parameter", "undeclared symbol parameter absent"),
        ("smoothing-role", "undeclared pipeline smoothing roles"),
    ],
)
def test_unresolved_references_rejected_without_touching_checkout(copied_corpus, mutation, message):
    path = copied_corpus / "rules/g36.mzvav/fc01/card.yaml"
    card = json.loads(path.read_text())
    if mutation == "logic-parameter":
        card["logic"]["expression"]["args"][0]["args"][1] = {"parameter": "absent"}
    elif mutation == "logic-role":
        card["logic"]["expression"]["args"][0]["args"][0] = {"role": "absent"}
    elif mutation == "pipeline-parameter":
        card["pipeline"]["confirmation"]["secondsParameter"] = "absent"
    elif mutation == "pipeline-role":
        card["pipeline"]["runProof"]["statusRole"] = "absent"
    elif mutation == "symbol-role":
        card["math"]["symbols"][0]["role"] = "absent"
    elif mutation == "symbol-parameter":
        card["math"]["symbols"][0]["parameter"] = "absent"
    elif mutation == "smoothing-role":
        card["pipeline"]["smoothing"]["roles"] = ["absent"]
    else:
        card["roles"]["required"][0]["name"] = "absent"
    path.write_text(json.dumps(card))
    _, errors = validate(copied_corpus)
    assert any(message in error for error in errors), errors
