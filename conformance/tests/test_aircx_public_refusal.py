"""Unavailable C6 metadata refuses before any canonical input or connection work."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CARDS = sorted((ROOT / "rules/aircx").glob("*/card.yaml"))
assert len(CARDS) == 17


@pytest.mark.parametrize("path", CARDS, ids=lambda path: path.parent.name)
def test_sql_declared_unavailable_precedes_engine_connection(path):
    from packages.sql.harness.run import evaluate

    card = json.loads(path.read_text())
    with pytest.raises(NotImplementedError, match="not_implemented"):
        evaluate(card, [], {"bad": True}, engine="unknown", dsn="invalid")


@pytest.mark.parametrize("path", CARDS, ids=lambda path: path.parent.name)
def test_cdl_candidate_cannot_turn_completed_metadata_into_an_execution_contract(path):
    from packages.cdl.generator.run import bind, collect
    from packages.cdl.transport import InputError

    card = json.loads(path.read_text())
    assert collect(ROOT, card["id"], candidate=True) == []
    with pytest.raises(InputError) as refused:
        bind(card, "bad-clock", [{"timestamp": "invalid"}], {"bad": True})
    assert refused.value.record["code"] == "not_implemented"
    claimed = deepcopy(card)
    claimed["implementations"]["cdl"].update(status="implemented", expressible=True)
    with pytest.raises(InputError):
        bind(claimed, "bad-clock", [], {})
