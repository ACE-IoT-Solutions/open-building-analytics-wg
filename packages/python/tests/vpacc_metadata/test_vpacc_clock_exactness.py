"""Metadata clock admission must inspect lexical precision before datetime parsing."""

import csv
import json
from pathlib import Path

import pytest

from scripts.vpacc_profiles import fixture_admission

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT / "rules/vpacc/airflow"


@pytest.mark.parametrize(
    "fraction",
    [".0000001", ".0000000001", ",0000001", ".1", ".000001", ".000000000000000000000000001"],
)
def test_nonzero_fraction_is_not_truncated_into_exact_sixty_seconds(fraction):
    assert admission(f"1970-01-01T00:01:00{fraction}Z") == "invalid_timestamp"


@pytest.mark.parametrize(
    "token",
    [
        "1970-01-01T00:01:00Z",
        "1970-01-01T00:01:00.0000000000Z",
        "1970-01-01T00:01:00,0000000000Z",
        "1970-01-01T00:01:00+00:00",
    ],
)
def test_exact_whole_second_spellings_keep_existing_admission(token):
    assert admission(token) is None


def admission(token):
    card = json.loads((BASE / "card.yaml").read_text())
    case = json.loads((BASE / "vectors/sustained-fault/case.json").read_text())
    with (BASE / "vectors/sustained-fault/input.csv").open() as stream:
        reader = csv.DictReader(stream)
        rows, headers = list(reader)[:2], reader.fieldnames
    rows[1]["timestamp_utc"] = token
    return fixture_admission(card, case, headers, rows, ROOT)
