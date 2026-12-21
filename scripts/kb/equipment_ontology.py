"""Pinned term identities and original S223 application profiles; no implicit imports."""

import hashlib
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, SH

S223 = Namespace("http://data.ashrae.org/standard223#")
PROFILES = "spec/ontology/equipment-profiles.ttl"
LOCK = "spec/ontologies/s223-equipment-lock.json"


def verify_s223_source(root: Path, source: Path) -> int:
    """Audit the fact-only witness against the exact external source, offline."""
    pin = json.loads((root / LOCK).read_bytes())
    if hashlib.sha256(source.read_bytes()).hexdigest() != pin["sourceSha256"]:
        raise ValueError("S223 source hash differs from the pinned authority")
    upstream = Graph().parse(source, format="turtle")
    witness = Graph().parse(root / pin["path"], format="turtle")
    if any(triple not in upstream for triple in witness):
        raise ValueError("S223 witness contains a fact absent from the source")
    return len(witness)


def load_equipment_ontology(root: Path, graph: Graph) -> tuple[Graph, dict]:
    pin = json.loads((root / LOCK).read_bytes())
    raw = (root / pin["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != pin["sha256"]:
        raise ValueError("S223 term witness differs from its pin")
    graph = graph + Graph().parse(data=raw, format="turtle")
    graph += Graph().parse(root / PROFILES, format="turtle")
    return graph, {
        "s223": {key: pin[key] for key in ("sourceUrl", "sourceCommit", "sourceSha256", "scope")},
        "equipmentProfiles": {
            "path": PROFILES,
            "sha256": hashlib.sha256((root / PROFILES).read_bytes()).hexdigest(),
        },
    }


def validate_equipment(root: Path, ontology: Graph, data: Graph, shape: str, focus: str):
    """Validate the chosen focus; never add a desired equipment type to make it pass."""
    shapes = Graph().parse(root / PROFILES, format="turtle")
    term = URIRef(shape)
    if (term, RDF.type, SH.NodeShape) not in shapes:
        raise ValueError("Unknown equipment application shape")
    shapes.add((term, SH.targetNode, URIRef(focus)))
    return check_shapes(data, shapes, ontology)


def check_shapes(data: Graph, shapes: Graph, ontology: Graph | None = None):
    result = validate(
        data_graph=data,
        shacl_graph=shapes,
        ont_graph=ontology,
        inference="both" if ontology is not None else "none",
        do_owl_imports=False,
        inplace=False,
        advanced=False,
    )
    if not isinstance(result, tuple):
        raise ValueError("Expected one SHACL validation report")
    return result
