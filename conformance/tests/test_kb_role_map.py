"""Structural KG1 checks; these do not substitute for domain review."""

from copy import deepcopy
from pathlib import Path

from jsonschema import ValidationError, validate
import pytest
from rdflib import Graph, Literal
from rdflib.compare import isomorphic
from rdflib.namespace import OWL, RDF

from scripts.kb.brick_extension import compile_extension, read_typed, render_extension
from scripts.kb.role_audit import BRICK, load_brick
from scripts.kb.role_map import migration_errors, read_mapping, validate_map

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def sources():
    brick = load_brick(ROOT / "spec/ontologies/brick-1.5.0.ttl", ROOT / "spec/ontologies/lock.json")
    extension = read_typed(ROOT, "brick-extensions.yaml", "brick-extensions.schema.json")
    mapping = read_mapping(ROOT)
    return brick, extension, mapping


def test_checked_in_extension_matches_typed_source_and_round_trips(sources):
    brick, extension, _ = sources
    graph = compile_extension(extension, brick)
    rendered = render_extension(graph)
    assert rendered == (ROOT / "spec/ontology/oawg-brick-ext.ttl").read_text()
    assert isomorphic(graph, Graph().parse(data=rendered, format="turtle"))
    assert len(set(graph.subjects(RDF.type, OWL.Class))) == 16


def test_draft_is_structurally_valid_but_migration_remains_blocked(sources):
    brick, extension, mapping = sources
    result = validate_map(ROOT, mapping, brick + compile_extension(extension, brick))
    assert result["errors"] == []
    assert result["mappedRoles"] == 169
    assert result["registeredRoles"] == 169
    assert len(result["unmappedRoles"]) == 0
    assert len(migration_errors(result)) == 2


@pytest.mark.parametrize(
    "field,value", [("parent", "brick:Missing"), ("substance", "brick:Missing")]
)
def test_unknown_extension_references_rejected(sources, field, value):
    brick, extension, _ = sources
    body = deepcopy(extension)
    body["classes"][0][field] = value
    with pytest.raises(ValueError, match="unknown Brick"):
        compile_extension(body, brick)


def test_deprecated_parent_rejected(sources):
    brick, extension, _ = sources
    graph = brick + Graph()
    graph.add((BRICK.Air_Temperature_Sensor, OWL.deprecated, Literal(True)))
    with pytest.raises(ValueError, match="deprecated Brick parent"):
        compile_extension(extension, graph)


def test_non_point_parent_rejected(sources):
    brick, extension, _ = sources
    body = deepcopy(extension)
    body["classes"][0]["parent"] = "brick:AHU"
    with pytest.raises(ValueError, match="not a Brick point"):
        compile_extension(body, brick)


def test_unknown_tag_rejected(sources):
    brick, extension, _ = sources
    body = deepcopy(extension)
    body["classes"][0]["tags"].append("NoSuchBrickTag")
    with pytest.raises(ValueError, match="unknown Brick tag"):
        compile_extension(body, brick)


def test_duplicate_extension_class_rejected(sources):
    brick, extension, _ = sources
    body = deepcopy(extension)
    body["classes"].append(body["classes"][0])
    with pytest.raises(ValueError, match="duplicate extension class"):
        compile_extension(body, brick)


@pytest.mark.parametrize(
    "field,value,message",
    [
        ("pointClass", "brick:NoSuchClass", "unknown point class"),
        ("pointClass", "brick:Fan_Status", "input kind differs"),
        ("newName", "old_family_name", "expected canonical name"),
        ("equipmentClass", "brick:Sensor", "non-equipment class"),
    ],
)
def test_bad_role_binding_rejected(sources, field, value, message):
    brick, extension, mapping = sources
    body = deepcopy(mapping)
    body["mappings"][0][field] = value
    result = validate_map(ROOT, body, brick + compile_extension(extension, brick))
    assert any(message in error for error in result["errors"])


def test_deprecated_point_class_rejected(sources):
    brick, extension, mapping = sources
    graph = brick + compile_extension(extension, brick)
    graph.add((BRICK.Supply_Air_Static_Pressure_Sensor, OWL.deprecated, Literal(True)))
    assert any(
        "deprecated point" in error for error in validate_map(ROOT, mapping, graph)["errors"]
    )


def test_derived_role_cannot_claim_point_class(sources):
    import json

    _, _, mapping = sources
    body = deepcopy(mapping)
    row = next(row for row in body["mappings"] if row["inputKind"] == "derived-value")
    row["pointClass"] = "brick:Sensor"
    schema = json.loads((ROOT / "spec/schemas/role-map.schema.json").read_text())
    with pytest.raises(ValidationError):
        validate(body, schema)


def test_reviewed_state_requires_named_reviewer_and_date(sources):
    import json

    _, _, mapping = sources
    body = deepcopy(mapping)
    body["reviewState"] = "reviewed"
    schema = json.loads((ROOT / "spec/schemas/role-map.schema.json").read_text())
    with pytest.raises(ValidationError):
        validate(body, schema)


def test_missing_derivation_source_rejected(sources):
    brick, extension, mapping = sources
    body = deepcopy(mapping)
    row = next(row for row in body["mappings"] if row["inputKind"] == "derived-value")
    row["derivation"]["source"] = "spec/missing.md"
    result = validate_map(ROOT, body, brick + compile_extension(extension, brick))
    assert any("missing derivation source" in error for error in result["errors"])
