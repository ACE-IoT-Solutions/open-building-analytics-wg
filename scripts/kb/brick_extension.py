"""Compile the separate, draft Brick extension from typed original definitions."""

import json
from pathlib import Path
from typing import Any

from jsonschema import FormatChecker, validate
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SKOS, XSD
import yaml

from scripts.kb.role_audit import BRICK, class_kind

TAG = Namespace("https://brickschema.org/schema/BrickTag#")


def read_typed(root: Path, name: str, schema: str) -> dict[str, Any]:
    body = yaml.safe_load((root / "spec/ontology" / name).read_text())
    definition = json.loads((root / "spec/schemas" / schema).read_text())
    validate(body, definition, format_checker=FormatChecker())
    return body


def expand(value: str, namespace: str) -> URIRef:
    prefix, local = value.split(":", 1)
    if prefix == "brick":
        return BRICK[local]
    if prefix == "oawg":
        return URIRef(namespace + local)
    if prefix == "rec":
        return URIRef("https://w3id.org/rec#" + local)
    raise ValueError(f"unknown ontology prefix: {prefix}")


def compile_extension(body: dict[str, Any], brick: Graph) -> Graph:
    graph = Graph()
    namespace = body["namespace"]
    seen: set[str] = set()
    for row in body["classes"]:
        if row["name"] in seen:
            raise ValueError(f"duplicate extension class: {row['name']}")
        seen.add(row["name"])
        parent = expand(row["parent"], namespace)
        if (parent, RDF.type, OWL.Class) not in brick:
            raise ValueError(f"unknown Brick parent: {parent}")
        if (parent, OWL.deprecated, Literal(True)) in brick:
            raise ValueError(f"deprecated Brick parent: {parent}")
        ancestors = {parent, *brick.transitive_objects(parent, RDFS.subClassOf)}
        if BRICK.Point not in ancestors:
            raise ValueError(f"extension parent is not a Brick point: {parent}")
        kind = class_kind(brick, parent)
        if kind in {"measured-point", "setpoint"} and "quantity" not in row:
            raise ValueError("Quantified point requires quantity and substance")
        if kind == "status" and "quantity" in row:
            raise ValueError("Status class must not invent quantity or substance")
        subject = URIRef(namespace + row["name"])
        for predicate, value in [
            (RDF.type, OWL.Class),
            (RDFS.subClassOf, parent),
            (RDFS.label, Literal(row["name"].replace("_", " "), lang="en")),
            (SKOS.definition, Literal(row["definition"], lang="en")),
            (RDFS.comment, Literal("DRAFT brick-gap: " + row["brickGap"], lang="en")),
        ]:
            graph.add((subject, predicate, value))
        if "quantity" in row:
            substance = expand(row["substance"], namespace)
            if not any(brick.triples((substance, None, None))):
                raise ValueError(f"unknown Brick substance: {substance}")
            graph.add((subject, BRICK.hasQuantity, URIRef(row["quantity"])))
            graph.add((subject, BRICK.hasSubstance, substance))
        for tag in row["tags"]:
            if not any(brick.triples((TAG[tag], None, None))):
                raise ValueError(f"unknown Brick tag: {tag}")
            graph.add((subject, BRICK.hasAssociatedTag, TAG[tag]))
    for row in body.get("equipmentClasses", []):
        if row["name"] in seen:
            raise ValueError(f"duplicate extension class: {row['name']}")
        seen.add(row["name"])
        parent = expand(row["parent"], namespace)
        ancestors = {parent, *brick.transitive_objects(parent, RDFS.subClassOf)}
        if (parent, RDF.type, OWL.Class) not in brick or BRICK.Equipment not in ancestors:
            raise ValueError("Equipment extension needs a declared Brick equipment parent")
        if (parent, OWL.deprecated, Literal(True)) in brick:
            raise ValueError("Equipment extension parent is deprecated")
        subject = URIRef(namespace + row["name"])
        for predicate, value in [
            (RDF.type, OWL.Class),
            (RDFS.subClassOf, parent),
            (RDFS.label, Literal(row["name"].replace("_", " "), lang="en")),
            (SKOS.definition, Literal(row["definition"], lang="en")),
            (RDFS.comment, Literal("DRAFT brick-gap: " + row["brickGap"], lang="en")),
        ]:
            graph.add((subject, predicate, value))
        for tag in row["tags"]:
            if not any(brick.triples((TAG[tag], None, None))):
                raise ValueError(f"unknown Brick tag: {tag}")
            graph.add((subject, BRICK.hasAssociatedTag, TAG[tag]))
    for row in body.get("entityProperties", []):
        if row["name"] in seen:
            raise ValueError(f"duplicate extension term: {row['name']}")
        seen.add(row["name"])
        domain = expand(row["domain"], namespace)
        ancestors = {domain, *brick.transitive_objects(domain, RDFS.subClassOf)}
        if (domain, RDF.type, OWL.Class) not in brick or BRICK.Equipment not in ancestors:
            raise ValueError(f"unknown/non-equipment property domain: {domain}")
        if (domain, OWL.deprecated, Literal(True)) in brick:
            raise ValueError(f"deprecated property domain: {domain}")
        subject = URIRef(namespace + row["name"])
        for predicate, value in [
            (RDF.type, OWL.DatatypeProperty),
            (RDFS.domain, domain),
            (RDFS.range, XSD.double),
            (SKOS.definition, Literal(row["definition"], lang="en")),
            (RDFS.comment, Literal("DRAFT brick-gap: " + row["brickGap"], lang="en")),
            (BRICK.hasQuantity, URIRef(row["quantity"])),
            (URIRef("http://qudt.org/schema/qudt/unit"), URIRef(row["unit"])),
        ]:
            graph.add((subject, predicate, value))
    return graph


def render_extension(graph: Graph) -> str:
    # Named classes and literal annotations only: no blank nodes or unstable serializers.
    triples = sorted(f"{s.n3()} {p.n3()} {o.n3()} ." for s, p, o in graph)
    return (
        "# Generated draft; edit brick-extensions.yaml, not this file.\n"
        + "\n".join(triples)
        + "\n"
    )
