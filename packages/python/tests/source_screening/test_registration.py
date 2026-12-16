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


def test_old_schema_branches_exact_after_proven_vpacc_admission_guard():
    before = json.loads(
        (
            ROOT
            / "docs/evidence/source-screening-native-admission/registration/before-rule-card.schema.json"
        ).read_text()
    )
    after = json.loads((ROOT / "spec/rule-card.schema.json").read_text())
    from conformance.tests.reset_trim_admission_support import (
        historical_schema as before_reset_trim,
    )
    from conformance.tests.vpacc_admission_support import historical_schema

    # Prove the complete RESET/TRIM extension and pinned precursor before projecting it.
    after = historical_schema(before_reset_trim(after))
    # Project exactly the economizer additions first; no older branch may disappear.
    pipelines = after["properties"]["pipeline"]["oneOf"]
    assert pipelines[-1] == {
        "type": "object",
        "properties": {
            "economizerScreening": {
                "type": "object",
                "properties": {
                    "profileId": {"const": "openfdd-economizer-postgres-16b34032-v1"},
                    "sourceId": {"enum": [f"ECON-{i}" for i in range(1, 7)]},
                    "pollSecondsParameter": {"const": "pollSeconds"},
                },
                "required": ["profileId", "sourceId", "pollSecondsParameter"],
                "additionalProperties": False,
            }
        },
        "required": ["economizerScreening"],
        "additionalProperties": False,
    }
    pipelines.pop()
    symbol_properties = after["properties"]["math"]["properties"]["symbols"]["items"]["properties"]
    assert symbol_properties.pop("economizerOperand") == {
        "enum": [
            "row-predicate",
            "effective-weather-dry-bulb",
            "effective-weather-dew-point",
            "estimated-outdoor-air-percent",
            "minimum-outdoor-air-threshold",
            "heating-command-coalesced",
        ]
    }
    economizer = after["allOf"].pop()
    assert economizer["if"] == {"properties": {"pipeline": {"required": ["economizerScreening"]}}}
    assert economizer["else"] == {
        "properties": {
            "math": {
                "properties": {"symbols": {"items": {"not": {"required": ["economizerOperand"]}}}}
            }
        }
    }
    added = economizer["then"]["properties"]
    assert set(added) == {
        "id",
        "family",
        "specVersion",
        "status",
        "logic",
        "math",
        "implementations",
    }
    assert added["id"] == {"enum": [f"openfdd.econ-{i}" for i in range(1, 7)]}
    assert added["family"] == {"const": "openfdd"}
    assert added["specVersion"] == {"const": "0.4.0"}
    assert added["status"] == {"const": "draft"}
    assert added["logic"] == {"properties": {"kind": {"const": "procedural"}}}
    assert set(added["math"]) == {"properties"}
    assert set(added["math"]["properties"]) == {"symbols"}
    assert added["math"]["properties"]["symbols"]["minItems"] == 1
    assert set(added["implementations"]["properties"]) == {
        "python",
        "rust",
        "sql",
        "r",
        "axon",
        "cdl",
    }
    # Now project only C6's additive namespace, preserving the complete older schema.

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
