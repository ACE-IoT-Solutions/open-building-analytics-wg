"""Data-only compatibility tests; no SDK, Source or evaluator imports."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

import pytest

from scripts.terminal_setback.schema_custody import BEFORE, before_terminal_setback_schema

ROOT = Path(__file__).resolve().parents[2]


def current():
    return json.loads((ROOT / "spec/rule-card.schema.json").read_bytes())


def historical():
    path = ROOT / "docs/evidence/zone-comfort-native-20261218/shared-inverse/schema/after.json"
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == BEFORE
    return json.loads(raw)


def test_exact_foreign_inverse():
    assert before_terminal_setback_schema(current()) == historical()


def test_historical_passthrough():
    old = historical()
    assert before_terminal_setback_schema(old) is old


@pytest.mark.parametrize("part", ["owned", "selector", "foreign", "top"])
def test_mutation_rejected(part):
    value = deepcopy(current())
    if part == "owned":
        value["allOf"][0]["then"]["title"] = "changed owned branch"
    elif part == "selector":
        value["allOf"][0]["if"]["properties"]["id"]["const"] = "changed"
    elif part == "foreign":
        value["allOf"][0]["else"]["properties"]["pipeline"]["title"] = "changed foreign"
    else:
        value["title"] = "changed top-level"
    with pytest.raises(ValueError, match="postimage changed"):
        before_terminal_setback_schema(value)


def test_existing_zone_inverse_chain():
    from scripts.zone_comfort.inverse import before_zone_schema

    assert before_zone_schema(current()) == before_zone_schema(historical())
