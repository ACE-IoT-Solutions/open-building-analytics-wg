"""Regression replay against independently frozen full-rich hand authorities."""

import json
from pathlib import Path

import pytest

from conformance.vpacc import compare, decode_case, rich_expected
from open_building_analytics.vpacc import evaluate_request

ROOT = Path(__file__).resolve().parents[4]
ORIGINAL = sorted((ROOT / "rules/vpacc").glob("*/vectors/*/case.json"))
SUPPLEMENT = ROOT / "docs/evidence/vpacc-rich-supplement/_generated"


@pytest.mark.parametrize("path", ORIGINAL, ids=lambda path: path.parent.name)
def test_original_hand_history(path):
    actual = evaluate_request(decode_case(path))
    assert compare(actual, rich_expected(ROOT, path)) == []


@pytest.mark.parametrize(
    "path", sorted((SUPPLEMENT / "input").glob("*.json")), ids=lambda path: path.stem
)
def test_supplement_hand_history(path):
    request = json.loads(path.read_text())
    actual = evaluate_request(request)
    expected = json.loads((SUPPLEMENT / "expected" / path.name).read_text())
    assert compare(actual, expected) == []


def test_hand_inventory():
    assert len(ORIGINAL) == 73
    assert len(list((SUPPLEMENT / "input").glob("*.json"))) == 12
