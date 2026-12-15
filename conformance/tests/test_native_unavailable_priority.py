"""Unavailable Python cards reject family-specific keywords before inspecting inputs."""

import json
from pathlib import Path

import pandas as pd
import pytest

from open_building_analytics import run

ROOT = Path(__file__).resolve().parents[2]
UNAVAILABLE_IDS = [
    card["id"]
    for path in sorted((ROOT / "rules").glob("*/*/card.yaml"))
    if (card := json.loads(path.read_text()))["implementations"]["python"]["status"]
    == "not_implemented"
]


@pytest.mark.parametrize("rule_id", UNAVAILABLE_IDS)
@pytest.mark.parametrize("binding", [{}, True], ids=["foreign-object", "foreign-boolean"])
def test_unavailable_precedes_foreign_binding_and_bad_frame(rule_id, binding):
    with pytest.raises(NotImplementedError, match=f"no native Python kernel for {rule_id}"):
        run(rule_id, pd.DataFrame({"bad_clock": ["invalid"]}), {"bad": True}, apar_binding=binding)
