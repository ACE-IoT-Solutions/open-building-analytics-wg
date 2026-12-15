"""Availability and metadata identity precede every caller-owned AIRCx object."""

from copy import deepcopy

import pytest

from open_building_analytics import aircx


class Poison:
    def __deepcopy__(self, memo):
        raise AssertionError("unavailable input must remain untouched")


@pytest.mark.parametrize("condition", sorted(aircx.GROUPS))
def test_unavailable_before_all_caller_objects(condition, monkeypatch):
    monkeypatch.setattr(
        aircx,
        "describe",
        lambda _: {"implementations": {"python": {"status": "not_implemented"}}},
    )
    result = aircx.evaluate_condition(
        condition, Poison(), aircx_binding=Poison(), parameters=Poison()
    )
    assert result == {"error": {"code": "not_implemented", "path": "/conditionId"}}


@pytest.mark.parametrize("condition", ["absent", None, [], {}])
def test_unknown_before_all_caller_objects(condition):
    result = aircx.evaluate_condition(
        condition, Poison(), aircx_binding=Poison(), parameters=Poison()
    )
    assert result == {"error": {"code": "unknown_rule", "path": "/conditionId"}}


def test_native_card_identity_before_binding(monkeypatch):
    condition = next(iter(aircx.GROUPS))
    card = {
        "implementations": {"python": {"status": "implemented"}},
        "pipeline": {"aircx": {"policyId": "wrong"}},
    }
    monkeypatch.setattr(aircx, "describe", lambda _: deepcopy(card))
    result = aircx.evaluate_condition(
        condition, Poison(), aircx_binding=Poison(), parameters=Poison()
    )
    assert result == {"error": {"code": "invalid_card", "path": "/card/pipeline"}}
