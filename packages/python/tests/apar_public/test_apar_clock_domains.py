"""The Source peer's preauthored mixed-coordinate controls precede this guard."""

import json
from pathlib import Path

import pandas as pd
import pytest

from open_building_analytics import APARError, run

ROOT = Path(__file__).resolve().parents[4]
CASE = json.loads((ROOT / "rules/apar/r04/vectors/fault/case.json").read_text())
CONTROLS = json.loads(
    (
        ROOT
        / "docs/evidence/apar-native-admission/python-clock-domain-overlay/controls/mixed-clock-hand-controls.json"
    ).read_text()
)


def frame(times):
    count = len(times)
    return pd.DataFrame(
        {
            "ahu_occupied_operation_status": [1] * count,
            "apar_operating_mode": [1] * count,
            "heating_valve_position_command": [100] * count,
        },
        index=pd.Index(times, dtype=object),
    )


def evaluate(times):
    return run("apar.r04", frame(times), CASE["params"], apar_binding=CASE["aparBinding"]).as_dict()


@pytest.mark.parametrize("control", CONTROLS, ids=lambda control: control["id"])
def test_independent_source_peer_mixed_clock_controls(control):
    ticks = [int(value) for value in control["exactNanoseconds"]]
    if control["id"] == "datetime-then-raw-f64":
        times = [pd.Timestamp(ticks[0], unit="ns", tz="UTC"), float(ticks[1] // 1_000_000_000)]
    else:
        times = [float(ticks[0] // 1_000_000_000), pd.Timestamp(ticks[1], unit="ns", tz="UTC")]
    with pytest.raises(APARError) as caught:
        evaluate(times)
    assert (caught.value.code, caught.value.path) == ("invalid_timestamp", "/rows/1/timestamp")


@pytest.mark.parametrize(
    "times",
    [
        [0, 60.0],
        [0.0, 60],
        [
            pd.Timestamp("2026-01-01T00:00:00.0000001Z"),
            pd.Timestamp("2026-01-01T00:01:00.0000001Z"),
        ],
    ],
)
def test_homogeneous_coordinate_families_remain_supported(times):
    assert evaluate(times)["summary"]["activeSeconds"] == 60


@pytest.mark.parametrize("first", [None, True, "0", pd.NaT])
def test_invalid_first_row_precedence_is_unchanged(first):
    with pytest.raises(APARError) as caught:
        evaluate([first, pd.Timestamp("2026-01-01T00:01:00Z")])
    assert (caught.value.code, caught.value.path) == ("invalid_timestamp", "/rows/0/timestamp")


def test_first_coordinate_domain_change_uses_original_row_index():
    with pytest.raises(APARError) as caught:
        evaluate([0, 60.0, pd.Timestamp("1970-01-01T00:02:00Z")])
    assert (caught.value.code, caught.value.path) == ("invalid_timestamp", "/rows/2/timestamp")
