"""Transport rejection checks; no predicates, window math or goldens are computed here."""

from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from packages.axon.harness.run import input_rows, parameters, run  # noqa: E402

CARD = {"roles": {"required": [{"name": "value", "unit": "1"}]}}
PARAM_CARD = {
    "parameters": [{"name": "windowSeconds", "unit": "s", "min": 0, "max": 3600, "default": 300}]
}


@pytest.mark.parametrize(
    "timestamp",
    [
        "2026-01-01T00:00:00.0001Z",
        "2026-01-01T00:00:00.0000001Z",
        "2026-01-01T00:00:00.000000001Z",
        "2026-01-01T00:00:00,000000001Z",
        "2026-01-01T00:00:00-05:00",
    ],
)
def test_unsupported_timestamp_is_rejected_without_truncation(tmp_path, timestamp):
    path = tmp_path / "input.csv"
    path.write_text('timestamp_utc,value\n"' + timestamp + '",1\n')
    with pytest.raises(ValueError):
        input_rows(path, CARD)


@pytest.mark.parametrize("tail", ["000", "000000"])
@pytest.mark.parametrize("separator", [".", ","])
def test_extra_zero_precision_is_exactly_millisecond_aligned(tmp_path, tail, separator):
    path = tmp_path / "input.csv"
    path.write_text(
        'timestamp_utc,value\n"1970-01-01T00:00:00' + separator + "001" + tail + 'Z",1\n'
    )
    assert 'fromJavaMillis(1, "UTC")' in input_rows(path, CARD)


@pytest.mark.parametrize(
    "times",
    [
        ["2026-01-01T00:00:00Z", "2026-01-01T00:00:00Z"],
        ["2026-01-01T00:01:00Z", "2026-01-01T00:00:00Z"],
    ],
)
def test_chronology_is_never_sorted_or_deduplicated(tmp_path, times):
    path = tmp_path / "input.csv"
    path.write_text("timestamp_utc,value\n" + "\n".join(t + ",1" for t in times) + "\n")
    with pytest.raises(ValueError, match="strictly increase"):
        input_rows(path, CARD)


@pytest.mark.parametrize(
    "value", [None, True, -1, 3601, 10**400, -(10**400), float("nan"), float("inf")]
)
def test_invalid_parameter_ingress(value):
    with pytest.raises(ValueError):
        parameters(PARAM_CARD, {"windowSeconds": value})


def test_unknown_parameter_is_not_ignored():
    with pytest.raises(ValueError, match="unknown parameter"):
        parameters(PARAM_CARD, {"other": 1})


def test_empty_rule_selection_cannot_return_green(tmp_path):
    (tmp_path / "result.json").write_text("stale success")
    with pytest.raises(ValueError, match="No implemented"):
        run("no.such.rule", tmp_path / "result.json", tmp_path)
    assert not (tmp_path / "result.json").exists()


def test_overflowing_sensor_exponent_is_missing(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text("timestamp_utc,value\n2026-01-01T00:00:00Z,1e999\n")
    assert '"value": null' in input_rows(path, CARD)


def test_nonnumeric_csv_role_is_missing(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text("timestamp_utc,value\n2026-01-01T00:00:00Z,nonnumeric\n")
    assert '"value": null' in input_rows(path, CARD)


@pytest.mark.parametrize(
    "text,message",
    [
        ("value\n1\n", "missing required timestamp"),
        ("timestamp_utc,value,value\n2026-01-01T00:00:00Z,1,2\n", "duplicate CSV"),
        ("timestamp_utc,value\n2026-01-01T00:00:00Z\n", "row shape"),
    ],
)
def test_csv_shape_errors_are_explicit(tmp_path, text, message):
    path = tmp_path / "input.csv"
    path.write_text(text)
    with pytest.raises(ValueError, match=message):
        input_rows(path, CARD)
