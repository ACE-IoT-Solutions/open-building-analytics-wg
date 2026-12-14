"""Typed JSON preservation and explicit CSV conversion; no rule math is evaluated here."""

from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from packages.axon.harness.utilities import csv_inputs, json_literal  # noqa: E402


def test_explicit_null_keys_survive_haystack_transport():
    assert json_literal({"unknown": None}) == '{"unknown": na()}'


def test_typed_text_and_boolean_are_never_coerced_to_numbers():
    assert json_literal(["1", True, False]) == '["1", true, false]'


def test_unrepresentable_numbers_remain_present_unknown_members():
    for number in (10**400, -(10**400), float("inf"), float("nan")):
        assert json_literal({"value": number}) == '{"value": na()}'


def test_csv_lexical_numbers_and_nonfinite_values_are_normalized(tmp_path):
    source = tmp_path / "input.csv"
    source.write_text(
        "timestamp_utc,fan,state\n2026-01-01T00:00:00Z,1,2\n2026-01-01T00:01:00Z,1e999,nonnumeric\n"
    )
    value = csv_inputs(source)
    assert value["columns"] == {"fan": [1.0, None], "state": [2.0, None]}
    assert value["timestamps"] == [1767225600.0, 1767225660.0]


def test_csv_non_utc_timestamp_does_not_enter_numeric_utility_api(tmp_path):
    source = tmp_path / "input.csv"
    source.write_text("timestamp_utc,fan\n2026-01-01T01:00:00+01:00,1\n")
    assert csv_inputs(source)["timestamps"] == [None]


@pytest.mark.parametrize("separator", [".", ","])
def test_csv_fraction_is_preserved_until_float64_conversion(tmp_path, separator):
    source = tmp_path / "input.csv"
    source.write_text('timestamp_utc,fan\n"1970-01-01T00:00:00' + separator + '000000238Z",1\n')
    assert csv_inputs(source)["timestamps"] == [0.000000238]
