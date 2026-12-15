"""Unitary metadata isolation and immutable hand-fact transport controls."""

import copy
import json
import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.unitary_metadata import (  # noqa: E402
    binding_errors,
    clock_error,
    presentation,
    schema_errors,
    validate_shared_clock,
    validate_unitary,
)
from scripts.unitary_projection import check_projection  # noqa: E402


def card(name="g36.szvav/fc06"):
    return json.loads((ROOT / "rules" / name / "card.yaml").read_text())


def test_full_hand_projection_has_no_value_or_shape_drift():
    assert check_projection(ROOT) == []
    assert validate_shared_clock(ROOT) == []


@pytest.mark.parametrize(
    "path",
    sorted((ROOT / "rules").glob("g36.fcu/*/card.yaml"))
    + sorted((ROOT / "rules").glob("g36.szvav/*/card.yaml")),
)
def test_all_draft_cards_and_actual_fixtures_validate(path):
    assert validate_unitary(path, ROOT) == []


@pytest.mark.parametrize(
    "mutate",
    [
        lambda c: c["pipeline"]["unitary"].update(policyId="openfdd-postgres-16b34032-v1"),
        lambda c: c.update(family="openfdd"),
        lambda c: c["logic"].update(expression={"role": "mixed_air_temperature"}),
        lambda c: c["logic"].update(expression={"sourceOperand": "M"}),
        lambda c: c["logic"].update(expression={"aparOperand": "M"}),
        lambda c: c["pipeline"].update(inputEligibility={"unitaryOperand": "Mmean"}),
    ],
)
def test_unitary_branch_rejects_other_namespaces_and_unknown_pipeline_fields(mutate):
    value = card()
    mutate(value)
    assert schema_errors(ROOT, "rule-card.schema.json", value)


@pytest.mark.parametrize(
    "mutate",
    [
        lambda c: c["logic"].update(expression={"unitaryOperand": "Mmean"}),
        lambda c: c["pipeline"].update(inputEligibility={"unitaryOperand": "Mmean"}),
        lambda c: c["math"]["symbols"][0].update(unitaryOperand="Mmean"),
        lambda c: c["parameters"][0].update(default=None, commissioningRequired=True),
    ],
)
def test_old_card_invariants_remain_strict(mutate):
    value = card("g36.mzvav/fc02")
    mutate(value)
    assert schema_errors(ROOT, "rule-card.schema.json", value)


def test_commissioned_reference_allowances_have_no_invented_default():
    value = card("g36.szvav/fc14")
    errors = [p for p in value["parameters"] if p["name"] in {"eCE", "eCL"}]
    assert len(errors) == 2
    assert all(p["default"] is None and p["commissioningRequired"] for p in errors)
    assert schema_errors(ROOT, "rule-card.schema.json", value) == []


def test_units_are_checked_without_numerical_execution():
    value = card("g36.fcu/fc04")
    value["logic"]["expression"]["args"][1] = {"unitaryOperand": "Rmean"}
    assert "unlike units" in " ".join(presentation(value, ROOT)["errors"])


def test_refusal_expected_does_not_allow_manufactured_arrays_or_summary():
    value: dict[str, Any] = {
        "policyId": "oba-g36-fcu-sz-60s-v1",
        "error": {"code": "invalid_configuration"},
    }
    assert schema_errors(ROOT, "unitary-vector-expected.schema.json", value) == []
    value["raw"] = []
    assert schema_errors(ROOT, "unitary-vector-expected.schema.json", value)


def test_static_binding_refusals_and_exact_isolated_deletion():
    path = ROOT / "rules/g36.szvav/fc06/vectors/derived-missing-design-constant/case.json"
    value = json.loads(path.read_text())
    positive = value["bindingControl"]["validBindingBeforeDelete"]
    assert binding_errors(ROOT, positive) == []
    assert binding_errors(ROOT, value["unitaryBinding"])
    edited = copy.deepcopy(positive)
    del edited["totalFlow"]["designCoolingFlow"]
    assert edited == value["unitaryBinding"]


@pytest.mark.parametrize(
    "clocks,invalid",
    [
        (["1970-01-01T00:00:00Z", "1970-01-01T00:02:00Z"], None),
        (["1970-01-01T00:00:00Z", "1970-01-01T00:01:01Z"], 1),
        (["1970-01-01T00:00:00Z", "1970-01-01T00:00:00Z"], 1),
        (["1970-01-01T00:00:00Z", ""], 1),
        (["1970-01-01T00:00:00+0000junkZ"], 0),
    ],
)
def test_exact_supplied_clock_shape(clocks, invalid):
    assert clock_error([{"timestamp_utc": value} for value in clocks]) == invalid


def test_all_57_original_teaching_figures_parse_without_losing_branch_labels():
    from scripts.unitary_figures import teaching_figures

    folders = sorted((ROOT / "rules").glob("g36.fcu/*/figures")) + sorted(
        (ROOT / "rules").glob("g36.szvav/*/figures")
    )
    figures = [figure for folder in folders for figure in teaching_figures(folder)]
    assert len(figures) == 57
    for figure in figures:
        assert figure["graph"]["nodes"]
        if figure["id"] == "applicability":
            labels = {n["label"] for n in figure["graph"]["nodes"]}
            assert {"yes", "no"}.issubset(labels)


@pytest.mark.parametrize(
    "text",
    [
        'flowchart LR\n a["A"] --> b\n',
        'flowchart LR\n a["A"] --> b["B"]\n b --> a\n',
        'flowchart LR\n a["A"] --> b["B"]\n click a "javascript:bad"\n',
    ],
)
def test_bounded_teaching_parser_rejects_undefined_cycles_and_foreign_syntax(text):
    from scripts.unitary_figures import diagram

    with pytest.raises(ValueError):
        diagram(text)


def test_structural_absence_does_not_demand_fabricated_sensor_or_command_columns():
    from scripts.unitary_metadata import bound_columns, definition, structural_unavailable

    value = card("g36.fcu/fc04")
    path = ROOT / "rules/g36.fcu/fc04/vectors/fault/case.json"
    binding = json.loads(path.read_text())["unitaryBinding"]
    rule = definition(value, ROOT)
    assert rule is not None
    binding["coolingInstalled"] = False
    binding["coils"]["cooling"] = {"installed": False}
    assert binding_errors(ROOT, binding) == []
    assert structural_unavailable(rule, binding)
    assert bound_columns(rule, binding) == set()
    binding["coolingInstalled"] = True
    binding["coils"]["cooling"] = {"installed": True, "commandColumn": "C"}
    binding["returnSensorInstalled"] = False
    assert binding_errors(ROOT, binding) == []
    assert structural_unavailable(rule, binding)


def test_missing_design_refusal_preserves_pre_authored_full_positive_current_inputs():
    from scripts.unitary_projection import csv_bytes

    source = (
        ROOT
        / "docs/evidence/unitary-metadata/_generated/peer-corrections/szvav/fc06/vectors/derived-missing-design-constant/case.candidate.json"
    )
    value = json.loads(source.read_text())
    assert len(value["input"]["timestamps"]) == 3
    actual = ROOT / "rules/g36.szvav/fc06/vectors/derived-missing-design-constant/input.csv"
    assert actual.read_bytes() == csv_bytes(value["input"])


def test_fc06_requires_its_selected_method_and_flow_bindings_before_column_lookup():
    from scripts.unitary_metadata import definition

    rule = definition(card(), ROOT)
    path = ROOT / "rules/g36.szvav/fc06/vectors/fault/case.json"
    binding = json.loads(path.read_text())["unitaryBinding"]
    for key in ("method", "totalFlow", "activeMinimumDemand"):
        del binding[key]
    errors = binding_errors(ROOT, binding, rule)
    assert any("explicit thermalRatio" in error for error in errors)
    assert any("explicit total-flow" in error for error in errors)


def test_binding_family_must_match_the_owned_card_family():
    from scripts.unitary_metadata import definition

    rule = definition(card("g36.fcu/fc02"), ROOT)
    path = ROOT / "rules/g36.szvav/fc07/vectors/fault/case.json"
    binding = json.loads(path.read_text())["unitaryBinding"]
    assert any("Binding family differs" in error for error in binding_errors(ROOT, binding, rule))


@pytest.mark.parametrize("value", [float("inf"), float("nan"), 10**400])
def test_static_design_flow_must_be_representable_finite_binary64(value):
    path = ROOT / "rules/g36.szvav/fc06/vectors/derived-missing-design-constant/case.json"
    binding = json.loads(path.read_text())["bindingControl"]["validBindingBeforeDelete"]
    binding["totalFlow"]["designCoolingFlow"]["constant"] = value
    assert any("finite binary64" in error for error in binding_errors(ROOT, binding))


def test_fc06_uses_explicit_unassessed_eligibility_not_boolean_and():
    value = card()
    assert value["logic"]["expression"]["op"] == "assessWhen"
    result = presentation(value, ROOT)
    assert result["errors"] == []
    assert r"\mathrm{unknown}" in result["latex"]
    assert any("Otherwise unassessed" in node["label"] for node in result["graph"]["nodes"])
    canonical = card("g36.mzvav/fc06")
    canonical["logic"]["expression"]["op"] = "assessWhen"
    assert schema_errors(ROOT, "rule-card.schema.json", canonical)


def test_malformed_case_reports_schema_error_before_binding_access(tmp_path):
    directory = tmp_path / "vectors/fault"
    directory.mkdir(parents=True)
    value = card("g36.fcu/fc02")
    (tmp_path / "card.yaml").write_text(json.dumps(value))
    original = ROOT / "rules/g36.fcu/fc02/vectors/fault"
    case = json.loads((original / "case.json").read_text())
    del case["unitaryBinding"]
    (directory / "case.json").write_text(json.dumps(case))
    (directory / "expected.json").write_bytes((original / "expected.json").read_bytes())
    (directory / "input.csv").write_bytes((original / "input.csv").read_bytes())
    errors = validate_unitary(tmp_path / "card.yaml", ROOT)
    assert any("unitaryBinding" in error and "required" in error for error in errors)
