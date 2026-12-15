"""Read-only frozen-oracle comparisons; candidate never writes expectations."""

import json
from pathlib import Path
import struct
import pytest
from open_building_analytics.source_screening import ScreeningError, evaluate_candidate
from open_building_analytics.source_screening.frame import csv_frame

ROOT = Path(__file__).resolve().parents[4]
ORIGINAL = ROOT
METADATA = ROOT
EVIDENCE = Path("docs/evidence/openfdd-ahu-screening-admission")
DRAFT = EVIDENCE


def fixture(slug):
    return ROOT / "packages/python/tests/source_screening/fixtures/original" / slug / "fault"


def corpus():
    index = json.loads(
        (ROOT / "docs/evidence/source-screening-native-admission/fixture-custody.json").read_text()
    )
    paths = [ROOT / row["path"] for row in index["fixtures"]]
    assert len(paths) == len(set(paths)) == 183
    return paths


def compare(actual, expected, path=""):
    if isinstance(expected, dict):
        assert isinstance(actual, dict) and set(actual) == set(expected), path
        for key in expected:
            compare(actual[key], expected[key], path + "/" + key)
    elif isinstance(expected, list):
        assert isinstance(actual, list) and len(actual) == len(expected), path
        for index, (a, e) in enumerate(zip(actual, expected, strict=True)):
            compare(a, e, path + "/" + str(index))
    elif isinstance(expected, bool) or expected is None or isinstance(expected, str):
        assert type(actual) is type(expected) and actual == expected, (path, actual, expected)
    else:
        assert type(actual) in (int, float) and type(expected) in (int, float), path
        assert struct.pack(">d", float(actual)) == struct.pack(">d", float(expected)), (
            path,
            actual,
            expected,
        )


def load(path):
    case = json.loads((path / "case.json").read_text())
    params = {**case["params"], "pollSeconds": case["pollSeconds"]}
    return case, params, csv_frame(path / "input.csv")


@pytest.mark.parametrize("path", corpus(), ids=lambda p: p.parent.parent.name + "/" + p.name)
def test_frozen_case(path):
    case, params, frame = load(path)
    expected = json.loads((path / "expected.json").read_text())
    if "error" in expected:
        with pytest.raises(ScreeningError) as failure:
            evaluate_candidate(case["ruleId"], frame, params, screening_binding=case["binding"])
        assert failure.value.code == "source_execution_error"
        assert failure.value.sqlstate == "22003"
    else:
        compare(
            evaluate_candidate(case["ruleId"], frame, params, screening_binding=case["binding"]),
            expected,
        )


COLUMN_CONTROLS = json.loads((ORIGINAL / EVIDENCE / "column-admission-controls.json").read_text())[
    "controls"
]


@pytest.mark.parametrize("control", COLUMN_CONTROLS, ids=lambda c: c["id"])
def test_columns(control):
    path = fixture(control["baseFixture"].split("/rules/")[1].split("/")[0])
    case, params, frame = load(path)
    frame = frame.drop(columns=[control["deleteColumn"]])
    with pytest.raises(ScreeningError) as failure:
        evaluate_candidate(case["ruleId"], frame, params, screening_binding=case["binding"])
    assert failure.value.code == control["expected"]["code"]
    assert failure.value.path == control["expected"]["path"]


def parameter_controls():
    result = []
    for path in sorted((METADATA / DRAFT / "parameter-admission-controls").glob("*.json")):
        result.extend(json.loads(path.read_text()).get("controls", []))
    assert len(result) == 57
    return result


@pytest.mark.parametrize("control", parameter_controls(), ids=lambda c: c["id"])
def test_parameters(control):
    slug = control["ruleId"].lower()
    path = fixture(slug)
    case, params, frame = load(path)
    params[control["parameter"]] = control["value"]
    with pytest.raises(ScreeningError) as failure:
        evaluate_candidate(case["ruleId"], frame, params, screening_binding=case["binding"])
    assert failure.value.code == control["expected"]["code"]
