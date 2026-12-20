"""Static APAR schema/binding controls; never evaluate an APAR predicate."""

from copy import deepcopy
import json
from pathlib import Path

import pandas as pd
import pytest

from scripts.apar_profiles import validate_apar, validate_case_binding
from scripts.logic_tools import analyse
from scripts.validate_cards import validator

ROOT = Path(__file__).resolve().parents[4]
CARD = json.loads((ROOT / "rules/apar/r24/card.yaml").read_text())
CASE = json.loads((ROOT / "rules/apar/r24/vectors/fault/case.json").read_text())
BINDING_SCHEMA = json.loads((ROOT / "spec/apar-binding.schema.json").read_text())


@pytest.mark.parametrize("field", BINDING_SCHEMA["required"])
def test_every_required_binding_field_rejected(field):
    binding = deepcopy(CASE["aparBinding"])
    del binding[field]
    errors = list(validator("apar-binding.schema.json", ROOT).iter_errors(binding))
    assert any(field in error.message for error in errors)


@pytest.mark.parametrize("key", ["equipmentAliases", "unknown"])
def test_no_alias_or_unknown_binding_fields(key):
    binding = deepcopy(CASE["aparBinding"])
    binding[key] = ["AHU-B"]
    assert not validator("apar-binding.schema.json", ROOT).is_valid(binding)


@pytest.mark.parametrize("value", [None, True, "0.125", -0.01, 0.5])
def test_tolerance_typed_domain(value):
    binding = deepcopy(CASE["aparBinding"])
    binding["tolerances"]["mixing"] = value
    assert not validator("apar-binding.schema.json", ROOT).is_valid(binding)


def test_context_and_assessment_ids_are_distinct():
    binding = deepcopy(CASE["aparBinding"])
    assert validator("apar-binding.schema.json", ROOT).is_valid(binding)
    binding["mode"]["provenance"]["classifierId"] = "oba-apar-table-v1"
    assert not validator("apar-binding.schema.json", ROOT).is_valid(binding)


def test_mismatched_resolved_provenance_rejected():
    case = deepcopy(CASE)
    case["aparBinding"]["mode"]["provenance"]["tolerances"]["mixing"] = 0.02
    assert "Supplied classifier tolerances" in " ".join(validate_case_binding(CARD, case))


def test_supplied_mode_does_not_replace_command_or_endpoint():
    case = deepcopy(CASE)
    del case["aparBinding"]["commands"]["mixingColumn"]
    del case["aparBinding"]["commands"]["minimumMixingCommand"]
    errors = validate_case_binding(CARD, case)
    assert any("command binding" in error for error in errors)
    assert any("endpoint binding" in error for error in errors)


def test_apar_operand_rejected_without_apar_pipeline():
    card = deepcopy(CARD)
    card["pipeline"] = {"runProof": {"statusRole": "apar_operating_mode", "threshold": 0}}
    assert "APAR SQL path requires its exact APAR pipeline" in validate_apar(card, ROOT)


def test_cross_family_reference_rejected():
    card = deepcopy(CARD)
    card["logic"]["expression"]["args"][0] = {"sourceOperand": "d"}
    assert "cross-family" in " ".join(validate_apar(card, ROOT))


def test_registry_controls_identity_roles_and_equation():
    card = deepcopy(CARD)
    card["id"] = "apar.r23"
    card["roles"]["required"].pop()
    card["logic"]["expression"]["op"] = "or"
    errors = " ".join(validate_apar(card, ROOT))
    assert "identity/family" in errors
    assert "required roles" in errors
    assert "expression differs" in errors


def test_apar_schema_is_exclusive_and_versioned():
    card = deepcopy(CARD)
    assert validator("rule-card.schema.json", ROOT).is_valid(card)
    card["specVersion"] = "0.3.0"
    assert not validator("rule-card.schema.json", ROOT).is_valid(card)
    card["specVersion"] = "0.4.0"
    card["pipeline"]["profile"] = {"id": "openfdd-postgres-16b34032-v1"}
    assert not validator("rule-card.schema.json", ROOT).is_valid(card)


@pytest.mark.parametrize("number", range(1, 29))
def test_every_apar_presentation_is_current(number):
    path = ROOT / f"rules/apar/r{number:02}/card.yaml"
    card = json.loads(path.read_text())
    result = analyse(card, ROOT)
    assert not result["errors"]
    assert result["latexMatches"]
    assert json.loads((path.parent / "figures/logic.json").read_text()) == result
    assert not validate_apar(card, ROOT)


@pytest.mark.parametrize("number", [1, 2, 24, 28])
def test_unavailable_apar_refuses_before_canonical_preprocessing(number, monkeypatch):
    from open_building_analytics import run

    from open_building_analytics import engine

    # An absent capability still refuses before bindings, malformed frames or overrides.
    card = deepcopy(engine.describe(f"apar.r{number:02}"))
    card["implementations"]["python"]["status"] = "not_implemented"
    monkeypatch.setattr(engine, "describe", lambda rule_id: card)
    # Both malformed frame and override must be irrelevant to unavailable capability.
    with pytest.raises(NotImplementedError, match="not_implemented"):
        run(f"apar.r{number:02}", pd.DataFrame({"not_a_role": ["invalid"]}), {"bad": True})


def test_json_schema_rejects_nested_cross_family_operands():
    card = deepcopy(CARD)
    card["logic"]["expression"]["args"][0] = {
        "op": "gt",
        "args": [{"role": "sensor_value"}, {"constant": 0}],
    }
    assert not validator("rule-card.schema.json", ROOT).is_valid(card)
    card = json.loads((ROOT / "rules/g36.mzvav/fc07/card.yaml").read_text())
    card["logic"]["expression"]["args"][0] = {"aparOperand": "h"}
    assert not validator("rule-card.schema.json", ROOT).is_valid(card)


def test_constant_mixing_endpoint_is_an_explicit_binding():
    case = deepcopy(CASE)
    case["aparBinding"]["commands"]["minimumMixingCommand"] = {"constant": 0}
    assert not validate_case_binding(CARD, case)
    assert validator("apar-binding.schema.json", ROOT).is_valid(case["aparBinding"])


def test_published_defaults_and_applicable_modes_are_not_silently_reinterpreted():
    card = deepcopy(CARD)
    card["parameters"][0]["default"] = 0.1
    card["applicability"]["operatingStates"] = ["1"]
    errors = " ".join(validate_apar(card, ROOT))
    assert "parameter metadata differs" in errors
    assert "applicable modes differ" in errors


def test_unknown_policy_is_a_presentation_error_not_a_substitute_pipeline():
    card = deepcopy(CARD)
    card["pipeline"]["apar"]["policyId"] = "unknown-policy"
    assert "Unknown APAR assessment policy" in analyse(card, ROOT)["errors"]


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -(10**400), True, "0"])
def test_non_json_finite_endpoint_cannot_enter_via_python_metadata(value):
    case = deepcopy(CASE)
    case["aparBinding"]["commands"]["minimumMixingCommand"] = {"constant": value}
    assert "finite numeric" in " ".join(validate_case_binding(CARD, case))


def test_derived_context_cannot_silently_use_different_predicate_commands():
    case = deepcopy(CASE)
    case["aparBinding"]["mode"] = {
        "kind": "derived",
        "heatingColumn": "heating_valve_position_command",
        "coolingColumn": "another_cooling_command",
        "mixingColumn": "outdoor_air_intake_damper_position_command",
        "minimumMixingCommand": {"column": "effective_minimum_mixing_command_position"},
    }
    assert "classifier/predicate binding mismatch" in " ".join(validate_case_binding(CARD, case))


@pytest.mark.parametrize("number", [1, 2, 24, 28])
def test_sql_unavailable_apar_refuses_before_rows_parameters_or_engine(number):
    from packages.sql.harness.run import evaluate

    card = json.loads((ROOT / f"rules/apar/r{number:02}/card.yaml").read_text())
    with pytest.raises(NotImplementedError, match="not_implemented"):
        evaluate(card, [], {"bad": True}, engine="unsupported-engine")


def test_axon_selection_does_not_turn_catalog_entries_into_claimed_kernels(tmp_path):
    from packages.axon.runner import collect

    paths = list((ROOT / "rules/apar").glob("*/card.yaml"))
    assert len(paths) == 28
    # The current production cards have admitted native kernels. Exercise the
    # unavailable-capability boundary explicitly instead of assuming historical state.
    for path in paths:
        card = json.loads(path.read_bytes())
        card["implementations"]["axon"].update(status="not_implemented", path=None)
        target = tmp_path / path.relative_to(ROOT)
        target.parent.mkdir(parents=True)
        target.write_text(json.dumps(card))
    assert collect(tmp_path, "apar.*") == []


@pytest.mark.parametrize("name", ["S", "ewma.supplyTemperature"])
@pytest.mark.parametrize("nested", [False, True])
def test_canonical_eligibility_cannot_borrow_apar_operands(name, nested):
    card = json.loads((ROOT / "rules/g36.mzvav/fc06/card.yaml").read_text())
    leaf = {"aparOperand": name}
    if nested:
        leaf = {"op": "abs", "args": [leaf]}
    card["pipeline"]["inputEligibility"] = {"op": "gt", "args": [leaf, {"constant": 0}]}
    assert not validator("rule-card.schema.json", ROOT).is_valid(card)
