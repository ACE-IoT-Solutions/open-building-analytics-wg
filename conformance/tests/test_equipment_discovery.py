"""Equipment discovery validates terminology, not native screening conformance."""

import json
from pathlib import Path
import shutil

import pytest
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, SKOS

from scripts.kb.equipment_discovery import EquipmentDiscovery, SCHEMA, SOURCE

ROOT = Path(__file__).resolve().parents[2]
B = "https://brickschema.org/schema/Brick#"
N = "urn:oba:ontology:draft:equipment:"
G = "http://data.ashrae.org/standard223/1.0/extensions/g36#"
S = "http://data.ashrae.org/standard223#"


@pytest.fixture(scope="module")
def vocabulary():
    return EquipmentDiscovery(ROOT)


def test_aliases_share_canonical_identity_without_merging_narrower_scopes(vocabulary):
    assert (
        vocabulary.aliases["ahu"]
        == vocabulary.aliases["air-handling-unit"]
        == B + "Air_Handling_Unit"
    )
    assert vocabulary.aliases["heatpump"] == vocabulary.aliases["heat-pump"] == S + "HeatPump"
    assert (
        vocabulary.aliases["multi-zone-vav-ahu"]
        != vocabulary.aliases["single-zone-vav-air-handling-unit"]
    )
    assert vocabulary.aliases["zone_other"] != vocabulary.aliases["zone"]


def test_broader_and_narrower_navigation_excludes_siblings(vocabulary):
    parent = vocabulary.rule_metadata(["ahu"])["equipmentFilterIds"]
    assert {
        B + "Air_Handling_Unit",
        G + "MultipleZoneVAVAirHandlingUnit",
        G + "SingleZoneVAVAirHandlingUnit",
    } <= set(parent)
    narrow = vocabulary.rule_metadata(["multi-zone-vav-ahu"])["equipmentFilterIds"]
    assert set(narrow) == {B + "Air_Handling_Unit", G + "MultipleZoneVAVAirHandlingUnit"}
    assert B + "Terminal_Unit" not in parent
    # This edge is imported from Brick, not declared in our source map.
    assert B + "Terminal_Unit" in vocabulary.ancestors[B + "Baseboard_Radiator"]


def test_every_current_card_scope_is_represented_and_source_bytes_are_preserved(vocabulary):
    used = set()
    matches = []
    for path in (ROOT / "rules").rglob("card.yaml"):
        raw = path.read_bytes()
        card = json.loads(raw)
        original = list(card["equipment"])
        meta = vocabulary.rule_metadata(card["equipment"])
        if B + "Air_Handling_Unit" in meta["equipmentFilterIds"]:
            matches.append(card["id"])
        used.update(original)
        assert card["equipment"] == original
        assert path.read_bytes() == raw
    assert used == vocabulary.aliases.keys()
    assert {
        "apar.r01",
        "g36.mzvav.fc01",
        "g36.szvav.fc02",
        "openfdd.sched-1",
        "aircx.air.high-duct-pressure",
    } <= set(matches)
    assert "g36.fcu.fc01" not in matches
    assert "vpacc.airflow" not in matches


def test_rdf_exposes_aliases_and_hierarchy_without_inventing_equipment_classes(vocabulary):
    graph = Graph().parse(data=vocabulary.turtle(), format="turtle")
    ahu = URIRef(B + "Air_Handling_Unit")
    assert (ahu, SKOS.altLabel, Literal("ahu")) in graph
    assert (ahu, SKOS.altLabel, Literal("air-handling-unit")) in graph
    assert (ahu, SKOS.exactMatch, URIRef(B + "AHU")) in graph
    assert (URIRef(G + "MultipleZoneVAVAirHandlingUnit"), SKOS.broader, ahu) in graph
    assert vocabulary.turtle() == EquipmentDiscovery(ROOT).turtle()
    assert "Air Handler Unit" in vocabulary.rule_metadata(["ahu"])["equipmentSearchTerms"]


def test_unknown_source_label_fails_instead_of_appearing_as_an_unrelated_option(vocabulary):
    with pytest.raises(ValueError, match="Unmapped equipment labels"):
        vocabulary.rule_metadata(["future_unreviewed_label"])


def test_graph_connects_cards_to_declared_scopes_without_asserting_applicability(vocabulary):
    entry = {
        "id": "example.rule",
        "links": {"definition": "./rules/example.rule.json"},
        **vocabulary.rule_metadata(["ahu"]),
    }
    graph = Graph().parse(
        data=vocabulary.turtle([entry], "https://example.test/mounted/"), format="turtle"
    )
    document = URIRef("https://example.test/mounted/rules/example.rule.json")
    assert (document, DCTERMS.subject, URIRef(B + "Air_Handling_Unit")) in graph
    assert (document, DCTERMS.identifier, Literal("example.rule")) in graph
    assert len(list(graph.objects(document, DCTERMS.subject))) == 1


@pytest.mark.parametrize(
    "mutation",
    [
        "duplicate",
        "alias",
        "cycle",
        "unknown-parent",
        "unknown-class",
        "deprecated",
        "point",
        "wrong-kind",
        "local-wrong-kind",
        "false-alias",
    ],
)
def test_invalid_vocabulary_is_rejected(tmp_path, mutation):
    for name in [
        SOURCE,
        SCHEMA,
        "spec/ontologies/brick-1.5.0.ttl",
        "spec/ontologies/lock.json",
        "spec/ontologies/s223-equipment-terms.ttl",
        "spec/ontologies/s223-equipment-lock.json",
        "spec/ontology/equipment-profiles.ttl",
    ]:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, target)
    path = tmp_path / SOURCE
    body = json.loads(path.read_text())
    row = body["concepts"][0]
    if mutation == "duplicate":
        body["concepts"].append(dict(row))
    elif mutation == "alias":
        body["concepts"][1]["aliases"].append("ahu")
    elif mutation == "cycle":
        row["broader"] = [G + "MultipleZoneVAVAirHandlingUnit"]
    elif mutation == "unknown-parent":
        row["broader"] = [N + "missing"]
    elif mutation == "false-alias":
        row["ontologyAliases"] = [B + "Boiler"]
    elif mutation == "wrong-kind":
        row["kind"] = "location"
    elif mutation == "local-wrong-kind":
        body["concepts"][3]["kind"] = "location"
    else:
        row["id"] = (
            B
            + {
                "unknown-class": "Missing_Class",
                "deprecated": "HVAC_Zone",
                "point": "Supply_Air_Temperature_Sensor",
            }[mutation]
        )
    path.write_text(json.dumps(body))
    with pytest.raises(ValueError):
        EquipmentDiscovery(tmp_path)
