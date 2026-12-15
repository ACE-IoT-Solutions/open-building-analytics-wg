"""Run immutable independently authored APAR vectors without public capability claims."""

import csv
import json
from pathlib import Path

import pandas as pd
import pytest

from open_building_analytics.apar import evaluate

ROOT = Path(__file__).resolve().parents[4]
CASES = sorted((ROOT / "rules/apar").glob("*/vectors/*/case.json"))


def load_case(path):
    card = json.loads((path.parents[2] / "card.yaml").read_text())
    case = json.loads(path.read_text())
    with path.with_name("input.csv").open() as stream:
        reader = csv.DictReader(stream)
        columns = reader.fieldnames
        assert columns is not None
        rows = list(reader)
    times = pd.to_datetime([row.pop("timestamp_utc") for row in rows], utc=True)
    for row in rows:
        for name in row:
            if name != "equipment_id":
                row[name] = float(row[name]) if row[name] else None
    frame = pd.DataFrame(
        rows, index=times, columns=pd.Index([c for c in columns if c != "timestamp_utc"])
    )
    expected = json.loads(path.with_name("expected.json").read_text())
    return card, case, frame, expected


@pytest.mark.parametrize("path", CASES, ids=lambda p: f"{p.parents[2].name}/{p.parent.name}")
def test_frozen_literal_vector(path):
    card, case, frame, expected = load_case(path)
    actual = evaluate(card, frame, case["params"], apar_binding=case["aparBinding"])
    for name in ("raw", "confirmed", "summary"):
        assert actual[name] == expected[name], name
    assert set(actual) == {"raw", "confirmed", "summary", "diagnostics", "timeline"}
    assert actual["timeline"]["raw"] == actual["raw"]
    assert actual["timeline"]["confirmed"] == actual["confirmed"]
    assert len(actual["timeline"]["timestamps"]) == len(frame)
    assert all(len(values) == len(frame) for values in actual["diagnostics"].values())


def test_case_count_is_351():
    assert len(CASES) == 351
