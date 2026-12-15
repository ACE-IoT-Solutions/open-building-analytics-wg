"""Unavailable metadata never falls through to canonical numerical preprocessing."""

import json
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
CARDS = sorted((ROOT / "rules/g36.fcu").glob("*/card.yaml")) + sorted(
    (ROOT / "rules/g36.szvav").glob("*/card.yaml")
)


@pytest.mark.parametrize(
    "path", CARDS, ids=lambda path: path.parent.parent.name + "." + path.parent.name
)
def test_python_unavailable_refuses_before_bad_data_and_parameters(path):
    from open_building_analytics import run

    card = json.loads(path.read_text())
    with pytest.raises(NotImplementedError, match="not_implemented"):
        run(card["id"], pd.DataFrame({"bad_clock": ["invalid"]}), {"bad": True})


@pytest.mark.parametrize(
    "path", CARDS, ids=lambda path: path.parent.parent.name + "." + path.parent.name
)
def test_sql_unavailable_refuses_before_engine_connection_and_parameters(path):
    from packages.sql.harness.run import evaluate

    card = json.loads(path.read_text())
    with pytest.raises(NotImplementedError, match="not_implemented"):
        evaluate(card, [], {"bad": True}, engine="unknown", dsn="invalid")
