"""Independent public classifier fixtures and structural/transport API contracts."""

from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[3]
SPEC = importlib.util.spec_from_file_location(
    "sql_classifier", ROOT / "packages/sql/harness/classifier.py"
)
assert SPEC and SPEC.loader
CLASSIFIER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CLASSIFIER)
CASES = sorted((ROOT / "classifiers/g36-mzvav/vectors").glob("*/case.json"))
TYPED_INPUTS = sorted((ROOT / "classifiers/g36-mzvav/typed-inputs").glob("*/input.json"))


@pytest.fixture(params=["duckdb", "postgres"])
def engine(request):
    if request.param == "postgres" and not os.environ.get("OBA_POSTGRES_DSN"):
        pytest.skip("PostgreSQL classifier verification requires OBA_POSTGRES_DSN")
    return request.param


@pytest.mark.parametrize("path", TYPED_INPUTS, ids=lambda path: path.parent.name)
def test_typed_numeric_text_is_not_inferred(engine, path):
    case = json.loads(path.read_text())
    expected = json.loads((path.parent / "expected.json").read_text())
    inputs = case["inputs"]
    assert (
        CLASSIFIER.classify(case["binding"], inputs["timestamps"], inputs["columns"], engine)
        == expected
    )


def test_csv_numeric_text_is_explicitly_parsed(engine, tmp_path):
    path = tmp_path / "observations.csv"
    path.write_text("timestamp_utc,fan,state\n1970-01-01T00:00:00Z,1,1\n1970-01-01T00:01:00Z,1,2\n")
    assert CLASSIFIER.classify_csv(binding(), path, engine) == {
        "rows": [
            {"state": state, "assessment": "classified", "reason": None, "input": None}
            for state in [1, 2]
        ]
    }


@pytest.mark.parametrize("path", CASES, ids=lambda path: path.parent.name)
def test_public_fixture(engine, path):
    case = json.loads(path.read_text())
    expected = json.loads((path.parent / "expected.json").read_text())
    assert CLASSIFIER.classify_csv(case["binding"], path.parent / "input.csv", engine) == expected


def binding() -> dict[str, Any]:
    return {
        "contractVersion": "g36-mzvav-state-1",
        "mode": "supplied",
        "fanProof": {"source": "status", "column": "fan", "threshold": 0.05},
        "stateColumn": "state",
    }


def test_validation_order_config_columns_all_lengths_timestamps(engine):
    configured = binding()
    configured["fanProof"]["threshold"] = None
    assert CLASSIFIER.classify(configured, [float("nan")], {}, engine) == {
        "error": {"code": "invalid_configuration", "path": "/fanProof/threshold"}
    }
    assert CLASSIFIER.classify(binding(), [float("nan")], {"fan": []}, engine) == {
        "error": {"code": "missing_column", "path": "/columns/state"}
    }
    # Unbound columns are also required to align; do not ignore bad extras.
    assert CLASSIFIER.classify(
        binding(), [float("nan")], {"fan": [1], "state": [1], "unused": []}, engine
    ) == {"error": {"code": "invalid_input_shape", "path": "/columns/unused"}}
    assert CLASSIFIER.classify(binding(), [float("nan")], {"fan": [1], "state": [1]}, engine) == {
        "error": {"code": "invalid_timestamp", "path": "/rows/0"}
    }


def test_timestamp_error_uses_earliest_numeric_row_index(engine):
    timestamps = [float(index) for index in range(12)]
    timestamps[2] = float("nan")
    timestamps[10] = float("nan")
    assert CLASSIFIER.classify(
        binding(), timestamps, {"fan": [1] * 12, "state": [1] * 12}, engine
    ) == {"error": {"code": "invalid_timestamp", "path": "/rows/2"}}


def test_shape_error_uses_escaped_lexical_json_pointer(engine):
    assert CLASSIFIER.classify(
        binding(), [0], {"fan": [1], "state": [1], "z": [], "a/b~c": []}, engine
    ) == {"error": {"code": "invalid_input_shape", "path": "/columns/a~1b~0c"}}


def test_column_names_are_bound_values_and_have_no_sql_identifier_semantics(engine):
    configured = binding()
    configured["fanProof"]["column"] = "fan'; DROP TABLE classifier_rows; --"
    configured["stateColumn"] = "state/非ASCII~"
    assert CLASSIFIER.classify(
        configured,
        [0],
        {configured["fanProof"]["column"]: [1], configured["stateColumn"]: [3]},
        engine,
    ) == {"rows": [{"state": 3, "assessment": "classified", "reason": None, "input": None}]}


@pytest.mark.parametrize("topology", [None, [], {}, 123])
def test_bad_topology_types_return_machine_error(engine, topology):
    configured = json.loads((CASES[0]).read_text())["binding"]
    configured = deepcopy(configured)
    configured["heatingCoil"] = {"installed": True, "commandColumn": "heat"}
    configured["topology"] = topology
    assert CLASSIFIER.classify(configured, [], {}, engine) == {
        "error": {"code": "invalid_configuration", "path": "/topology"}
    }


@pytest.mark.parametrize("installed", [None, "yes", 1])
def test_invalid_coil_discriminator_does_not_select_a_variant(engine, installed):
    configured = json.loads(
        (ROOT / "classifiers/g36-mzvav/vectors/common-all-states/case.json").read_text()
    )["binding"]
    configured["heatingCoil"] = {"installed": installed, "commandColumn": "heat"}
    assert CLASSIFIER.classify(configured, [], {}, engine) == {
        "error": {"code": "invalid_configuration", "path": "/heatingCoil/installed"}
    }


def test_boolean_numeric_cells_are_missing_not_one_or_zero(engine):
    assert CLASSIFIER.classify(binding(), [0], {"fan": [True], "state": [2]}, engine) == {
        "rows": [
            {"state": None, "assessment": "unknown", "reason": "run_proof_unknown", "input": "fan"}
        ]
    }
    assert CLASSIFIER.classify(binding(), [0], {"fan": [1], "state": [True]}, engine) == {
        "rows": [
            {"state": None, "assessment": "unknown", "reason": "missing_input", "input": "state"}
        ]
    }
    assert CLASSIFIER.classify(binding(), [True], {"fan": [1], "state": [2]}, engine) == {
        "error": {"code": "invalid_timestamp", "path": "/rows/0"}
    }
