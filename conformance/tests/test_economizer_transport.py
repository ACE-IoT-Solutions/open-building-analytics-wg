"""Adversarial transport/comparison and runtime provenance checks, without FDD math."""

import json
import math
from typing import Any, cast

import pytest

from conformance.economizer import PROFILE, compare, decode_case, read_frame
from conformance.provenance import corpus_digest


@pytest.mark.parametrize(
    "actual,expected",
    [
        (True, 1),
        (1, True),
        (False, 0),
        (0.0, -0.0),
        (math.nextafter(1.0, 2.0), 1.0),
        (float("nan"), 1.0),
        ({"raw": [], "extra": 0}, {"raw": []}),
        ({"total": 300}, {"total": "300.000000"}),
        ({"total": "300"}, {"total": "300.000000"}),
    ],
)
def test_exact_comparison_rejects_mutations(actual, expected):
    assert compare(actual, expected)


def test_error_envelope_refuses_partial_success_and_checks_state():
    expected = {
        "profileId": PROFILE,
        "error": {
            "code": "source_execution_error",
            "sqlstate": "22003",
        },
    }
    error = {"code": "source_execution_error", "sqlstate": "22003", "message": "details"}
    assert not compare({"error": error}, expected)
    assert compare({"error": error, "raw": []}, expected)
    assert compare({"error": {**error, "sqlstate": "22004"}}, expected)
    assert compare({"error": {"code": "source_execution_error"}}, expected)


@pytest.mark.parametrize(
    "text",
    [
        "timestamp_utc,x,x\n2026-01-01T00:00:00Z,1,2\n",
        "timestamp_utc,x\n2026-01-01T00:00:00Z,1,2\n",
        "timestamp_utc,x\n2026-01-01T00:00:00Z\n",
    ],
)
def test_csv_rejects_ambiguous_shape(tmp_path, text):
    path = tmp_path / "input.csv"
    path.write_text(text)
    with pytest.raises(ValueError):
        read_frame(path, identities=True)


def test_csv_preserves_clock_identity_and_decimal_bits(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text(
        "timestamp_utc,equipment_id,x,y,z\n"
        "2300-01-01T00:00:00.000001Z,001,1.0000000000000002,True,1e999\n"
    )
    frame = read_frame(path, identities=True)
    assert frame["timestamps"] == ["2300-01-01T00:00:00.000001Z"]
    assert frame["equipment_ids"] == ["001"]
    assert frame["columns"] == {"x": [math.nextafter(1.0, 2.0)], "y": [None], "z": [None]}


def test_decode_rejects_conflicting_poll_and_wrong_profile(tmp_path):
    path = tmp_path / "case.json"
    case = {"profileId": PROFILE, "params": {"pollSeconds": 300}, "pollSeconds": 600}
    path.write_text(json.dumps(case))
    with pytest.raises(ValueError, match="Conflicting"):
        decode_case(path, "openfdd.econ-1")
    path.write_text(json.dumps({**case, "profileId": "wrong"}))
    with pytest.raises(ValueError, match="wrong economizer profile"):
        decode_case(path, "openfdd.econ-1")


@pytest.mark.parametrize("name", ["config.json", "_registry.json", "primitives/runtime.json"])
def test_runtime_json_bytes_are_in_corpus_digest(tmp_path, name):
    runtime = tmp_path / "packages/python/src/open_building_analytics/economizer_screening"
    path = runtime / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('{"pin":"original"}\n')
    before = corpus_digest(tmp_path, "python")
    path.write_text('{"pin":"mutated"}\n')
    assert corpus_digest(tmp_path, "python") != before
    path.write_text('{"pin":"original"}\n')
    assert corpus_digest(tmp_path, "python") == before


def test_real_catalog_availability_precedes_poison():
    from open_building_analytics import describe, evaluate_economizer, run

    class Poison:
        def __getattribute__(self, name):
            raise AssertionError(name)

        def __iter__(self):
            raise AssertionError("iteration")

    for number in range(1, 7):
        rule = f"openfdd.econ-{number}"
        if describe(rule)["implementations"]["python"]["status"] != "not_implemented":
            continue
        with pytest.raises(NotImplementedError):
            evaluate_economizer(
                rule, Poison(), Poison(), economizer_binding=Poison(), weather=Poison()
            )
        for evaluate in (evaluate_economizer, run):
            with pytest.raises(NotImplementedError):
                evaluate(rule, cast(Any, Poison()), cast(Any, Poison()))
