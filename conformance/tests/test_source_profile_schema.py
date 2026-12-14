"""Structural source-profile schema rejection tests, never a numerical rule oracle."""

from copy import deepcopy
import json
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.validate_cards import validator  # noqa: E402
from scripts.source_profiles import validate_profile  # noqa: E402

PROFILE = "openfdd-postgres-16b34032-v1"


@pytest.fixture
def profile_card():
    return yaml.safe_load((ROOT / "rules/openfdd/fc1/card.yaml").read_text())


def test_original_canonical_cards_still_satisfy_unchanged_schema_branch():
    check = validator("rule-card.schema.json", root=ROOT)
    cards = [
        p
        for p in (ROOT / "rules").glob("*/*/card.yaml")
        if any(family in p.parts for family in ("g36.mzvav", "oba"))
    ]
    assert len(cards) == 16
    for path in cards:
        check.validate(yaml.safe_load(path.read_text()))


def test_explicit_source_pipeline_accepts_its_distinct_version(profile_card):
    validator("rule-card.schema.json", root=ROOT).validate(profile_card)


@pytest.mark.parametrize(
    ("field", "value"),
    [("id", "unknown-profile"), ("sourceRuleId", "FC13"), ("pollSecondsParameter", "cadence")],
)
def test_unknown_profile_or_source_alias_cannot_silently_select_a_branch(
    profile_card, field, value
):
    profile_card["pipeline"]["profile"][field] = value
    assert not validator("rule-card.schema.json", root=ROOT).is_valid(profile_card)


@pytest.mark.parametrize(("field", "value"), [("family", "g36.mzvav"), ("specVersion", "0.2.0")])
def test_source_profile_cannot_claim_the_canonical_family_or_prior_version(
    profile_card, field, value
):
    profile_card[field] = value
    assert not validator("rule-card.schema.json", root=ROOT).is_valid(profile_card)


def test_source_pipeline_cannot_mix_canonical_stages(profile_card):
    profile_card["pipeline"]["holdoff"] = {"secondsParameter": "startupDelaySeconds"}
    assert not validator("rule-card.schema.json", root=ROOT).is_valid(profile_card)


def source_expected() -> dict[str, Any]:
    return {
        "profileId": PROFILE,
        "raw": [False],
        "confirmed": [False],
        "summary": {
            "status": "not_assessed",
            "reason": "source_no_run_proof",
            "faultSeconds": 0,
            "coveredSeconds": 0,
            "activeSeconds": 0,
        },
        "sourceSummary": {
            "faultHours": None,
            "coveredHours": "0.0",
            "activeHours": "0.0",
            "faultPercent": None,
        },
    }


def test_nullable_source_numeric_values_keep_exact_decimal_string_scale():
    value = source_expected()
    check = validator("vector-expected.schema.json", root=ROOT)
    check.validate(value)
    value["sourceSummary"]["coveredHours"] = "0.00000000000000000000"
    check.validate(value)
    assert value["sourceSummary"]["coveredHours"] != "0.0"


@pytest.mark.parametrize("value", [0.0, "1e-6", "NaN", "-0.0", "00.0"])
def test_source_summary_never_uses_json_float_or_noncanonical_decimal(value):
    expected = source_expected()
    expected["sourceSummary"]["coveredHours"] = value
    assert not validator("vector-expected.schema.json", root=ROOT).is_valid(expected)


def test_source_case_boolean_flags_are_not_canonical_unknowns():
    value = source_expected()
    value["raw"] = [None]
    assert not validator("vector-expected.schema.json", root=ROOT).is_valid(value)


def test_canonical_expected_branch_stays_closed_to_source_extensions():
    value = source_expected()
    canonical = {key: deepcopy(value[key]) for key in ("raw", "confirmed", "summary")}
    check = validator("vector-expected.schema.json", root=ROOT)
    check.validate(canonical)
    canonical["sourceSummary"] = value["sourceSummary"]
    assert not check.is_valid(canonical)


def test_legacy_expected_files_still_validate_without_conversion():
    check = validator("vector-expected.schema.json", root=ROOT)
    files = [
        p
        for p in (ROOT / "rules").glob("*/*/vectors/*/expected.json")
        if any(family in p.parts for family in ("g36.mzvav", "oba"))
    ]
    assert len(files) == 1005
    for path in files:
        check.validate(json.loads(path.read_text()))


def test_source_binding_registry_preserves_required_wins_without_a_nonnull_gate():
    registry = json.loads(
        (ROOT / "spec/profiles/openfdd-postgres-16b34032-v1/registry.json").read_text()
    )
    rule = next(r for r in registry["rules"] if r["sourceRuleId"] == "FC2")
    assert "supply_fan_command" in rule["sourceDeclaredRequired"]
    assert "supply_fan_command" in rule["sourceDeclaredOptional"]
    assert rule["requiredColumns"].count("supply_fan_command") == 1
    assert "supply_fan_command" not in rule["optionalColumns"]


def test_real_source_card_operand_bindings_are_declared_without_numerical_evaluation(profile_card):
    assert validate_profile(profile_card, ROOT) == []
    profile_card["math"]["symbols"][0]["unit"] = "L/s"
    assert any("wire unit" in message for message in validate_profile(profile_card, ROOT))


def test_profile_cannot_invent_a_column_or_control(profile_card):
    profile_card["roles"]["optional"].pop()
    assert any("column bindings" in message for message in validate_profile(profile_card, ROOT))
    profile_card["parameters"][0]["default"] += 1
    assert any("default mismatch" in message for message in validate_profile(profile_card, ROOT))


def test_source_projection_never_invents_canonical_not_applicable_status():
    value = source_expected()
    value["summary"]["status"] = "not_applicable"
    assert not validator("vector-expected.schema.json", root=ROOT).is_valid(value)


@pytest.mark.parametrize("tail", ["\n", "\r", " ", "\t", "\r\n"])
@pytest.mark.parametrize("field", ["faultHours", "coveredHours", "activeHours", "faultPercent"])
def test_source_summary_decimal_rejects_terminal_whitespace(field, tail):
    value = source_expected()
    value["sourceSummary"][field] = "0.0" + tail
    assert not validator("vector-expected.schema.json", root=ROOT).is_valid(value)


def test_distinct_source_operands_cannot_share_symbol_text(profile_card):
    from scripts.logic_tools import analyse

    symbols = profile_card["math"]["symbols"]
    symbols[1]["symbol"] = symbols[0]["symbol"]
    assert any("Ambiguous source symbol" in error for error in validate_profile(profile_card, ROOT))
    assert any(
        "Ambiguous source symbol" in error for error in analyse(profile_card, root=ROOT)["errors"]
    )


def test_repeated_same_operand_symbol_remains_unambiguous(profile_card):
    from scripts.logic_tools import analyse

    profile_card["math"]["symbols"].append(deepcopy(profile_card["math"]["symbols"][0]))
    assert validate_profile(profile_card, ROOT) == []
    assert analyse(profile_card, root=ROOT)["errors"] == []


def test_procedural_presentation_rejects_source_symbol_collisions(profile_card):
    from scripts.logic_tools import analyse

    profile_card["logic"] = {
        "kind": "procedural",
        "steps": ["Retrospective source algorithm"],
        "cdlReason": "No approved mapping",
    }
    symbols = profile_card["math"]["symbols"]
    symbols[1]["symbol"] = symbols[0]["symbol"]
    assert any(
        "Ambiguous source symbol" in error for error in analyse(profile_card, root=ROOT)["errors"]
    )


def test_nullable_source_ratio_is_labeled_derived_not_a_raw_sensor():
    from scripts.logic_tools import analyse

    card = json.loads((ROOT / "rules/openfdd/fc6/card.yaml").read_text())
    output = analyse(card, root=ROOT)
    assert output["errors"] == []
    labels = [node["label"] for node in output["graph"]["nodes"]]
    assert "derived.currentOutdoorAirFraction [source derived]" in labels
    assert "wire.mixed_air_temperature [source wire]" in labels
