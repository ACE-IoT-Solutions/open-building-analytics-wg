"""Typed adapter checks, independent of numerical rule evaluation."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from packages.axon.fantom.transport import zinc_number  # noqa: E402


def test_explicit_ascii_decimal_csv_transport():
    assert zinc_number(".125e2", "Pa") == "12.5Pa"
    assert zinc_number("-3600", "sec") == "-3600.0sec"
    for text in ["", "true", "NaN", "Infinity", "1e999", "0x10", "١", "１", "1_000"]:
        assert zinc_number(text, "") == "N"
    assert zinc_number(True, "") == "N"
    assert zinc_number(10**400, "") == "N"
