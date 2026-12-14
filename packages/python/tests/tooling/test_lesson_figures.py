"""Authored figures are bounded presentation data, not a diagnostic engine."""

import copy
import json
from pathlib import Path
import sys

import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from scripts.validate_lessons import figure_errors, validate  # noqa: E402

SCHEMA = json.loads((ROOT / "contracts/lesson.schema.json").read_text())


def terminal():
    return json.loads((ROOT / "web/src/data/lessons/terminal-units.json").read_text())


def plant():
    return json.loads((ROOT / "web/src/data/lessons/plants.json").read_text())


def test_current_fourteen_lessons_validate():
    validate(ROOT)


@pytest.mark.parametrize("mutation", ["dangling", "duplicate_id", "duplicate_position", "self"])
def test_bad_flow_references_rejected(mutation):
    figure = plant()["sections"][0]["figure"]
    if mutation == "dangling":
        figure["edges"][0]["toId"] = "absent"
    elif mutation == "duplicate_id":
        figure["nodes"][1]["id"] = figure["nodes"][0]["id"]
    elif mutation == "duplicate_position":
        figure["nodes"][1]["column"] = 0
    else:
        figure["edges"][0]["toId"] = figure["edges"][0]["fromId"]
    assert figure_errors(figure)


@pytest.mark.parametrize("mutation", ["reversed", "outside", "infinite"])
def test_bad_chart_geometry_rejected(mutation):
    figure = terminal()["sections"][0]["figure"]
    chart = figure["chart"]
    if mutation == "reversed":
        chart["lower"] = 1
    elif mutation == "outside":
        chart["points"][0]["value"] = 100
    else:
        chart["points"][0]["value"] = float("inf")
    assert figure_errors(figure)


@pytest.mark.parametrize(
    "kind,required", [("flow", "nodes"), ("flow", "edges"), ("control-chart", "chart")]
)
def test_typed_figure_requires_own_data(kind, required):
    lesson = plant() if kind == "flow" else terminal()
    del lesson["sections"][0]["figure"][required]
    assert list(Draft202012Validator(SCHEMA).iter_errors(lesson))


def test_source_locator_and_native_demo_use_actual_validation_path(tmp_path):
    for relative in ["contracts", "spec", "rules"]:
        (tmp_path / relative).symlink_to(ROOT / relative, target_is_directory=True)
    directory = tmp_path / "web/src/data/lessons"
    directory.mkdir(parents=True)
    lesson = terminal()
    lesson["sections"][0]["sourceRefs"][0]["id"] = "oba-original-not-declared"
    lesson["sections"][1]["demo"]["ruleId"] = "future.terminal.not-implemented"
    (directory / "terminal-units.json").write_text(json.dumps(lesson))
    with pytest.raises(SystemExit) as error:
        validate(tmp_path)
    assert "section source not declared" in str(error.value)
    assert "demo has no native implementation" in str(error.value)


def test_first_five_remain_schema_compatible():
    for name in ["screening", "air-handler", "rule-anatomy", "sensor-error", "g36-system"]:
        lesson = json.loads((ROOT / f"web/src/data/lessons/{name}.json").read_text())
        assert not list(Draft202012Validator(SCHEMA).iter_errors(copy.deepcopy(lesson)))
