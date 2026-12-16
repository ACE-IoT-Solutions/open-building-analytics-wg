"""Independent original-decimal fixtures and private OA-1 boundary regression tests."""

from copy import deepcopy
import json
from math import copysign
import os
from pathlib import Path

import pytest

from open_building_analytics._oa1_candidate.admission import DraftAdmission, Oa1Error, RULE, decode
from open_building_analytics._oa1_candidate.engine import evaluate_raw
from open_building_analytics._oa1_candidate.parameters import parameters

ROOT = Path(__file__).resolve().parents[3]
DRAFT = ROOT / "docs/evidence/oa1-canonical-contract-draft-20261216/_generated"
CASES = json.loads((DRAFT / "all-bound-index.json").read_bytes())["cases"]
ALIASES = json.loads(
    (ROOT / "docs/evidence/oa1-alias-controls-20261216/_generated/hand.json").read_bytes()
)["cases"]
ADMITTED = DraftAdmission(enabled=True)


def healthy():
    return json.loads((DRAFT / "initial-seven/healthy/request.json").read_bytes())


def evaluate(request):
    return evaluate_raw(RULE, json.dumps(request), admission=ADMITTED)


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_complete_original_decimal_oracle(case):
    folder = DRAFT / "all-bound" / case["id"]
    request = (folder / "request.json").read_bytes()
    expected = json.loads((folder / "expected.json").read_bytes())
    result = evaluate_raw(RULE, request, admission=ADMITTED)
    if directory := os.environ.get("OBA_OA1_PROOF"):
        path = Path(directory) / "actual" / (case["id"] + ".json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(result, indent=2) + "\n")
    assert result == expected


@pytest.mark.parametrize("case", ALIASES, ids=[c["id"] for c in ALIASES])
def test_source_alias_priority(case):
    adapter = {
        "adapter": "source-tuner-v1",
        "pollSeconds": 300,
        "overrides": dict(case["orderedOverrides"]),
    }
    expected = case["expected"]
    if "type" in expected:
        with pytest.raises(Oa1Error) as failure:
            parameters(adapter)
        assert failure.value.code == "source_parameters"
        assert expected["messageContains"] in str(failure.value)
    else:
        assert parameters(adapter).require == expected["requireRunProof"]


class Poison:
    def __getattribute__(self, name):
        raise AssertionError("Payload/admission must not be observed")


@pytest.mark.parametrize("kind", ["missing", "disabled", "poison", "wrong-profile"])
def test_unavailable_before_payload(kind):
    admission = {
        "missing": lambda: None,
        "disabled": DraftAdmission,
        "poison": Poison,
        "wrong-profile": lambda: DraftAdmission(profile_id="fixed-six", enabled=True),
    }[kind]()
    with pytest.raises(Oa1Error) as failure:
        evaluate_raw(RULE, Poison(), admission=admission)
    assert failure.value.code == "candidate_unavailable"


def test_unknown_selector_before_payload():
    with pytest.raises(Oa1Error) as failure:
        evaluate_raw("openfdd.ahu-ducthi", Poison(), admission=ADMITTED)
    assert failure.value.code == "rule_identity"


@pytest.mark.parametrize(
    "raw",
    [
        b"\xff",
        '{"x":1,"x":2}',
        '{"x":1,"\\u0078":2}',
        '{"x":{"a":1,"a":2}}',
        '{"x":NaN}',
        '{"x":"\\ud800"}',
        '{"x":"' + chr(0xD800) + '"}',
    ],
)
def test_strict_original_json_refusal(raw):
    with pytest.raises(Oa1Error) as failure:
        evaluate_raw(RULE, raw, admission=ADMITTED)
    assert failure.value.code == "strict_json"


def test_wrong_payload_kind():
    with pytest.raises(Oa1Error) as failure:
        evaluate_raw(RULE, Poison(), admission=ADMITTED)
    assert failure.value.code == "request_shape"


@pytest.mark.parametrize("value", [True, "20", [], {}, float("inf")])
def test_numeric_cells_never_coerced(value):
    request = healthy()
    request["columns"]["mixed_air_temperature"][0] = value
    if value == float("inf"):
        raw = json.dumps(request).replace("Infinity", "1e400")
    else:
        raw = json.dumps(request)
    with pytest.raises(Oa1Error) as failure:
        evaluate_raw(RULE, raw, admission=ADMITTED)
    assert failure.value.code == "numeric_cell"


def test_original_negative_zero_and_underflow_sign_retained():
    value = decode('{"a":-0,"b":-1e-400}')
    assert copysign(1, value["a"]) == copysign(1, value["b"]) == -1


def test_binding_clock_columns_parameters_priority():
    request = healthy()
    request["timestampUtc"][0] = "bad clock"
    request["columns"]["mixed_air_temperature"].pop()
    request["parameterization"]["overrides"] = {"require_run_proof": None}
    with pytest.raises(Oa1Error) as failure:
        evaluate(request)
    assert (failure.value.code, failure.value.path) == ("clock", "/timestampUtc/0")
    request["binding"]["roles"]["mixed_air_temperature"]["sourceUnit"] = "DEG_F"
    with pytest.raises(Oa1Error) as failure:
        evaluate(request)
    assert failure.value.code == "binding"
    request = healthy()
    request["columns"]["mixed_air_temperature"].pop()
    request["parameterization"]["overrides"] = {"require_run_proof": None}
    with pytest.raises(Oa1Error) as failure:
        evaluate(request)
    assert failure.value.code == "column_length"


@pytest.mark.parametrize(
    "clock",
    [
        "2020-01-01T00:00:00",
        "2020-01-01T00:00:00.0000001Z",
        "2020-02-30T00:00:00Z",
        "2020-01-01T00:00:60Z",
        "2020-01-01T00:00:00+14:01",
    ],
)
def test_deliberately_narrower_clock_domain(clock):
    request = healthy()
    request["timestampUtc"][0] = clock
    with pytest.raises(Oa1Error) as failure:
        evaluate(request)
    assert failure.value.code == "clock"


def test_equivalent_offset_duplicate_refuses():
    request = healthy()
    request["timestampUtc"][1] = "2019-12-31T19:00:00-05:00"
    with pytest.raises(Oa1Error) as failure:
        evaluate(request)
    assert (failure.value.code, failure.value.path) == ("clock_order", "/timestampUtc/1")


def test_unbound_optional_is_explicit_null_and_bound_absent_refuses():
    request = healthy()
    expected = evaluate(request)
    request["columns"].pop("supply_fan_command")
    with pytest.raises(Oa1Error) as failure:
        evaluate(request)
    assert failure.value.code == "columns"
    request["binding"]["roles"]["supply_fan_command"]["column"] = None
    assert evaluate(request) == expected


def test_canonical_default_and_explicit_route():
    request = healthy()
    expected = json.loads((DRAFT / "initial-seven/healthy/expected.json").read_bytes())
    request["parameterization"] = {"adapter": "canonical-v1", "values": {}}
    assert evaluate(request) == expected
    source = parameters(
        {"adapter": "source-tuner-v1", "pollSeconds": 300, "overrides": {"confirm_min": 0}}
    )
    tiny = parameters({"adapter": "canonical-v1", "values": {"confirmationSeconds": 5e-324}})
    assert tiny.confirmation.text == source.confirmation.text == "0"


def test_evaluation_does_not_mutate_request_or_alias_order():
    request = healthy()
    request["parameterization"]["overrides"] = {
        "require_operational_gate": None,
        "require_run_proof": 1,
    }
    before = deepcopy(request)
    evaluate(request)
    assert request == before


BRANCHES = json.loads((DRAFT.parent / "branch-controls/_generated/hand.json").read_bytes())["cases"]
ADAPTERS = json.loads((DRAFT.parent / "adapter-controls/_generated/hand.json").read_bytes())[
    "cases"
]


@pytest.mark.parametrize("case", BRANCHES, ids=[c["id"] for c in BRANCHES])
def test_predeclared_source_overflow_scale_controls(case):
    source = case["request"]
    request = healthy()
    request["timestampUtc"] = [r["timestamp_utc"] for r in source["rows"]]
    request["columns"] = {role: [r[role] for r in source["rows"]] for role in request["columns"]}
    request["parameterization"] = {
        "adapter": "source-tuner-v1",
        "pollSeconds": source["pollSeconds"],
        "overrides": source["params"],
    }
    if "sqlState" in case["expected"]:
        with pytest.raises(Oa1Error) as failure:
            evaluate(request)
        assert (failure.value.code, failure.value.sqlstate) == (
            "source_execution_error",
            case["expected"]["sqlState"],
        )
    else:
        assert evaluate(request)["aggregate"] == case["expected"]


@pytest.mark.parametrize("case", ADAPTERS, ids=[c["id"] for c in ADAPTERS])
def test_independent_subnormal_adapter_controls(case):
    seconds = float.fromhex("0x0.0000000000001p-1022") * case["secondsUnits"]
    result = parameters({"adapter": "canonical-v1", "values": {"confirmationSeconds": seconds}})
    assert result.confirmation.text == case["renderedLiteral"]


NULL_CONTROLS = json.loads(
    (DRAFT.parent / "null-threshold-controls/_generated/hand.json").read_bytes()
)["cases"]


@pytest.mark.parametrize("case", NULL_CONTROLS, ids=[c["id"] for c in NULL_CONTROLS])
def test_distinct_null_threshold_source_controls(case):
    test_predeclared_source_overflow_scale_controls(case)


DEPTH_CONTROLS = json.loads((DRAFT.parent / "depth-v2-controls/_generated/hand.json").read_bytes())[
    "cases"
]


@pytest.mark.parametrize("case", DEPTH_CONTROLS, ids=[c["id"] for c in DEPTH_CONTROLS])
def test_frozen_json_depth_v2_controls(case):
    path = DRAFT.parent / "depth-v2-controls/_generated" / (case["id"] + ".json")
    raw = path.read_bytes()
    if case["expected"]["accepted"]:
        expected = json.loads((DRAFT / "initial-seven/healthy/expected.json").read_bytes())
        assert evaluate_raw(RULE, raw, admission=ADMITTED) == expected
    else:
        with pytest.raises(Oa1Error) as failure:
            evaluate_raw(RULE, raw, admission=ADMITTED)
        assert failure.value.code == case["expected"]["code"]


@pytest.mark.parametrize("depth", [95, 96, 97])
def test_mixed_container_resource_limit(depth):
    request = healthy()
    value = 0
    for index in range(depth - 3):
        value = {"next": value} if index % 2 else [value]
    request["parameterization"]["overrides"] = {
        "require_operational_gate": value,
        "require_run_proof": 1,
    }
    if depth <= 96:
        expected = json.loads((DRAFT / "initial-seven/healthy/expected.json").read_bytes())
        assert evaluate(request) == expected
    else:
        with pytest.raises(Oa1Error) as failure:
            evaluate(request)
        assert failure.value.code == "strict_json"


@pytest.mark.parametrize("depth,code", [(96, "request_shape"), (97, "strict_json")])
def test_depth_limit_before_root_semantic_shape(depth, code):
    with pytest.raises(Oa1Error) as failure:
        evaluate_raw(RULE, "[" * depth + "0" + "]" * depth, admission=ADMITTED)
    assert failure.value.code == code
