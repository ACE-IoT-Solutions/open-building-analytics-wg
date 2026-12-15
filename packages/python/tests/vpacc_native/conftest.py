"""Explicit card sandbox: evaluator tests do not grant public availability."""

from copy import deepcopy

import pytest

from open_building_analytics import cards
from open_building_analytics.vpacc import public


@pytest.fixture(autouse=True)
def admitted_card_copy(monkeypatch):
    def describe(rule_id):
        card = deepcopy(cards.describe(rule_id))
        card["implementations"]["python"]["status"] = "implemented"
        return card

    monkeypatch.setattr(public, "describe", describe)
