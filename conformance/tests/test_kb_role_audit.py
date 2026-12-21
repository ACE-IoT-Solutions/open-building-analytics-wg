"""KG1 baseline checks: preserve unknowns and distinguish class, alias and deprecation."""

import hashlib
import json
from pathlib import Path

import pytest
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS

from scripts.kb.role_audit import BRICK, audit, class_kind, deprecations, load_brick


@pytest.fixture
def graph():
    result = Graph()
    for term in [BRICK.Sensor, BRICK.Temperature_Sensor, BRICK.Supply_Air_Temperature_Sensor]:
        result.add((term, RDF.type, OWL.Class))
    result.add((BRICK.Supply_Air_Temperature_Sensor, RDFS.subClassOf, BRICK.Temperature_Sensor))
    result.add((BRICK.Temperature_Sensor, RDFS.subClassOf, BRICK.Sensor))
    result.add((BRICK.Discharge_Air_Temperature_Sensor, RDF.type, OWL.Class))
    result.add(
        (BRICK.Discharge_Air_Temperature_Sensor, BRICK.aliasOf, BRICK.Supply_Air_Temperature_Sensor)
    )
    result.add((BRICK.Old_Sensor, RDF.type, OWL.Class))
    result.add((BRICK.Old_Sensor, OWL.deprecated, Literal(True)))
    result.add((BRICK.Old_Sensor, BRICK.isReplacedBy, BRICK.Sensor))
    result.add((BRICK.Current_Sensor, OWL.deprecated, Literal(False)))
    return result


def make_root(tmp_path: Path, brick_class: str | None) -> Path:
    path = tmp_path / "spec/roles/oba-roles.json"
    path.parent.mkdir(parents=True)
    path.write_text(
        json.dumps(
            {
                "roles": [
                    {
                        "name": "existing_role",
                        "brick": {"class": brick_class, "scope": "own AHU", "reason": "draft"},
                        "upstreamRole": "original_upstream_name",
                    }
                ]
            }
        )
    )
    path = tmp_path / "rules/test/check/card.yaml"
    path.parent.mkdir(parents=True)
    path.write_text(
        "id: test.check\nroles:\n  required:\n    - name: existing_role\n  optional: []\n"
    )
    return tmp_path


def test_inherits_point_kind_through_multiple_levels(graph):
    assert class_kind(graph, BRICK.Supply_Air_Temperature_Sensor) == "measured-point"
    assert class_kind(graph, BRICK.Unknown) is None


def test_ambiguous_kind_is_not_silently_classified(graph):
    graph.add((BRICK.Temperature_Sensor, RDFS.subClassOf, BRICK.Command))
    assert class_kind(graph, BRICK.Supply_Air_Temperature_Sensor) is None


def test_deprecation_does_not_follow_alias_or_false_flag(graph):
    assert deprecations(graph) == [
        {"term": str(BRICK.Old_Sensor), "replacements": [str(BRICK.Sensor)]}
    ]


def test_missing_mapping_stays_unknown_and_sources_unchanged(tmp_path, graph):
    root = make_root(tmp_path, None)
    original = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    result = audit(root, graph)
    assert result["unmappedRoleCount"] == 1
    assert result["mappedRoleCount"] == 0
    assert result["roles"][0]["pointKind"] is None
    assert result["roles"][0]["upstreamAlias"] == "original_upstream_name"
    assert result["roles"][0]["cards"] == ["test.check"]
    assert result["errors"] == []
    assert {path: path.read_bytes() for path in original} == original


def test_alias_is_reported_without_rewriting_and_not_deprecated(tmp_path, graph):
    root = make_root(tmp_path, str(BRICK.Discharge_Air_Temperature_Sensor))
    result = audit(root, graph)
    row = result["roles"][0]
    assert row["class"] == str(BRICK.Discharge_Air_Temperature_Sensor)
    assert row["aliasesTo"] == [str(BRICK.Supply_Air_Temperature_Sensor)]
    assert result["deprecatedMappingCount"] == 0


def test_mapped_non_class_is_rejected(tmp_path, graph):
    graph.add((BRICK.NotAClass, RDF.type, OWL.ObjectProperty))
    result = audit(make_root(tmp_path, str(BRICK.NotAClass)), graph)
    assert "not a declared OWL class" in result["errors"][0]


def test_unregistered_card_role_is_rejected(tmp_path, graph):
    root = make_root(tmp_path, None)
    card = root / "rules/test/check/card.yaml"
    card.write_text(card.read_text().replace("existing_role", "unknown_role"))
    assert audit(root, graph)["errors"] == ["test.check: unregistered role unknown_role"]


def test_duplicate_registry_roles_are_rejected(tmp_path, graph):
    root = make_root(tmp_path, None)
    path = root / "spec/roles/oba-roles.json"
    body = json.loads(path.read_text())
    body["roles"].append(body["roles"][0])
    path.write_text(json.dumps(body))
    assert "duplicate names" in audit(root, graph)["errors"][0]


def test_source_digest_checked_before_parse_and_imports_not_followed(tmp_path):
    source = tmp_path / "Brick.ttl"
    source.write_text(
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .\n"
        "<urn:example> owl:imports <https://example.invalid/do-not-fetch> .\n"
    )
    lock = tmp_path / "lock.json"
    lock.write_text(
        json.dumps(
            {
                "files": [
                    {
                        "name": "brick-test",
                        "sourceSha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                    }
                ]
            }
        )
    )
    assert len(load_brick(source, lock)) == 1
    source.write_text("not turtle")
    with pytest.raises(ValueError, match="hash differs"):
        load_brick(source, lock)


def test_subclass_cycles_terminate(graph):
    graph.add((BRICK.Sensor, RDFS.subClassOf, BRICK.Temperature_Sensor))
    assert class_kind(graph, URIRef(BRICK.Temperature_Sensor)) == "measured-point"
