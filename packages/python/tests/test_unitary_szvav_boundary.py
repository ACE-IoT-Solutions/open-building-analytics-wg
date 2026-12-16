"""Actual production boundary against additive v2 hand authority."""

from copy import deepcopy
from pathlib import Path

import pytest

from conformance.unitary_szvav import IDS, cases, compare
from open_building_analytics.unitary_szvav import public

ROOT = Path(__file__).resolve().parents[3]


def admitted(original):
    def describe(rule_id):
        card = deepcopy(original(rule_id))
        card["implementations"]["python"].update(status="implemented", path=public.IMPLEMENTATION)
        return card
    return describe


def test_real_catalog_refuses_before_payload():
    for rule_id in IDS:
        assert public.evaluate_request(rule_id, object())["error"]["code"] == "not_implemented"


def test_full_native_hand_authority(monkeypatch):
    monkeypatch.setattr(public, "describe", admitted(public.describe))
    records = list(cases(ROOT))
    assert len(records) == 253
    for case in records:
        assert not compare(public.evaluate_request(case["ruleId"], case["request"]),
                           case["expected"]), case["id"]


@pytest.mark.parametrize("value", [True, 2.0, "2", None])
def test_condition_exact_type(monkeypatch, value):
    describe = admitted(public.describe)
    def bad(rule_id):
        card = describe(rule_id)
        card["pipeline"]["unitary"]["condition"] = value
        return card
    monkeypatch.setattr(public, "describe", bad)
    assert public.evaluate_request(IDS[0], object())["error"]["code"] == "invalid_configuration"
