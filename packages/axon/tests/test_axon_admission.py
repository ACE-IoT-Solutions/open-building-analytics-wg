"""Capability selection and report boundaries; no numerical oracle is generated here."""

import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from packages.axon.runner import collect  # noqa: E402


def card(root, rule, status):
    path = root / "rules" / rule / "card.yaml"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"id": rule, "implementations": {"axon": {"status": status}}}))
    case = path.parent / "vectors/one/case.json"
    case.parent.mkdir(parents=True)
    case.write_text('{"id":"one"}')


def test_not_implemented_capability_is_absent(tmp_path):
    card(tmp_path, "g36.mzvav.fc01", "not_implemented")
    assert collect(tmp_path, "*") == []


def test_unknown_implemented_claim_is_retained_for_red_rows(tmp_path):
    card(tmp_path, "unknown.claimed", "implemented")
    assert collect(tmp_path, "*") == [("unknown.claimed", ["one"])]


def test_selector_matching_no_card_is_not_an_empty_green_report(tmp_path):
    card(tmp_path, "g36.mzvav.fc01", "implemented")
    with pytest.raises(ValueError, match="not_implemented"):
        collect(tmp_path, "no.such.rule")


def test_duplicate_card_ids_reject_even_when_both_are_absent(tmp_path):
    card(tmp_path, "g36.mzvav.fc01", "not_implemented")
    other = tmp_path / "rules/other/card.yaml"
    other.parent.mkdir(parents=True)
    other.write_text(
        json.dumps(
            {"id": "g36.mzvav.fc01", "implementations": {"axon": {"status": "not_implemented"}}}
        )
    )
    with pytest.raises(ValueError, match="Duplicate selected card"):
        collect(tmp_path, "*")


def test_duplicate_case_ids_reject_before_native_execution(tmp_path):
    card(tmp_path, "g36.mzvav.fc01", "implemented")
    other = tmp_path / "rules/g36.mzvav.fc01/vectors/two/case.json"
    other.parent.mkdir(parents=True)
    other.write_text('{"id":"one"}')
    with pytest.raises(ValueError, match="Duplicate case ids"):
        collect(tmp_path, "*")
