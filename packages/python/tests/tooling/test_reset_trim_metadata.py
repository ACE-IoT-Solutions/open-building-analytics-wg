"""Fixed profile identity and independent evidence must survive metadata admission."""

import copy
import json
from pathlib import Path

import pytest

from scripts.reset_trim_metadata import validate_custody, validate_reset_trim
from scripts.validate_cards import validator

ROOT = Path(__file__).resolve().parents[4]


@pytest.mark.parametrize("short", ["reset-1", "trim-1"])
def test_literal_source_admission(short):
    path = ROOT / f"rules/openfdd/{short}/card.yaml"
    card = json.loads(path.read_text())
    assert not list(validator("rule-card.schema.json").iter_errors(card))
    assert validate_reset_trim(path, ROOT) == []
    assert validate_custody(ROOT) == []


@pytest.mark.parametrize(
    "mutation",
    [
        {"profileId": "another-profile", "sourceId": "RESET-1"},
        {"profileId": "openfdd-reset-trim-pg17.12-fixed-v1", "sourceId": "TRIM-1"},
        {
            "profileId": "openfdd-reset-trim-pg17.12-fixed-v1",
            "sourceId": "RESET-1",
            "pollSecondsParameter": "hidden",
        },
    ],
)
def test_identity_cannot_select_generic_or_cross_rule_semantics(mutation):
    card = json.loads((ROOT / "rules/openfdd/reset-1/card.yaml").read_text())
    card["pipeline"] = {"resetTrim": mutation}
    assert list(validator("rule-card.schema.json").iter_errors(card))


def test_native_capability_is_separate_admission():
    card = json.loads((ROOT / "rules/openfdd/reset-1/card.yaml").read_text())
    changed = copy.deepcopy(card)
    changed["implementations"]["python"].update(status="implemented", path="candidate.py")
    assert list(validator("rule-card.schema.json").iter_errors(changed))
    changed = copy.deepcopy(card)
    changed["pipeline"] = {"runProof": {"statusRole": "operating_status", "threshold": 0.05}}
    assert list(validator("rule-card.schema.json").iter_errors(changed))
