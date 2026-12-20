"""Synthetic dimensional expressions, not authored FC08 content or numeric evaluation."""

from copy import deepcopy
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts import logic_tools as MODULE  # noqa: E402


def op(name, *args):
    return {"op": name, "args": list(args)}


T = {"role": "temperature"}
P = {"role": "pressure"}
RATIO = {"parameter": "ratioAllowance"}


def analyse(expression):
    # Only fields consumed by type/presentation analysis; no rule/card/source claim.
    card = {
        "roles": {
            "required": [{"name": "temperature", "unit": "K"}, {"name": "pressure", "unit": "Pa"}],
            "optional": [],
        },
        "parameters": [{"name": "ratioAllowance", "unit": "1"}, {"name": "seconds", "unit": "s"}],
        "pipeline": {"smoothing": {"windows": []}},
        "math": {"symbols": [], "latex": ""},
        "logic": {"kind": "expression", "expression": deepcopy(expression)},
    }
    return MODULE.analyse(card)


@pytest.mark.parametrize(
    "expression",
    [
        op("gt", T, op("sqrt", op("add", op("mul", T, T), op("mul", T, T)))),
        op("gt", op("div", op("mul", T, T), T), T),
        op("gt", op("mul", T, P), op("mul", P, T)),
        op("gt", op("div", T, T), RATIO),
        op("gt", op("mul", {"constant": 100}, op("div", T, T)), RATIO),
        op("gt", T, op("sqrt", op("mul", op("sqrt", op("mul", T, T)), T))),
    ],
)
def test_valid_dimensional_composition(expression):
    assert analyse(expression)["errors"] == []


@pytest.mark.parametrize(
    "expression",
    [
        op("gt", op("mul", T, T), T),
        op("gt", op("sqrt", T), T),
        op("gt", op("add", op("mul", T, T), T), T),
        op("gt", op("sqrt", op("add", op("mul", T, T), op("mul", P, P))), T),
        op("gt", op("mul", T, P), T),
        op("gt", op("div", {"constant": 1}, T), T),
    ],
)
def test_incompatible_dimensions_are_rejected(expression):
    assert any("incompatible dimensions" in error for error in analyse(expression)["errors"])


@pytest.mark.parametrize("name", ["mul", "div", "sqrt"])
def test_boolean_numeric_operands_are_rejected(name):
    expression = op(name, {"constant": True}) if name == "sqrt" else op(name, T, {"constant": True})
    assert any(
        "numeric operands required" in error for error in analyse(op("gt", expression, T))["errors"]
    )


def test_temperature_absolute_difference_convention_is_preserved():
    assert MODULE.dimension("degC") == MODULE.dimension("K")
    assert MODULE.dimension("%") == MODULE.dimension("1")


@pytest.mark.parametrize("slug", ["zone-co2-hi", "vav-2", "util-interval"])
@pytest.mark.parametrize(
    "field",
    [
        "sourceOperand",
        "aparOperand",
        "vpaccOperand",
        "aircxOperand",
        "unitaryOperand",
        "economizerOperand",
    ],
)
def test_prose_symbols_cannot_claim_a_foreign_executable_operand(slug, field):
    card = json.loads((ROOT / "rules/openfdd" / slug / "card.yaml").read_bytes())
    assert MODULE.analyse(card)["errors"] == []
    card["math"]["symbols"].append(
        {"symbol": "foreign", "meaning": "Unowned binding", "unit": "1", field: "foreign"}
    )
    assert any(field in error and "explicit" in error for error in MODULE.analyse(card)["errors"])


@pytest.mark.parametrize(
    "path", sorted((ROOT / "rules").rglob("card.yaml")), ids=lambda p: p.parent.name
)
def test_every_existing_analysis_matches_entire_stored_figure(path):
    card = json.loads(path.read_text())
    actual = MODULE.analyse(card)
    assert actual["errors"] == []
    from conformance.tests.reset_trim_admission_support import IDS, prove_admission

    if card["id"] in IDS:
        prove_admission(ROOT)
        assert card["logic"]["kind"] == "procedural" and card["figures"] == []
        return
    if "scheduleRuntime" in card["pipeline"]:
        from scripts.schedule_runtime_metadata import validate_schedule_runtime
        from scripts.schedule_runtime_presentation import presentation

        assert not validate_schedule_runtime(path, ROOT)
        authored = presentation(path.parent, card["id"], {})["figures"]
        assert {figure["id"] for figure in authored} == {"equipment", "logic", "timing"}
        for figure in authored:
            source = (path.parent / f"figures/{figure['id']}.mmd").read_text()
            assert figure["source"] == source and figure["graph"]["nodes"]
            if figure["id"] == "timing":
                assert [node["label"] for node in figure["graph"]["nodes"]] == [
                    line.strip() for line in source.splitlines()[1:] if line.strip()
                ]
        return
    if "minimumOutdoorAir" in card["pipeline"]:
        from scripts.minimum_oa.validate import validate

        assert validate(ROOT)["evaluatorsExecuted"] is False
        assert card["logic"]["kind"] == "procedural"
        assert actual["expressible"] is False and actual["graph"] is None
        figure = path.parent / "figures/source-flow.json"
        import hashlib

        # Original source-flow teaching diagram, not a generated predicate AST.
        assert (
            hashlib.sha256(figure.read_bytes()).hexdigest()
            == "183df352ce4a6951c72f157f5055f769e6434df5e694a8ef0e509e5f0a1c6157"
        )
        return
    if "chilledWaterLowDelta" in card["pipeline"]:
        from scripts.chilled_water.validate import validate

        # The closed authority pins this authored source-flow graph, not an AST.
        assert validate(ROOT)["evaluatorsExecuted"] is False
        assert card["id"] == "openfdd.chw-1" and card["logic"]["kind"] == "procedural"
        assert actual["expressible"] is False and actual["graph"] is None
        return
    if "condenserWaterPrimary" in card["pipeline"]:
        from scripts.cw_primary.validate import validate_card
        from scripts.cw_primary.presentation import presentation

        assert not validate_card(path, ROOT)
        published = presentation(ROOT, path, {})
        assert published["flow"] == json.loads(
            (path.parent / "figures/source-flow.json").read_bytes()
        )
    elif "zoneComfort" in card["pipeline"]:
        from scripts.zone_comfort.validate import validate_card

        assert not validate_card(path, ROOT)
        assert {row["kind"] for row in card["figures"]} == {"equipment", "logic", "timing"}
    elif "terminalSetback" in card["pipeline"]:
        from scripts.terminal_setback.validate import checked_card

        checked_card(path, ROOT)
    elif "utilitySIAggregate" in card["pipeline"]:
        from scripts.utility_si_metadata import validate_card

        assert not validate_card(path, ROOT)
        assert card["figures"] == []
    else:
        figures = [f for f in card["figures"] if f["kind"] == "logic"]
        assert figures
        for figure in figures:
            assert actual == json.loads((path.parent / figure["path"]).read_text())
        return
    # Authored Source teaching diagrams are not generated executable predicate graphs.
    assert card["logic"]["kind"] == "procedural"
    assert actual["expressible"] is False and actual["graph"] is None


@pytest.mark.parametrize(
    "expression",
    [
        op("gt", T, {"constant": 0}),
        op("gt", op("add", T, {"constant": 1}), T),
        op("gt", op("mul", {"constant": 100}, T), T),
        op("gt", op("sqrt", {"constant": 4}), RATIO),
        op("gt", op("mul", {"constant": 2}, {"constant": 3}), RATIO),
        op("heldFor", {"constant": True}, {"parameter": "seconds"}),
        op("gt", op("rollingMean", T, {"parameter": "seconds"}), T),
        op("gt", op("countTransitions", T, {"parameter": "seconds"}), RATIO),
        op("gt", op("startsPerWindow", {"constant": True}, {"parameter": "seconds"}), RATIO),
        op("gt", op("rateOfChange", T), op("div", T, {"parameter": "seconds"})),
        op("gt", op("rateOfChange", RATIO), op("div", {"constant": 1}, {"parameter": "seconds"})),
    ],
)
def test_constant_and_time_operator_compatibility(expression):
    assert analyse(expression)["errors"] == []


@pytest.mark.parametrize(
    "expression, fragment",
    [
        (op("gt", op("sqrt", {"constant": 4}), T), "incompatible dimensions"),
        (op("gt", op("mul", {"constant": 2}, {"constant": 3}), T), "incompatible dimensions"),
        (op("heldFor", {"constant": True}, P), "boolean and duration"),
        (op("gt", op("rollingMean", T, P), T), "window must be seconds"),
        (op("gt", op("rateOfChange", T), T), "incompatible dimensions"),
    ],
)
def test_dimensionless_literals_and_invalid_time_operands(expression, fragment):
    assert any(fragment in error for error in analyse(expression)["errors"])
