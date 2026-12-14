"""Pre-fix Root hand witnesses: ASCII CSV numbers and UTC fractions only."""

import json
from pathlib import Path
import pytest
from packages.cdl.transport import csv_frames, finite, InputError

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / "docs/evidence/cdl-admission-guards"
CARD = {"roles": {"required": [{"name": "fan"}, {"name": "temperature"}]}}


def test_original_four_row_numeric_witness():
    expected = json.loads((EVIDENCE / "ascii-hand/expected.json").read_text())
    frames = csv_frames(EVIDENCE / "ascii-hand/input.csv", CARD)
    assert [row["roles"]["temperature"] for row in frames] == expected["parsedTemperature"]


def test_original_unicode_clock_fraction_witness():
    with pytest.raises(InputError) as error:
        csv_frames(EVIDENCE / "root-hand/unicode-clock.csv", CARD)
    assert error.value.record["code"] == "invalid_timestamp"


@pytest.mark.parametrize("value", ["10", "1_000", "١.٢", True, False])
def test_typed_finite_does_not_parse_text_or_boolean(value):
    assert finite(value) is None
