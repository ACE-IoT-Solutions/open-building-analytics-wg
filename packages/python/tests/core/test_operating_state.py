"""Independent classifier literals and native typed-input contract checks."""

import copy
import csv
import json
import math
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from open_building_analytics import classify_operating_state

ROOT = Path(__file__).resolve().parents[4]
VECTORS = ROOT / "classifiers/g36-mzvav/vectors"
TYPED_INPUTS = sorted((ROOT / "classifiers/g36-mzvav/typed-inputs").glob("*/input.json"))


@pytest.mark.parametrize("path", TYPED_INPUTS, ids=lambda path: path.parent.name)
def test_typed_numeric_text_is_not_inferred(path):
    case = json.loads(path.read_text())
    expected = json.loads((path.parent / "expected.json").read_text())
    assert classify_operating_state(case["binding"], case["inputs"]) == expected


def test_numpy_numeric_arrays_remain_supported():
    import numpy as np

    config = {
        "contractVersion": "g36-mzvav-state-1",
        "mode": "supplied",
        "fanProof": {"source": "status", "column": "fan", "threshold": 0.05},
        "stateColumn": "state",
    }
    result = classify_operating_state(
        config,
        {
            "timestamps": np.array([0, 60], dtype=np.int64),
            "columns": {"fan": np.array([1, 1], dtype=np.float32), "state": np.array([1, 2])},
        },
    )
    assert result == {
        "rows": [
            {"state": state, "assessment": "classified", "reason": None, "input": None}
            for state in [1, 2]
        ]
    }


def csv_inputs(path):
    with path.open() as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        names = reader.fieldnames or []

    def number(text):
        try:
            value = float(text)
            return value if math.isfinite(value) else None
        except (TypeError, ValueError, OverflowError):
            return None

    def utc(text):
        try:
            timestamp = datetime.fromisoformat(text)
            if timestamp.utcoffset() == timedelta(0):
                return timestamp.timestamp()
        except (TypeError, ValueError, OverflowError):
            pass
        return float("nan")

    return {
        "timestamps": [utc(row["timestamp_utc"]) for row in rows],
        "columns": {
            name: [number(row[name]) for row in rows] for name in names if name != "timestamp_utc"
        },
    }


@pytest.mark.parametrize(
    "case_path", sorted(VECTORS.glob("*/case.json")), ids=lambda p: p.parent.name
)
def test_classifier_hand_oracle(case_path):
    case = json.loads(case_path.read_text())
    expected = json.loads((case_path.parent / "expected.json").read_text())
    actual = classify_operating_state(case["binding"], csv_inputs(case_path.parent / "input.csv"))
    assert actual == expected


def binding():
    return json.loads((VECTORS / "common-all-states/case.json").read_text())["binding"]


def inputs(count=1):
    return {
        "timestamps": list(range(count)),
        "columns": {
            "fan": [1.0] * count,
            "heat": [10.0] * count,
            "cool": [0.0] * count,
            "damper": [20.0] * count,
        },
    }


def test_structural_validation_precedes_off_and_missing_data():
    config = binding()
    del config["fanProof"]["threshold"]
    data = inputs()
    del data["columns"]["heat"]
    data["columns"]["fan"] = [0.0]
    assert classify_operating_state(config, data) == {
        "error": {"code": "invalid_configuration", "path": "/fanProof/threshold"}
    }


def test_every_column_length_is_validated_even_if_unbound():
    data = inputs()
    data["columns"]["ignored"] = [1.0, 2.0]
    assert classify_operating_state(binding(), data) == {
        "error": {"code": "invalid_input_shape", "path": "/columns/ignored"}
    }


def test_missing_columns_use_escaped_pointer_order():
    config = {
        "contractVersion": "g36-mzvav-state-1",
        "mode": "supplied",
        "fanProof": {"source": "status", "column": "a~b", "threshold": 0.05},
        "stateColumn": "a/b",
    }
    assert classify_operating_state(config, {"timestamps": [0], "columns": {}}) == {
        "error": {"code": "missing_column", "path": "/columns/a~0b"}
    }


def test_timestamp_error_uses_numeric_original_index():
    data = inputs(12)
    data["timestamps"][2] = 1
    data["timestamps"][10] = 9
    assert classify_operating_state(binding(), data) == {
        "error": {"code": "invalid_timestamp", "path": "/rows/2"}
    }


def test_nonfinite_timestamps_do_not_return_partial_classification():
    data = inputs(2)
    data["timestamps"][1] = float("inf")
    assert classify_operating_state(binding(), data) == {
        "error": {"code": "invalid_timestamp", "path": "/rows/1"}
    }


def test_inputs_and_configuration_remain_owned_by_caller():
    config, data = binding(), inputs(2)
    before = copy.deepcopy((config, data))
    assert classify_operating_state(config, data)["rows"][0]["state"] == 1
    assert (config, data) == before


def test_aliased_status_command_still_obeys_percent_domain():
    config = binding()
    config["heatingCoil"]["commandColumn"] = "fan"
    data = inputs()
    data["columns"]["fan"] = [101.0]
    assert classify_operating_state(config, data) == {
        "rows": [
            {"state": None, "assessment": "unknown", "reason": "invalid_input", "input": "fan"}
        ]
    }


def test_boolean_proof_is_not_inferred_to_be_numeric():
    data = inputs()
    data["columns"]["fan"] = [True]
    assert classify_operating_state(binding(), data) == {
        "rows": [
            {"state": None, "assessment": "unknown", "reason": "run_proof_unknown", "input": "fan"}
        ]
    }


def test_boolean_state_is_missing_numeric_evidence():
    config = {
        "contractVersion": "g36-mzvav-state-1",
        "mode": "supplied",
        "fanProof": {"source": "status", "column": "fan", "threshold": 0.05},
        "stateColumn": "state",
    }
    data = {"timestamps": [0], "columns": {"fan": [1.0], "state": [True]}}
    assert classify_operating_state(config, data) == {
        "rows": [
            {"state": None, "assessment": "unknown", "reason": "missing_input", "input": "state"}
        ]
    }


def test_boolean_timestamp_is_not_an_epoch():
    data = inputs()
    data["timestamps"] = [False]
    assert classify_operating_state(binding(), data) == {
        "error": {"code": "invalid_timestamp", "path": "/rows/0"}
    }
