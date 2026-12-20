"""Semantic status and source encodings must remain independent in KG drafts."""

from copy import deepcopy
import json
from pathlib import Path

from jsonschema import ValidationError, validate
import pytest

from scripts.kb.brick_extension import compile_extension, read_typed
from scripts.kb.role_audit import load_brick
from scripts.kb.role_map import read_mapping, validate_map

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def draft():
    brick = load_brick(ROOT / "spec/ontologies/brick-1.5.0.ttl", ROOT / "spec/ontologies/lock.json")
    extension = read_typed(ROOT, "brick-extensions.yaml", "brick-extensions.schema.json")
    schema = json.loads((ROOT / "spec/schemas/role-map.schema.json").read_text())
    return read_mapping(ROOT), brick + compile_extension(extension, brick), schema


def test_numeric_status_supports_classified_points_and_source_defined_duty(draft):
    mapping, graph, schema = draft
    validate(mapping, schema)
    assert validate_map(ROOT, mapping, graph)["errors"] == []
    rows = {r["currentName"]: r for r in mapping["mappings"]}
    point = rows["unitary_equipment_operating_status"]
    assert point["inputKind"] == "status" and "pointClass" in point
    assert point["representation"]["valueType"] == "number"
    duty = rows["schedule_runtime_boiler_operating_status"]
    assert duty["inputKind"] == "status" and "pointClass" not in duty
    assert duty["representation"]["valueType"] == "number"
    assert "weighted on-time" in duty["representation"]["interpretation"]


@pytest.mark.parametrize(
    "field,value",
    [
        ("valueType", "boolean"),
        ("canonicalUnit", "http://qudt.org/vocab/unit/PERCENT"),
        ("allowedValues", [0, 1]),
        ("carrierKinds", ["boolean"]),
    ],
)
def test_duty_cannot_be_silently_restricted_or_coerced(draft, field, value):
    mapping, graph, _ = draft
    changed = deepcopy(mapping)
    row = next(
        r
        for r in changed["mappings"]
        if r["currentName"] == "schedule_runtime_boiler_operating_status"
    )
    row["representation"][field] = value
    assert any(
        f"representation {field} differs" in e for e in validate_map(ROOT, changed, graph)["errors"]
    )


@pytest.mark.parametrize("field", ["semantic", "representation"])
def test_source_defined_status_requires_meaning_and_encoding(draft, field):
    mapping, _, schema = draft
    changed = deepcopy(mapping)
    row = next(
        r
        for r in changed["mappings"]
        if r["currentName"] == "schedule_runtime_boiler_operating_status"
    )
    del row[field]
    with pytest.raises(ValidationError):
        validate(changed, schema)


def test_opaque_occupancy_exposes_its_carrier_union_without_boolean_conversion(draft):
    mapping, graph, _ = draft
    row = next(
        r for r in mapping["mappings"] if r["currentName"] == "zone_comfort_occupancy_status"
    )
    assert row["representation"]["carrierKinds"] == ["number", "boolean", "string", "missing"]
    changed = deepcopy(mapping)
    row = next(
        r for r in changed["mappings"] if r["currentName"] == "zone_comfort_occupancy_status"
    )
    row["representation"]["source"] = "spec/nonexistent-source.md"
    assert any(
        "missing representation source" in e for e in validate_map(ROOT, changed, graph)["errors"]
    )
