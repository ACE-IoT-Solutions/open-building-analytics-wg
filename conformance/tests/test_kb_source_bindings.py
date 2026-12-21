"""Source contract links preserve scope, encodings and explicit conversion metadata."""

from copy import deepcopy
from pathlib import Path

import pytest
from rdflib import URIRef
from rdflib.namespace import SKOS

from scripts.kb.brick_extension import compile_extension, read_typed
from scripts.kb.role_audit import load_brick
from scripts.kb.role_map import read_mapping, validate_map
from scripts.kb.signal_binding import binding_errors

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def draft():
    brick = load_brick(ROOT / "spec/ontologies/brick-1.5.0.ttl", ROOT / "spec/ontologies/lock.json")
    extension = read_typed(ROOT, "brick-extensions.yaml", "brick-extensions.schema.json")
    return read_mapping(ROOT), brick + compile_extension(extension, brick)


def row_for(mapping, name):
    return deepcopy(next(r for r in mapping["mappings"] if r["currentName"] == name))


def test_entire_registry_is_represented_without_claiming_all_point_classes(draft):
    mapping, graph = draft
    result = validate_map(ROOT, mapping, graph)
    assert result["errors"] == []
    assert result["mappedRoles"] == result["registeredRoles"] == 169
    assert result["unmappedRoles"] == []
    assert len(result["classProposedRoles"]) == 53
    assert len(result["sourceDefinedSignalRoles"]) == 71
    assert len([r for r in mapping["mappings"] if "sourceBinding" in r]) == 58
    assert all(not binding_errors(ROOT, r) for r in mapping["mappings"])


@pytest.mark.parametrize(
    "field,value",
    [
        ("sourceRole", "fan-speed-feedback"),
        ("sourceUnit", "1"),
        ("canonicalToSource", "identity"),
        ("pointer", "/roles/9"),
        ("pointer", "/roles/9999"),
        ("pointer", "/roles/no-index"),
        ("pointer", "/profileId"),
    ],
)
def test_binding_cannot_change_the_source_role_unit_conversion_or_selected_record(
    draft, field, value
):
    mapping, _ = draft
    row = row_for(mapping, "condenser_water_primary_fan_power")
    row["sourceBinding"][field] = value
    assert binding_errors(ROOT, row)


def test_same_hardware_does_not_make_distinct_source_channels_aliases(draft):
    mapping, _ = draft
    first = row_for(mapping, "condenser_water_primary_pump_cmd")
    second = row_for(mapping, "condenser_water_primary_chilled_water_pump_command")
    assert first["sourceBinding"] != second["sourceBinding"]
    second["sourceBinding"] = first["sourceBinding"]
    assert any("different canonical role" in e for e in binding_errors(ROOT, second))


def test_array_pointers_cannot_use_python_negative_index_aliases(draft):
    mapping, _ = draft
    row = row_for(mapping, "condenser_water_primary_condenser_water_pump_command")
    row["sourceBinding"]["pointer"] = "/roles/-1"
    assert any("does not resolve" in e for e in binding_errors(ROOT, row))


def test_ratio_feedback_preserves_the_source_percent_threshold_disclosure(draft):
    mapping, _ = draft
    row = row_for(mapping, "condenser_water_primary_fan_speed_feedback")
    assert row["sourceBinding"]["canonicalToSource"] == "multiply100"
    assert row["sourceBinding"]["sourceUnit"] == "%"
    assert "ratio0.0005" in row["representation"]["interpretation"]


def test_source_binding_rejects_changed_source_bytes(draft, tmp_path):
    mapping, _ = draft
    row = row_for(mapping, "condenser_water_primary_fan_power")
    relative = Path(row["sourceBinding"]["source"])
    dest = tmp_path / relative
    dest.parent.mkdir(parents=True)
    dest.write_bytes((ROOT / relative).read_bytes() + b"\n")
    assert any("hash differs" in e for e in binding_errors(tmp_path, row))


def test_zone_union_and_explicit_commissioning_are_retained(draft):
    mapping, _ = draft
    row = row_for(mapping, "zone_comfort_return_fan_command")
    assert row["inputKind"] == "command"
    assert row["representation"]["carrierKinds"] == ["number", "boolean", "missing"]
    assert row["sourceBinding"]["sourceUnit"] is None
    assert "commissioning" in row["representation"]["interpretation"]
    assert "canonicalToSource" not in row["sourceBinding"]


@pytest.mark.parametrize("mode", ["outside", "absolute", "file-alias", "directory-alias"])
def test_source_binding_rejects_escape_and_aliases(draft, tmp_path, mode):
    mapping, _ = draft
    row = row_for(mapping, "condenser_water_primary_fan_power")
    relative = Path(row["sourceBinding"]["source"])
    dest = tmp_path / relative
    dest.parent.mkdir(parents=True)
    dest.write_bytes((ROOT / relative).read_bytes())
    if mode == "outside":
        row["sourceBinding"]["source"] = "../outside.json"
    elif mode == "absolute":
        row["sourceBinding"]["source"] = str(dest)
    elif mode == "file-alias":
        saved = dest.with_name("saved.json")
        dest.rename(saved)
        dest.symlink_to(saved)
    else:
        directory = dest.parent
        saved = directory.with_name("saved")
        directory.rename(saved)
        directory.symlink_to(saved, target_is_directory=True)
    assert any("inside the repository" in e for e in binding_errors(tmp_path, row))


def test_coil_port_classes_do_not_collapse_into_qualified_reference_stations(draft):
    mapping, graph = draft
    port = row_for(mapping, "cooling_coil_inlet_air_temperature")
    reference = row_for(mapping, "cooling_coil_entering_air_temperature_reference")
    assert port["pointClass"] != reference["pointClass"]
    assert port["newName"] != reference["newName"]
    assert port["equipmentPath"] == reference["equipmentPath"]
    assert "actual air-side inlet" in str(
        next(
            graph.objects(
                URIRef("urn:oba:ontology:draft:Cooling_Coil_Inlet_Air_Temperature_Sensor"),
                SKOS.definition,
            )
        )
    )


def test_minimum_outside_air_percentage_is_not_a_damper_endpoint_or_flow_target(draft):
    mapping, _ = draft
    row = row_for(mapping, "outdoor_air_intake_minimum")
    assert row["inputKind"] == "configuration-value"
    assert row["configuration"]["property"] == "oawg:minimum_outside_air_percentage"
    assert row["representation"]["canonicalUnit"] == "http://qudt.org/vocab/unit/PERCENT"
    assert "bound zero" in row["representation"]["interpretation"]
