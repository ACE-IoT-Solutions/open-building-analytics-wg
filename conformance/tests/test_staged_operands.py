"""Presentation/type contracts only: no runtime predicate supplies these oracles."""

import copy
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.logic_tools import analyse  # noqa: E402
from scripts.validate_cards import validate, validator  # noqa: E402


@pytest.fixture
def card():
    value = json.loads((ROOT / "rules/g36.mzvav/fc02/card.yaml").read_text())
    role = "return_air_temperature"
    current = {"role": role, "stage": "current"}
    processed = {"role": role, "stage": "processed"}
    value["logic"]["expression"] = {"op": "gt", "args": [current, processed]}
    value["math"]["symbols"] = [
        {"symbol": "R", "meaning": "Instantaneous return temperature", "unit": "°C", **current},
        {"symbol": r"\bar R", "meaning": "Return mean", "unit": "°C", **processed},
    ]
    value["math"]["latex"] = r"(R > \bar R)"
    value["pipeline"]["inputEligibility"] = {"op": "gte", "args": [processed, {"constant": 6}]}
    return value


def test_current_and_processed_are_distinct_presented_operands(card):
    assert not list(validator("rule-card.schema.json").iter_errors(card))
    result = analyse(card)
    assert result["errors"] == []
    assert result["latexMatches"] is True
    assert result["latex"] == r"(R > \bar R)"
    assert [n["label"] for n in result["graph"]["nodes"]] == [
        "gt",
        "return_air_temperature [current]",
        "return_air_temperature [processed]",
    ]
    assert result["eligibility"]["latex"] == r"(\bar R \ge 6)"
    assert result["eligibility"]["graph"] is not result["graph"]


@pytest.mark.parametrize(
    "mutation,expected",
    [
        ("no-window", "processed role has no declared window"),
        ("undeclared", "undeclared role"),
        ("missing-symbol", "missing qualified symbol"),
        ("ambiguous-symbol", "ambiguous qualified symbol"),
        ("unstaged", "ambiguous unstaged role"),
        ("numeric-eligibility", "inputEligibility: rule predicate must be boolean"),
        ("eligibility-undeclared", "inputEligibility: undeclared role"),
    ],
)
def test_invalid_references_and_eligibility_rejected(card, mutation, expected):
    if mutation == "no-window":
        card["pipeline"]["smoothing"]["windows"] = []
    elif mutation == "undeclared":
        card["logic"]["expression"]["args"][0]["role"] = "nonexistent"
    elif mutation == "missing-symbol":
        card["math"]["symbols"].pop()
    elif mutation == "ambiguous-symbol":
        card["math"]["symbols"].append(copy.deepcopy(card["math"]["symbols"][0]))
    elif mutation == "unstaged":
        del card["logic"]["expression"]["args"][0]["stage"]
    elif mutation == "numeric-eligibility":
        card["pipeline"]["inputEligibility"] = {"constant": 6}
    else:
        card["pipeline"]["inputEligibility"] = {
            "op": "gt",
            "args": [{"role": "absent"}, {"constant": 0}],
        }
    assert any(expected in error for error in analyse(card)["errors"])


@pytest.mark.parametrize(
    "leaf",
    [
        {"role": "return_air_temperature", "stage": "future"},
        {"parameter": "mixedAirError", "stage": "current"},
    ],
)
def test_schema_rejects_unsupported_stage_forms(card, leaf):
    card["logic"]["expression"]["args"][0] = leaf
    assert list(validator("rule-card.schema.json").iter_errors(card))


def test_equal_dimension_division_is_ratio(card):
    current = {"role": "return_air_temperature", "stage": "current"}
    processed = {"role": "return_air_temperature", "stage": "processed"}
    ratio = {"op": "div", "args": [current, processed]}
    # A ratio parameter distinguishes temperature from dimensionless ratio.
    card["logic"]["expression"] = {"op": "gt", "args": [ratio, {"parameter": "coverageFloor"}]}
    assert analyse(card)["errors"] == []


@pytest.mark.parametrize(
    "mutation,expected",
    [
        ("duplicate-text", "ambiguous staged symbol text"),
        ("symbol-no-window", "processed symbol has no declared window"),
    ],
)
def test_full_validator_symbol_bindings(tmp_path, card, mutation, expected):
    shutil.copytree(ROOT / "spec", tmp_path / "spec")
    destination = tmp_path / "rules/g36.mzvav/fc02"
    shutil.copytree(ROOT / "rules/g36.mzvav/fc02", destination)
    if mutation == "duplicate-text":
        card["math"]["symbols"][1]["symbol"] = "R"
    else:
        card["pipeline"]["smoothing"]["windows"] = []
    (destination / "card.yaml").write_text(json.dumps(card))
    _, errors = validate(tmp_path)
    assert any(expected in error for error in errors)


def test_legacy_six_graphs_are_unchanged():
    from conformance.tests.reset_trim_admission_support import IDS, prove_admission
    from conformance.tests.schedule_runtime_admission_support import preceding_cards

    prove_admission(ROOT)
    legacy = 0
    for path in preceding_cards(ROOT, list((ROOT / "rules").glob("*/*/card.yaml"))):
        card = json.loads(path.read_text())
        if card["id"] in IDS:
            assert card["logic"]["kind"] == "procedural" and card["figures"] == []
            continue
        legacy += 1
        authored = json.loads((path.parent / "figures/logic.json").read_text())
        assert analyse(card) == authored, path
    assert legacy == 110


def test_thermal_fraction_uses_current_values_but_separation_uses_means(card):
    def role(name, stage):
        return {"role": name, "stage": stage}

    def op(name, *args):
        return {"op": name, "args": list(args)}

    r = role("return_air_temperature", "current")
    o = role("outdoor_air_temperature_reference", "current")
    m = role("mixed_air_temperature", "current")
    rb = role("return_air_temperature", "processed")
    ob = role("outdoor_air_temperature_reference", "processed")
    minimum = role("active_minimum_outdoor_air_volume_flow_rate_setpoint", "current")
    total = role("air_handling_unit_total_air_volume_flow_rate", "current")
    for leaf in [minimum, total]:
        card["roles"]["required"].append(
            {"name": leaf["role"], "quantityKind": "volumeFlowRate", "unit": "m³/s"}
        )
    bindings = [
        (r, "R"),
        (o, "O"),
        (m, "M"),
        (rb, r"\bar R"),
        (ob, r"\bar O"),
        (minimum, "V_{min}"),
        (total, "V"),
    ]
    card["math"]["symbols"] = [
        {**leaf, "symbol": symbol, "meaning": "Explicit test binding", "unit": "1"}
        for leaf, symbol in bindings
    ]
    hundred = {"constant": 100}
    actual = op("mul", hundred, op("div", op("sub", r, m), op("sub", r, o)))
    target = op("mul", hundred, op("div", minimum, total))
    card["parameters"].append(
        {
            "name": "fractionError",
            "label": "Fraction allowance",
            "description": "Test typing",
            "unit": "%",
            "default": 30,
            "min": 0,
            "max": 100,
            "defaultSource": "oba-original",
        }
    )
    card["logic"]["expression"] = op(
        "gt", op("abs", op("sub", actual, target)), {"parameter": "fractionError"}
    )
    card["pipeline"]["inputEligibility"] = op(
        "and",
        op("gte", op("abs", op("sub", rb, ob)), {"constant": 6}),
        op("not", op("eq", r, o)),
        op("gt", total, {"constant": 0}),
        op("gte", minimum, {"constant": 0}),
    )
    result = analyse(card)
    assert result["errors"] == []
    assert "\\bar" not in result["latex"]
    assert r"\bar R" in result["eligibility"]["latex"]
    assert r"\bar O" in result["eligibility"]["latex"]


@pytest.mark.parametrize("presentation", ["fresh", "stale", "missing"])
def test_eligibility_cannot_silently_disappear_from_presentation(tmp_path, card, presentation):
    shutil.copytree(ROOT / "spec", tmp_path / "spec")
    destination = tmp_path / "rules/g36.mzvav/fc02"
    shutil.copytree(ROOT / "rules/g36.mzvav/fc02", destination)
    if presentation == "fresh":
        (destination / "figures/logic.json").write_text(json.dumps(analyse(card)))
    elif presentation == "missing":
        card["figures"] = [figure for figure in card["figures"] if figure["kind"] != "logic"]
    (destination / "card.yaml").write_text(json.dumps(card))
    _, errors = validate(tmp_path)
    if presentation == "fresh":
        assert errors == []
    elif presentation == "stale":
        assert any("stale staged logic presentation" in error for error in errors)
    else:
        assert any("require a logic presentation figure" in error for error in errors)


def test_staged_eligibility_uses_authored_parameter_symbol_but_graph_keeps_name(card):
    card["pipeline"]["inputEligibility"]["args"][1] = {"parameter": "mixedAirError"}
    card["math"]["symbols"].append(
        {
            "symbol": r"\Delta T_{min}",
            "parameter": "mixedAirError",
            "meaning": "Separation threshold",
            "unit": "K",
        }
    )
    result = analyse(card)
    assert result["errors"] == []
    assert result["eligibility"]["latex"] == r"(\bar R \ge \Delta T_{min})"
    assert result["eligibility"]["graph"]["nodes"][-1]["label"] == "mixedAirError"
    card["math"]["symbols"].pop()
    assert analyse(card)["eligibility"]["latex"] == r"(\bar R \ge mixedAirError)"


def test_fc06_threshold_and_allowance_symbols_match_authored_legend():
    value = json.loads((ROOT / "rules/g36.mzvav/fc06/card.yaml").read_text())
    result = analyse(value)
    assert result["errors"] == []
    assert r"\Delta T_{min}" in result["eligibility"]["latex"]
    assert "minimumTemperatureSeparation" not in result["eligibility"]["latex"]
    assert r"\epsilon_F" in result["latex"]
    assert "outdoorAirFractionError" not in result["latex"]
