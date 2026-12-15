"""Strict original CSV width distinguishes absent cells from explicit missing values."""

from pathlib import Path

import pytest

from open_building_analytics import APARError
from open_building_analytics.apar.csv_ingress import read_apar_csv

ROOT = Path(__file__).resolve().parents[4]
CONTROLS = ROOT / "docs/evidence/apar-native-admission/python-csv-width-overlay/controls"


def test_short_row_refuses_before_datetime_or_native_evaluation():
    with pytest.raises(APARError) as caught:
        read_apar_csv(CONTROLS / "short-row.csv")
    assert (caught.value.code, caught.value.path) == ("invalid_input", "/rows/0")


def test_explicit_trailing_empty_cell_is_valid_unknown_measurement():
    frame = read_apar_csv(CONTROLS / "explicit-null.csv")
    assert frame.columns.tolist() == ["equipment_id", "occupied", "h"]
    assert frame["equipment_id"].tolist() == ["AHU-A"]
    assert frame["occupied"].tolist() == [1.0]
    assert frame["h"].tolist() == [None]
    assert frame.index[0].value == 1767225600000000000


@pytest.mark.parametrize("cell", ["", '""'])
def test_explicit_empty_cell_remains_valid_when_quoted_or_unquoted(tmp_path, cell):
    path = tmp_path / "input.csv"
    path.write_text(
        "timestamp_utc,equipment_id,occupied,h\n2026-01-01T00:00:00Z,AHU-A,1," + cell + "\n"
    )
    assert read_apar_csv(path)["h"].tolist() == [None]


def test_short_row_width_refusal_precedes_bad_clock(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text("timestamp_utc,equipment_id,occupied,h\nnot-a-clock,AHU-A,1\n")
    with pytest.raises(APARError) as caught:
        read_apar_csv(path)
    assert (caught.value.code, caught.value.path) == ("invalid_input", "/rows/0")


def test_extra_cells_still_refuse_before_bad_clock(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text("timestamp_utc,equipment_id,occupied,h\nnot-a-clock,AHU-A,1,,extra\n")
    with pytest.raises(APARError) as caught:
        read_apar_csv(path)
    assert (caught.value.code, caught.value.path) == ("invalid_input", "/rows/0")
