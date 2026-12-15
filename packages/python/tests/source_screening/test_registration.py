"""Source6 capability schema isolation, without evaluating fault predicates."""

from copy import deepcopy
import json
from pathlib import Path

import pytest
from scripts.validate_cards import validator

ROOT = Path(__file__).resolve().parents[4]
CARD = json.loads((ROOT / "rules/openfdd/ahu-ducthi/card.yaml").read_text())
PATHS = {
    "python": "packages/python/src/open_building_analytics/source_screening/public.py",
    "rust": "packages/rust/crates/oba-rules/src/screening_profile.rs",
}


@pytest.mark.parametrize("target", PATHS)
@pytest.mark.parametrize("status", ["not_implemented", "implemented", "verified"])
def test_only_declared_native_paths_or_null_unavailable(target, status):
    card = deepcopy(CARD)
    card["implementations"][target].update(
        status=status, path=None if status == "not_implemented" else PATHS[target]
    )
    assert validator("rule-card.schema.json", ROOT).is_valid(card)
    card["implementations"][target]["path"] = "another/family.py"
    assert not validator("rule-card.schema.json", ROOT).is_valid(card)


@pytest.mark.parametrize("target", ["sql", "r", "axon", "cdl"])
def test_other_four_targets_remain_unavailable(target):
    card = deepcopy(CARD)
    card["implementations"][target].update(status="implemented", path=PATHS["rust"])
    assert not validator("rule-card.schema.json", ROOT).is_valid(card)


def test_all_old_schema_branches_exact_from_pre_registration_snapshot():
    before = json.loads(
        (
            ROOT
            / "docs/evidence/source-screening-native-admission/registration/before-rule-card.schema.json"
        ).read_text()
    )
    after = json.loads((ROOT / "spec/rule-card.schema.json").read_text())
    # Project only C6's additive namespace; preserve the complete older schema below it.
    outer = after["allOf"][0]
    assert outer["if"] == {"properties": {"pipeline": {"required": ["aircx"]}}}
    assert after["properties"]["pipeline"]["oneOf"][-1]["required"] == ["aircx"]
    after["properties"]["outputs"] = outer["else"]["properties"]["outputs"]
    after["allOf"] = outer["else"]["allOf"]
    after["properties"]["pipeline"]["oneOf"].pop()
    assert after["properties"]["math"]["properties"]["symbols"]["items"]["properties"].pop(
        "aircxOperand"
    ) == {"type": "string", "minLength": 1}
    assert before["allOf"][:-1] == after["allOf"][:-1]
    # Only the last independently namespaced profile's two implementation guards change.
    after["allOf"][-1]["then"]["properties"]["implementations"] = before["allOf"][-1]["then"][
        "properties"
    ]["implementations"]
    assert after == before
