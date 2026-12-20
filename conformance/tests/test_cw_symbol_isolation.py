"""CW teaching symbols must not acquire another procedural family's operands."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

from scripts.cw_primary.symbol_custody import (
    AFTER,
    BEFORE,
    FOREIGN_FIELDS,
    before_symbol_isolation,
    canonical,
    proposed_schema,
)
from scripts.validate_cards import validator

ROOT = Path(__file__).resolve().parents[2]
IDS = ("cw-apr-1", "cw-opt-1", "cw-fan-1")


@pytest.mark.parametrize("name", IDS)
@pytest.mark.parametrize("field", FOREIGN_FIELDS)
def test_every_foreign_operand_is_rejected_without_removing_teaching_symbols(name, field):
    card = json.loads((ROOT / "rules/openfdd" / name / "card.yaml").read_bytes())
    check = validator("rule-card.schema.json", ROOT)
    assert check.is_valid(card)
    assert card["math"]["symbols"]
    card["math"]["symbols"][0][field] = "foreign"
    assert not check.is_valid(card)


def test_only_complete_reviewed_schema_projects_to_exact_prior_document():
    current = json.loads((ROOT / "spec/rule-card.schema.json").read_bytes())
    from scripts.utility_si_schema import before_utility_si_schema
    from scripts.source_sql_schema import before_source_sql_schema
    from scripts.aircx_sql_schema import before_aircx_sql_schema

    current = before_aircx_sql_schema(before_source_sql_schema(before_utility_si_schema(current)))
    assert canonical(current) == AFTER
    before = before_symbol_isolation(current)
    assert canonical(before) == BEFORE
    assert proposed_schema(before) == current
    for field in ("title", "description"):
        changed = deepcopy(current)
        changed[field] = "unreviewed"
        assert before_symbol_isolation(changed) == changed
        with pytest.raises(ValueError):
            proposed_schema(changed)
    changed = deepcopy(current)
    changed["allOf"][0]["then"]["properties"]["math"]["properties"]["symbols"]["items"]["not"][
        "anyOf"
    ].pop()
    assert before_symbol_isolation(changed) == changed
