"""Original S223 topology examples and class-based collection requirements."""

from pathlib import Path

import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import OWL, RDF, RDFS, SH

from scripts.kb.equipment_discovery import EquipmentDiscovery
from scripts.kb.equipment_ontology import S223, validate_equipment, check_shapes
from scripts.kb.point_requirements import PointRequirements

ROOT = Path(__file__).resolve().parents[2]
B = Namespace("https://brickschema.org/schema/Brick#")
P = Namespace("urn:oba:ontology:draft:equipment-profile:")
X = Namespace("urn:oba:test:")


@pytest.fixture(scope="module")
def discovery():
    return EquipmentDiscovery(ROOT)


@pytest.fixture(scope="module")
def points(discovery):
    return PointRequirements(ROOT, discovery.graph)


def ahu(zones=1):
    graph = Graph()
    graph.add((X.ahu, RDF.type, S223.AirHandlingUnit))
    for cp, kind in [(X.inlet, S223.InletConnectionPoint), (X.outlet, S223.OutletConnectionPoint)]:
        graph.add((X.ahu, S223.hasConnectionPoint, cp))
        graph.add((cp, RDF.type, kind))
        graph.add((cp, S223.hasMedium, S223["Fluid-Air"]))
    graph.add((X.ahu, S223.contains, X.fan))
    graph.add((X.fan, RDF.type, S223.Fan))
    graph.add((X.fan, S223.hasRole, S223["Role-Supply"]))
    graph.add((X.fan, B.hasPoint, X.speed))
    graph.add((X.speed, RDF.type, B.Fan_Speed_Command))
    for index in range(zones):
        zone, space = X[f"zone{index}"], X[f"space{index}"]
        graph.add((X.ahu, P.servesZone, zone))
        graph.add((zone, RDF.type, S223.Zone))
        graph.add((zone, S223.hasDomain, S223["Domain-HVAC"]))
        graph.add((zone, S223.hasDomainSpace, space))
        graph.add((space, RDF.type, S223.DomainSpace))
    return graph


def conforms(discovery, graph, shape):
    # Identity witness + original profile axioms suffice for these explicit examples.
    ontology = Graph().parse(ROOT / "spec/ontologies/s223-equipment-terms.ttl")
    ontology += Graph().parse(ROOT / "spec/ontology/equipment-profiles.ttl")
    return validate_equipment(ROOT, ontology, graph, str(shape), str(X.ahu))[0]


def test_zone_cardinality_distinguishes_single_and_multi_zone_shapes(discovery):
    single, multi = ahu(1), ahu(2)
    assert conforms(discovery, single, P.SingleZoneVavAhu)
    assert not conforms(discovery, single, P.MultiZoneVavAhu)
    assert conforms(discovery, multi, P.MultiZoneVavAhu)
    assert not conforms(discovery, multi, P.SingleZoneVavAhu)


@pytest.mark.parametrize("missing", ["fan", "speed", "zone", "air-inlet"])
def test_shape_rejects_absent_structure_without_typing_the_focus_as_the_answer(discovery, missing):
    graph = ahu()
    if missing == "fan":
        graph.remove((X.ahu, S223.contains, X.fan))
    elif missing == "speed":
        graph.remove((X.fan, B.hasPoint, X.speed))
    elif missing == "zone":
        graph.remove((X.ahu, P.servesZone, None))
    else:
        graph.remove((X.inlet, S223.hasMedium, S223["Fluid-Air"]))
        graph.add((X.inlet, S223.hasMedium, S223["Fluid-Water"]))
    before = set(graph)
    assert not conforms(discovery, graph, P.SingleZoneVavAhu)
    assert set(graph) == before


def test_hydronic_construction_is_orthogonal_to_zone_count(discovery):
    graph = ahu()
    assert not conforms(discovery, graph, P.HydronicAhu)
    for name, kind in [("heating", S223.HeatingCoil), ("cooling", S223.CoolingCoil)]:
        coil, inlet = X[name], X[name + "WaterInlet"]
        graph.add((X.ahu, S223.contains, coil))
        graph.add((coil, RDF.type, kind))
        graph.add((coil, S223.hasConnectionPoint, inlet))
        graph.add((inlet, RDF.type, S223.InletConnectionPoint))
        graph.add((inlet, S223.hasMedium, S223["Fluid-Water"]))
    assert conforms(discovery, graph, P.HydronicAhu)
    assert conforms(discovery, graph, P.SingleZoneVavAhu)


def test_every_physical_concept_has_an_ontology_class_and_executable_shape(discovery):
    for concept in discovery.concepts.values():
        if concept["kind"] == "source-scope":
            continue
        assert concept["equipmentClass"] == concept["id"]
        assert (URIRef(concept["shape"]), RDF.type, SH.NodeShape) in discovery.graph
    assert discovery.concepts["http://data.ashrae.org/standard223#HeatPump"]["aliases"] == [
        "heat-pump",
        "heatpump",
    ]


def test_shape_validation_respects_ontology_equivalence_without_retyping_input(discovery):
    graph = ahu(0)
    graph.remove((X.ahu, RDF.type, S223.AirHandlingUnit))
    graph.add((X.ahu, RDF.type, B.AHU))
    ontology = Graph()
    # These are actual pinned Brick equivalence and application bridge statements.
    for triple in [
        (B.Air_Handling_Unit, OWL.equivalentClass, B.AHU),
        (B.Air_Handling_Unit, RDFS.subClassOf, S223.AirHandlingUnit),
    ]:
        assert triple in discovery.graph
        ontology.add(triple)
    before = set(graph)
    assert validate_equipment(ROOT, ontology, graph, str(P.Ahu), str(X.ahu))[0]
    assert set(graph) == before


def test_all_aircx_point_cohorts_have_brick_member_classes(points):
    cohorts = [row for name, row in points.rows.items() if name.startswith("aircx_")]
    assert len(cohorts) == 17
    assert all(row["collection"] and row["completeMembershipRequired"] for row in cohorts)
    assert all(row["pointClass"].startswith(str(B)) for row in cohorts)
    shared = next(
        row for row in points.vocabulary() if row["id"] == str(B.Supply_Air_Temperature_Sensor)
    )
    assert "aircx_supply_air_temperature_cohort" in shared["sourceRoles"]
    assert "discharge_air_temperature" in shared["sourceRoles"]


def test_collection_shape_checks_each_member_class_and_owner(points):
    requirement = points.rows["aircx_supply_air_temperature_cohort"]
    shapes = Graph().parse(data=points.turtle(), format="turtle")
    shapes.add((URIRef(requirement["shape"]), SH.targetNode, X.cohort))
    data = Graph()
    Collection(data, X.cohort, [X.first, X.second])
    for point in [X.first, X.second]:
        data.add((point, RDF.type, B.Supply_Air_Temperature_Sensor))
        data.add((X.ahu, B.hasPoint, point))
    data.add((X.ahu, RDF.type, B.Air_Handling_Unit))
    assert check_shapes(data, shapes)[0]
    data.remove((X.second, RDF.type, B.Supply_Air_Temperature_Sensor))
    data.add((X.second, RDF.type, B.Return_Air_Temperature_Sensor))
    assert not check_shapes(data, shapes)[0]
    data.remove((X.second, RDF.type, B.Return_Air_Temperature_Sensor))
    data.add((X.second, RDF.type, B.Supply_Air_Temperature_Sensor))
    data.remove((X.ahu, B.hasPoint, X.second))
    assert not check_shapes(data, shapes)[0]


def test_point_requirements_preserve_nested_equipment_ownership(points):
    row = points.rows["supply_fan_speed_command"]
    shapes = Graph().parse(data=points.turtle(), format="turtle")
    shapes.add((URIRef(row["shape"]), SH.targetNode, X.speed))
    data = Graph()
    data.add((X.speed, RDF.type, B.Fan_Speed_Command))
    data.add((X.fan, RDF.type, B.Supply_Fan))
    data.add((X.ahu, RDF.type, B.AHU))
    data.add((X.ahu, B.hasPart, X.fan))
    data.add((X.fan, B.hasPoint, X.speed))
    assert check_shapes(data, shapes)[0]
    data.remove((X.ahu, B.hasPart, X.fan))
    assert not check_shapes(data, shapes)[0]
