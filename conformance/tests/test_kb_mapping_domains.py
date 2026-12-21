"""Domain fragments and non-point configuration preserve explicit mapping boundaries."""

from copy import deepcopy
import json
from pathlib import Path

from jsonschema import ValidationError
import pytest
from rdflib.namespace import OWL, RDF

from scripts.kb.brick_extension import compile_extension, read_typed
from scripts.kb.role_audit import load_brick
from scripts.kb.role_map import read_mapping, validate_map

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def sources():
    brick = load_brick(ROOT / "spec/ontologies/brick-1.5.0.ttl", ROOT / "spec/ontologies/lock.json")
    extension = read_typed(ROOT, "brick-extensions.yaml", "brick-extensions.schema.json")
    return brick, extension, read_mapping(ROOT)


def setup_domain(root, mapping):
    directory = root / "spec/ontology/role-maps"
    directory.mkdir(parents=True)
    schemas = root / "spec/schemas"
    schemas.mkdir()
    (schemas / "role-map.schema.json").write_bytes(
        (ROOT / "spec/schemas/role-map.schema.json").read_bytes()
    )
    index = {
        **mapping,
        "mappings": mapping["mappings"][:1],
        "mappingFiles": ["role-maps/apar.yaml"],
    }
    path = root / "spec/ontology/role-map.yaml"
    path.write_text(json.dumps(index))
    fragment = directory / "apar.yaml"
    fragment.write_text(json.dumps({"mappings": mapping["mappings"][1:]}))
    return index, path, fragment


def test_domain_files_join_once_and_cover_the_complete_apar_input_set(sources, tmp_path):
    _, _, mapping = sources
    setup_domain(tmp_path, mapping)
    assert read_mapping(tmp_path)["mappings"] == mapping["mappings"]
    names = {row["currentName"] for row in mapping["mappings"]}
    cards = list((ROOT / "rules/apar").glob("*/card.yaml"))
    assert len(cards) == 28
    for path in cards:
        card = json.loads(path.read_text())
        assert {
            row["name"] for kind in ("required", "optional") for row in card["roles"][kind]
        } <= names


@pytest.mark.parametrize("name", ["../escape.yaml", "/tmp/escape.yaml", "role-maps/../escape.yaml"])
def test_fragment_paths_cannot_escape_the_declared_domain_directory(sources, tmp_path, name):
    _, _, mapping = sources
    index, path, _ = setup_domain(tmp_path, mapping)
    index["mappingFiles"] = [name]
    path.write_text(json.dumps(index))
    with pytest.raises(ValidationError):
        read_mapping(tmp_path)


def test_duplicate_fragment_references_and_review_promotion_are_rejected(sources, tmp_path):
    _, _, mapping = sources
    index, path, fragment = setup_domain(tmp_path, mapping)
    index["mappingFiles"] *= 2
    path.write_text(json.dumps(index))
    with pytest.raises(ValidationError):
        read_mapping(tmp_path)
    index["mappingFiles"] = index["mappingFiles"][:1]
    path.write_text(json.dumps(index))
    fragment.write_text(
        json.dumps({"mappings": mapping["mappings"][1:], "reviewState": "reviewed"})
    )
    with pytest.raises(ValidationError):
        read_mapping(tmp_path)


def test_fragment_aliases_are_rejected(sources, tmp_path):
    _, _, mapping = sources
    _, _, fragment = setup_domain(tmp_path, mapping)
    real = fragment.with_name("saved.yaml")
    fragment.rename(real)
    fragment.symlink_to(real)
    with pytest.raises(ValueError, match="aliases"):
        read_mapping(tmp_path)


def test_configuration_is_a_declared_property_with_source_units_not_a_point(sources):
    brick, extension, mapping = sources
    graph = compile_extension(extension, brick)
    assert len(set(graph.subjects(RDF.type, OWL.DatatypeProperty))) == 5
    changed = deepcopy(extension)
    changed["entityProperties"][0]["unit"] = "http://qudt.org/vocab/unit/UNITLESS"
    result = validate_map(ROOT, mapping, brick + compile_extension(changed, brick))
    assert any("property unit differs" in error for error in result["errors"])
    changed = deepcopy(mapping)
    row = next(row for row in changed["mappings"] if "configuration" in row)
    row["configuration"]["property"] = "oawg:unknown_property"
    assert any(
        "unknown configuration" in e for e in validate_map(ROOT, changed, brick + graph)["errors"]
    )


def test_configuration_property_cannot_have_a_sensor_as_its_equipment_domain(sources):
    brick, extension, _ = sources
    changed = deepcopy(extension)
    changed["entityProperties"][0]["domain"] = "brick:Sensor"
    with pytest.raises(ValueError, match="non-equipment property domain"):
        compile_extension(changed, brick)


def test_terminal_points_follow_the_nondeprecated_served_zone(sources):
    brick, extension, mapping = sources
    graph = brick + compile_extension(extension, brick)
    assert validate_map(ROOT, mapping, graph)["errors"] == []
    changed = deepcopy(mapping)
    row = next(row for row in changed["mappings"] if row["currentName"] == "zone_air_temperature")
    assert row["equipmentPath"] == [{"relation": "brick:feeds", "class": "rec:HVACZone"}]
    row["equipmentPath"][0]["class"] = "brick:HVAC_Zone"
    assert any("deprecated" in e for e in validate_map(ROOT, changed, graph)["errors"])
    row["equipmentPath"][0]["class"] = "brick:Sensor"
    assert any("non-equipment" in e for e in validate_map(ROOT, changed, graph)["errors"])


def test_overlapping_domain_rows_cannot_overwrite_a_role(sources):
    brick, extension, mapping = sources
    changed = deepcopy(mapping)
    changed["mappings"].append(deepcopy(changed["mappings"][0]))
    result = validate_map(ROOT, changed, brick + compile_extension(extension, brick))
    assert any("duplicate current role" in error for error in result["errors"])


def test_all_three_published_family_drafts_and_generated_coverage_are_complete(sources):
    from scripts.kb.mapping_review import render_coverage

    _, _, mapping = sources
    names = {row["currentName"] for row in mapping["mappings"]}
    for family, count in (("g36.mzvav", 15), ("apar", 28), ("vpacc", 3)):
        cards = list((ROOT / "rules" / family).glob("*/card.yaml"))
        assert len(cards) == count
        for path in cards:
            card = json.loads(path.read_text())
            assert {
                row["name"] for kind in ("required", "optional") for row in card["roles"][kind]
            } <= names
    assert render_coverage(ROOT, mapping) == (ROOT / "docs/kb/mapping-coverage.md").read_text()


@pytest.mark.parametrize("kind", ["supplied-observation", "observation-collection"])
def test_nonpoint_observations_require_binding_and_cannot_claim_a_point(sources, kind):
    from jsonschema import validate

    _, _, mapping = sources
    schema = json.loads((ROOT / "spec/schemas/role-map.schema.json").read_text())
    for mutation in ("point", "implicit", "missing-source"):
        changed = deepcopy(mapping)
        row = next(row for row in changed["mappings"] if row["inputKind"] == kind)
        if mutation == "point":
            row["pointClass"] = "brick:Outside_Air_Temperature_Sensor"
        elif mutation == "implicit":
            row["observation"]["requiresExplicitBinding"] = False
        else:
            del row["observation"]["source"]
        with pytest.raises(ValidationError):
            validate(changed, schema)


def test_cohort_membership_cannot_be_optional_and_missing_contract_is_rejected(sources):
    from jsonschema import validate

    brick, extension, mapping = sources
    changed = deepcopy(mapping)
    row = next(row for row in changed["mappings"] if row["inputKind"] == "observation-collection")
    row["observation"]["completeMembershipRequired"] = False
    schema = json.loads((ROOT / "spec/schemas/role-map.schema.json").read_text())
    with pytest.raises(ValidationError):
        validate(changed, schema)
    row["observation"]["completeMembershipRequired"] = True
    row["observation"]["source"] = "spec/nonexistent-observation-contract.json"
    result = validate_map(ROOT, changed, brick + compile_extension(extension, brick))
    assert any("missing observation contract" in error for error in result["errors"])


def test_unitary_families_have_complete_input_proposals(sources):
    _, _, mapping = sources
    names = {row["currentName"] for row in mapping["mappings"]}
    for family, count in (("g36.fcu", 5), ("g36.szvav", 14)):
        cards = list((ROOT / "rules" / family).glob("*/card.yaml"))
        assert len(cards) == count
        for path in cards:
            card = json.loads(path.read_text())
            assert {
                row["name"] for kind in ("required", "optional") for row in card["roles"][kind]
            } <= names


def test_status_extensions_do_not_acquire_a_fabricated_physical_quantity(sources):
    brick, extension, _ = sources
    changed = deepcopy(extension)
    row = next(row for row in changed["classes"] if row["name"] == "Diagnostic_Suppression_Status")
    assert "quantity" not in row and "substance" not in row
    row.update(quantity="http://qudt.org/vocab/quantitykind/Temperature", substance="brick:Air")
    with pytest.raises(ValueError, match="must not invent"):
        compile_extension(changed, brick)


def test_quantified_sensor_extensions_still_require_quantity_and_substance(sources):
    brick, extension, _ = sources
    changed = deepcopy(extension)
    del changed["classes"][0]["quantity"]
    del changed["classes"][0]["substance"]
    with pytest.raises(ValueError, match="requires quantity"):
        compile_extension(changed, brick)


def test_unitary_equipment_alternatives_cannot_admit_non_equipment(sources):
    brick, extension, mapping = sources
    changed = deepcopy(mapping)
    row = next(row for row in changed["mappings"] if row.get("equipmentAnyOf"))
    row["equipmentAnyOf"] = ["brick:Sensor"]
    result = validate_map(ROOT, changed, brick + compile_extension(extension, brick))
    assert any("alternative is outside" in error for error in result["errors"])
    changed = deepcopy(extension)
    changed["equipmentClasses"][0]["parent"] = "brick:Sensor"
    with pytest.raises(ValueError, match="equipment parent"):
        compile_extension(changed, brick)


def test_review_cannot_bypass_known_unmodeled_binding_variants(sources):
    from scripts.kb.role_map import migration_errors

    brick, extension, mapping = sources
    result = validate_map(ROOT, mapping, brick + compile_extension(extension, brick))
    assert result["unresolvedBindingRoles"] == [
        "air_handling_unit_total_air_volume_flow_rate",
        "single_zone_total_supply_air_volume_flow_rate",
        "terminal_unit_discharge_air_total_volume_flow_rate",
    ]
    result.update(unmappedRoles=[], reviewState="reviewed")
    assert migration_errors(result) == [
        "KG1 binding alternatives remain unresolved before migration"
    ]


def test_zone_roots_are_locations_and_equipment_cannot_replace_them(sources):
    brick, extension, mapping = sources
    changed = deepcopy(mapping)
    row = next(
        row
        for row in changed["mappings"]
        if row["currentName"] == "terminal_setback_zone_air_temperature"
    )
    assert row["locationClass"] == "rec:HVACZone" and "equipmentClass" not in row
    row["locationClass"] = "brick:AHU"
    result = validate_map(ROOT, changed, brick + compile_extension(extension, brick))
    assert any("non-location" in error for error in result["errors"])
    row["locationClass"] = "brick:HVAC_Zone"
    result = validate_map(ROOT, changed, brick + compile_extension(extension, brick))
    assert any("deprecated" in error for error in result["errors"])


def test_points_require_exactly_one_explicit_context_kind(sources):
    from jsonschema import validate

    _, _, mapping = sources
    changed = deepcopy(mapping)
    row = changed["mappings"][0]
    row["locationClass"] = "rec:HVACZone"
    schema = json.loads((ROOT / "spec/schemas/role-map.schema.json").read_text())
    with pytest.raises(ValidationError):
        validate(changed, schema)
    del row["locationClass"]
    del row["equipmentClass"]
    with pytest.raises(ValidationError):
        validate(changed, schema)


def test_location_classes_do_not_pass_as_equipment_roots(sources):
    brick, extension, mapping = sources
    changed = deepcopy(mapping)
    changed["mappings"][0]["equipmentClass"] = "rec:HVACZone"
    result = validate_map(ROOT, changed, brick + compile_extension(extension, brick))
    assert any("non-equipment" in error for error in result["errors"])
