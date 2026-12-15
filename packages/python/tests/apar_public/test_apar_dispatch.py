"""Public APAR dispatch/CSV tests against immutable hand oracles and clock facts."""

from copy import deepcopy
import json
from pathlib import Path

import pandas as pd
import pytest

from open_building_analytics import APARError, describe, run
from open_building_analytics.apar.csv_ingress import read_apar_csv

ROOT = Path(__file__).resolve().parents[4]
CASES = sorted((ROOT / "rules/apar").glob("*/vectors/*/case.json"))


def selection(number=4):
    case = json.loads((ROOT / f"rules/apar/r{number:02}/vectors/fault/case.json").read_text())
    return case["aparBinding"], case["params"]


@pytest.mark.parametrize(
    "path", CASES, ids=lambda path: f"{path.parents[2].name}/{path.parent.name}"
)
def test_public_run_immutable_literal_case(path):
    case = json.loads(path.read_text())
    expected = json.loads(path.with_name("expected.json").read_text())
    actual = run(
        f"apar.{path.parents[2].name}",
        read_apar_csv(path.with_name("input.csv")),
        case["params"],
        apar_binding=case["aparBinding"],
    ).as_dict()
    assert set(actual) == {"raw", "confirmed", "summary", "diagnostics", "timeline"}
    for name in ("raw", "confirmed", "summary"):
        assert actual[name] == expected[name]
    assert actual["timeline"]["raw"] == actual["raw"]
    assert actual["timeline"]["confirmed"] == actual["confirmed"]


@pytest.mark.parametrize("number", range(1, 29))
def test_explicit_binding_required_before_frame_or_params(number):
    assert describe(f"apar.r{number:02}")["implementations"]["python"]["status"] == "implemented"
    with pytest.raises(APARError) as caught:
        run(f"apar.r{number:02}", None, {"not-a-parameter": True})
    assert (caught.value.code, caught.value.path) == ("invalid_configuration", "/apar_binding")


@pytest.mark.parametrize("rule_id", ["g36.mzvav.fc01", "openfdd.fc1"])
def test_binding_cannot_enter_other_family(rule_id):
    with pytest.raises(APARError) as caught:
        run(rule_id, None, {"not-a-parameter": True}, apar_binding={})
    assert (caught.value.code, caught.value.path) == ("invalid_configuration", "/apar_binding")


def csv_file(tmp_path, stamps, values, labels=None):
    labels = labels or ["AHU-APAR"] * len(stamps)
    path = tmp_path / "input.csv"
    rows = [
        "timestamp_utc,equipment_id,ahu_occupied_operation_status,apar_operating_mode,heating_valve_position_command"
    ]
    rows.extend(
        f"{time},{label},1,1,{value}"
        for time, label, value in zip(stamps, labels, values, strict=True)
    )
    path.write_text("\n".join(rows) + "\n")
    return path


def test_ascii_numeric_csv_preserves_valid_neighbors_and_textual_identity(tmp_path):
    path = csv_file(
        tmp_path,
        [f"2026-01-01T00:0{n}:00Z" for n in range(4)],
        ["10", "1_000", "١.٢", "12"],
        ["1", "01", "1", "01"],
    )
    frame = read_apar_csv(path)
    assert frame["heating_valve_position_command"].tolist() == [10.0, None, None, 12.0]
    assert frame["equipment_id"].tolist() == ["1", "01", "1", "01"]


@pytest.mark.parametrize("labels", [["AHU-A", "AHU-B"], ["1", "01"], ["1", "2"]])
def test_mixed_hardware_refused_without_numeric_coercion(tmp_path, labels):
    frame = read_apar_csv(
        csv_file(tmp_path, ["2026-01-01T00:00:00Z", "2026-01-01T00:01:00Z"], ["100", "100"], labels)
    )
    binding, params = selection()
    binding = deepcopy(binding)
    binding["equipmentId"] = labels[0]
    with pytest.raises(APARError) as caught:
        run("apar.r04", frame, params, apar_binding=binding)
    assert (caught.value.code, caught.value.path) == ("mixed_equipment", "/columns/equipment_id")


def test_original_ns_link_classification_survives_csv(tmp_path):
    stamps = ["2026-01-01T00:00:00Z", "2026-01-01T00:01:00.0000001Z"]
    frame = read_apar_csv(csv_file(tmp_path, stamps, ["100", "100"]))
    assert frame.index[1].value - frame.index[0].value == 60_000_000_100
    binding, params = selection()
    with pytest.raises(APARError) as caught:
        run("apar.r04", frame, params, apar_binding=binding)
    assert (caught.value.code, caught.value.path) == ("invalid_timestamp", "/rows/1/timestamp")


@pytest.mark.parametrize(
    "stamp",
    [
        "2026-01-01T00:00:00.0000000001Z",
        "2026-01-01T00:00:00.0000000000Z",
        "2026-01-01T00:00:00.١Z",
        "2026-01-01T00:00:00+01:00",
        "2026-02-30T00:00:00Z",
    ],
)
def test_csv_clock_refuses_lossy_or_invalid_tokens_before_pandas(tmp_path, stamp):
    with pytest.raises(APARError) as caught:
        read_apar_csv(csv_file(tmp_path, [stamp], ["100"]))
    assert (caught.value.code, caught.value.path) == ("invalid_timestamp", "/rows/0/timestamp")


def test_raw_binary64_clock_retains_existing_coordinate_contract():
    binding, params = selection()
    frame = pd.DataFrame(
        {
            "ahu_occupied_operation_status": [1, 1],
            "apar_operating_mode": [1, 1],
            "heating_valve_position_command": [100, 100],
        },
        index=[1767225600.0, 1767225660.0000001],
    )
    actual = run("apar.r04", frame, params, apar_binding=binding).as_dict()
    assert actual["timeline"]["timestamps"] == [1767225600.0, 1767225660.0]
    assert actual["summary"]["activeSeconds"] == 60


def test_complete_public_oracle_corpus():
    assert len(CASES) == 351
