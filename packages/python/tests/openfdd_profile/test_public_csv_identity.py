"""Reserved Source identity survives CSV parsing before native single-equipment checks."""

import csv
import json
from pathlib import Path

import pytest
from open_building_analytics import run
from open_building_analytics.source_profile import read_source_csv
from open_building_analytics.openfdd_profile import SourceProfileError

ROOT = Path(__file__).resolve().parents[4]
FIXTURE = ROOT / "rules/openfdd/fc1/vectors/fault"


def labeled_csv(path, labels):
    with (FIXTURE / "input.csv").open(newline="") as handle:
        rows = list(csv.reader(handle))
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow([*rows[0], "equipment_id"])
        writer.writerows([*row, labels[index]] for index, row in enumerate(rows[1:]))


@pytest.mark.parametrize("labels", [["AHU-A", "AHU-B", "AHU-A"], ["01", "1", "01"]])
def test_distinct_equipment_labels_reach_native_refusal(tmp_path, labels):
    path = tmp_path / "equipment.csv"
    labeled_csv(path, labels)
    frame = read_source_csv(path)
    assert frame["equipment_id"].tolist() == labels
    with pytest.raises(SourceProfileError) as failure:
        run("openfdd.fc1", frame)
    assert failure.value.code == "invalid_input"
    assert failure.value.path == "/columns/equipment_id"


def test_same_equipment_retains_existing_frozen_assessment(tmp_path):
    path = tmp_path / "equipment.csv"
    labeled_csv(path, ["01"] * 3)
    case = json.loads((FIXTURE / "case.json").read_text())
    params = {**case["params"]}
    if case.get("pollSeconds") is not None:
        params["pollSeconds"] = case["pollSeconds"]
    result = run("openfdd.fc1", read_source_csv(path), params).as_dict()
    expected = json.loads((FIXTURE / "expected.json").read_text())
    assert {key: result[key] for key in expected} == expected
