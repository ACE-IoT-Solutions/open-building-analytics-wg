"""Compile explicit discovery concepts against pinned Brick; never bind site inputs."""

import hashlib
import json
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

from jsonschema import FormatChecker, validate
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SH, SKOS

from scripts.kb.role_audit import BRICK, load_brick
from scripts.kb.equipment_ontology import S223, load_equipment_ontology

SOURCE = "spec/ontology/equipment-discovery.json"
SCHEMA = "spec/schemas/equipment-discovery.schema.json"


class EquipmentDiscovery:
    def __init__(self, root: Path):
        self.body = json.loads((root / SOURCE).read_bytes())
        validate(
            self.body, json.loads((root / SCHEMA).read_bytes()), format_checker=FormatChecker()
        )
        self.graph = load_brick(
            root / "spec/ontologies/brick-1.5.0.ttl", root / "spec/ontologies/lock.json"
        )
        self.graph, profile_provenance = load_equipment_ontology(root, self.graph)
        self.concepts: dict[str, dict[str, Any]] = {}
        self.aliases: dict[str, str] = {}
        labels = set()
        for row in self.body["concepts"]:
            identifier = row["id"]
            if identifier in self.concepts or row["label"].casefold() in labels:
                raise ValueError("Duplicate equipment concept or preferred label")
            self.concepts[identifier] = row
            labels.add(row["label"].casefold())
            term = URIRef(identifier)
            if not identifier.startswith(self.body["namespace"]):
                if not any(
                    (term, RDF.type, kind) in self.graph
                    for kind in (OWL.Class, RDFS.Class, S223.Class)
                ):
                    raise ValueError(f"Unknown equipment/location class: {identifier}")
                if (term, OWL.deprecated, Literal(True)) in self.graph or list(
                    self.graph.objects(term, BRICK.aliasOf)
                ):
                    raise ValueError(f"Non-canonical equipment class: {identifier}")
                if BRICK.Point in set(self.graph.transitive_objects(term, RDFS.subClassOf)):
                    raise ValueError("A point class is not an equipment discovery concept")
                lineage = set(self.graph.transitive_objects(term, RDFS.subClassOf))
                roots = {
                    "equipment": {BRICK.Equipment, S223.Equipment},
                    "system": {BRICK.System, BRICK.Loop, BRICK.Plant, S223.System},
                    "location": {URIRef("https://w3id.org/rec#Space")},
                    "source-scope": set(),
                }
                if not lineage & roots[row["kind"]]:
                    raise ValueError("Equipment discovery kind contradicts the ontology class")
            if row["kind"] != "source-scope":
                lineage = set(self.graph.transitive_objects(term, RDFS.subClassOf))
                roots = {
                    "equipment": {BRICK.Equipment, S223.Equipment},
                    "system": {BRICK.System, BRICK.Loop, BRICK.Plant, S223.System},
                    "location": {URIRef("https://w3id.org/rec#Space"), S223.Zone},
                }
                if not lineage & roots[row["kind"]]:
                    raise ValueError("Equipment discovery kind contradicts the ontology class")
                if row.get("equipmentClass") != identifier or not any(
                    (term, RDF.type, kind) in self.graph
                    for kind in (OWL.Class, RDFS.Class, S223.Class)
                ):
                    raise ValueError("Equipment discovery requires an ontology class")
                if (URIRef(row.get("shape", "")), RDF.type, SH.NodeShape) not in self.graph:
                    raise ValueError("Equipment discovery requires a SHACL application shape")
            for alias in row["aliases"]:
                if alias in self.aliases:
                    raise ValueError(f"Ambiguous equipment alias: {alias}")
                self.aliases[alias] = identifier
            for alias in row.get("ontologyAliases", []):
                candidate = URIRef(alias)
                if (candidate, BRICK.aliasOf, term) not in self.graph and not (
                    (candidate, OWL.equivalentClass, term) in self.graph
                    or (term, OWL.equivalentClass, candidate) in self.graph
                ):
                    raise ValueError(f"Unsupported ontology equipment alias: {alias}")
        # Import hierarchy relationships between the represented canonical classes.
        # Local source scopes retain their explicitly authored broader relationships.
        for identifier, row in self.concepts.items():
            if identifier.startswith(self.body["namespace"]):
                continue
            lineage = set(self.graph.transitive_objects(URIRef(identifier), RDFS.subClassOf))
            inferred = {
                candidate
                for candidate in self.concepts
                if candidate != identifier and URIRef(candidate) in lineage
            }
            row["broader"] = sorted(set(row["broader"]) | inferred)
        self.ancestors: dict[str, set[str]] = {}
        for identifier in self.concepts:
            self._ancestors(identifier, set())
        for identifier, row in self.concepts.items():
            if not identifier.startswith(self.body["namespace"]):
                for parent in row["broader"]:
                    if not parent.startswith(self.body["namespace"]) and URIRef(parent) not in set(
                        self.graph.transitive_objects(URIRef(identifier), RDFS.subClassOf)
                    ):
                        raise ValueError("Equipment hierarchy contradicts pinned Brick")
        locked = json.loads((root / "spec/ontologies/lock.json").read_bytes())
        brick = next(entry for entry in locked["files"] if entry["name"].startswith("brick-"))
        self.provenance = {
            **profile_provenance,
            "mapping": {
                "path": SOURCE,
                "sha256": hashlib.sha256((root / SOURCE).read_bytes()).hexdigest(),
            },
            "ontology": {key: brick[key] for key in ("version", "path", "sha256")},
        }

    def _ancestors(self, identifier: str, visiting: set[str]) -> set[str]:
        if identifier not in self.concepts:
            raise ValueError(f"Unknown broader equipment concept: {identifier}")
        if identifier in visiting:
            raise ValueError("Equipment discovery hierarchy contains a cycle")
        if identifier not in self.ancestors:
            parents = {identifier}
            for parent in self.concepts[identifier]["broader"]:
                parents.update(self._ancestors(parent, visiting | {identifier}))
            self.ancestors[identifier] = parents
        return self.ancestors[identifier]

    def rule_metadata(self, equipment: list[str]) -> dict[str, Any]:
        missing = set(equipment) - self.aliases.keys()
        if missing:
            raise ValueError("Unmapped equipment labels: " + ", ".join(sorted(missing)))
        direct = sorted({self.aliases[alias] for alias in equipment})
        # Navigation includes generic parent rules and narrower scopes, never siblings.
        matched = sorted(
            {
                candidate
                for candidate in self.concepts
                for identifier in direct
                if candidate in self.ancestors[identifier]
                or identifier in self.ancestors[candidate]
            }
        )
        terms = sorted(
            {
                text
                for identifier in direct
                for parent in self.ancestors[identifier]
                for text in [self.concepts[parent]["label"], *self.concepts[parent]["aliases"]]
            }
        )
        for identifier in direct:
            for parent in self.ancestors[identifier]:
                for alias in self.concepts[parent].get("ontologyAliases", []):
                    local = alias.split("#")[-1]
                    terms.extend([local, local.replace("_", " "), local.replace("_", "-")])
        return dict(
            equipmentConceptIds=direct,
            equipmentFilterIds=matched,
            equipmentSearchTerms=sorted(set(terms)),
        )

    def vocabulary(self) -> dict[str, Any]:
        return {
            "scope": "discovery-only",
            "matching": "broader-or-narrower",
            "provenance": self.provenance,
            "concepts": sorted(self.concepts.values(), key=lambda row: row["label"]),
        }

    def turtle(self, entries: list[dict[str, Any]] | None = None, base_url: str = "") -> str:
        graph = Graph()
        scheme = URIRef(self.body["namespace"] + "scheme")
        graph.add((scheme, RDF.type, SKOS.ConceptScheme))
        graph.add(
            (
                scheme,
                SKOS.scopeNote,
                Literal(
                    "Discovery navigation only. Local scopes are not new Brick classes or qualified site bindings.",
                    lang="en",
                ),
            )
        )
        for identifier, row in self.concepts.items():
            term = URIRef(identifier)
            graph.add((term, RDF.type, SKOS.Concept))
            graph.add((term, SKOS.inScheme, scheme))
            graph.add((term, SKOS.prefLabel, Literal(row["label"], lang="en")))
            graph.add((term, SKOS.scopeNote, Literal(row["basis"], lang="en")))
            if "shape" in row:
                graph.add(
                    (term, URIRef("urn:oba:ontology:draft:applicationShape"), URIRef(row["shape"]))
                )
            for alias in row["aliases"]:
                graph.add((term, SKOS.altLabel, Literal(alias)))
            for parent in row["broader"]:
                graph.add((term, SKOS.broader, URIRef(parent)))
            for alias in row.get("ontologyAliases", []):
                graph.add((term, SKOS.exactMatch, URIRef(alias)))
        for entry in entries or []:
            document = URIRef(urljoin(base_url, entry["links"]["definition"]))
            graph.add((document, DCTERMS.identifier, Literal(entry["id"])))
            for identifier in entry["equipmentConceptIds"]:
                graph.add((document, DCTERMS.subject, URIRef(identifier)))
        return graph.serialize(format="turtle").rstrip() + "\n"
