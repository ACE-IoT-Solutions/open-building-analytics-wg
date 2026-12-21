"""Validate proposed roles without activating names or qualifying site applicability."""

import json
from pathlib import Path
from typing import Any

from jsonschema import FormatChecker, validate
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS
import yaml

from scripts.kb.brick_extension import expand, read_typed
from scripts.kb.role_audit import BRICK, class_kind
from scripts.kb.signal_binding import binding_errors

POINT_KINDS = {"measured-point", "command", "setpoint", "status"}


def read_mapping(root: Path) -> dict[str, Any]:
    """Join explicitly listed domain drafts; fragments cannot promote review state."""
    body = read_typed(root, "role-map.yaml", "role-map.schema.json")
    definition = json.loads((root / "spec/schemas/role-map.schema.json").read_text())
    fragment_schema = {
        "type": "object",
        "additionalProperties": False,
        "required": ["mappings"],
        "properties": {"mappings": definition["properties"]["mappings"]},
        "$defs": definition["$defs"],
    }
    for name in body.get("mappingFiles", []):
        path = root / "spec/ontology"
        for part in Path(name).parts:
            path /= part
            if path.is_symlink():
                raise ValueError("Role mapping fragments must not be aliases")
        fragment = yaml.safe_load(path.read_text())
        validate(fragment, fragment_schema, format_checker=FormatChecker())
        body["mappings"].extend(fragment["mappings"])
    return body


def validate_map(root: Path, body: dict[str, Any], graph: Graph) -> dict[str, Any]:
    registry = {
        row["name"]: row for row in json.loads((root / body["sourceRegistry"]).read_text())["roles"]
    }
    errors: list[str] = []
    names: set[str] = set()
    bindings: dict[str, str] = {}
    namespace = body["namespace"]
    for row in body["mappings"]:
        name = row["currentName"]
        if name not in registry:
            errors.append(f"unknown current role: {name}")
        if name in names:
            errors.append(f"duplicate current role: {name}")
        names.add(name)
        errors.extend(binding_errors(root, row))
        for contract in ("semantic", "representation"):
            if contract in row and not (root / row[contract]["source"]).is_file():
                errors.append(f"{name}: missing {contract} source")
        if name in registry and "representation" in row:
            representation = row["representation"]
            for field in ("valueType", "canonicalUnit", "carrierKinds", "allowedValues"):
                if representation.get(field) != registry[name].get(field):
                    errors.append(f"{name}: representation {field} differs from registry")
        if row["inputKind"] not in POINT_KINDS:
            if row["inputKind"] in {"supplied-observation", "observation-collection"}:
                if not (root / row["observation"]["source"]).is_file():
                    errors.append(f"{name}: missing observation contract")
                member = row["observation"].get("member")
                if member:
                    if row["inputKind"] != "observation-collection":
                        errors.append(f"{name}: member point requires a collection")
                    if class_kind(graph, expand(member["pointClass"], namespace)) is None:
                        errors.append(f"{name}: member must name a Brick point class")
                    owner = expand(member["equipmentClass"], namespace)
                    ancestors = set(graph.transitive_objects(owner, RDFS.subClassOf))
                    if not ancestors & {BRICK.Equipment, BRICK.Collection}:
                        errors.append(f"{name}: unknown member equipment class")
                    for step in member["equipmentPath"]:
                        target = expand(step["class"], namespace)
                        if not any(
                            (target, RDF.type, kind) in graph for kind in (OWL.Class, RDFS.Class)
                        ):
                            errors.append(f"{name}: unknown member path class")
                    if not (root / member["source"]).is_file():
                        errors.append(f"{name}: missing member source")
            if row["inputKind"] == "configuration-value":
                configuration = row["configuration"]
                term = expand(configuration["property"], namespace)
                if (term, RDF.type, OWL.DatatypeProperty) not in graph:
                    errors.append(f"{name}: unknown configuration property")
                units = set(graph.objects(term, URIRef("http://qudt.org/schema/qudt/unit")))
                if name in registry and units != {URIRef(registry[name]["canonicalUnit"])}:
                    errors.append(f"{name}: configuration property unit differs from registry")
                if not (root / configuration["source"]).is_file():
                    errors.append(f"{name}: missing configuration source")
            if row["inputKind"] == "derived-value":
                derivation = row["derivation"]
                if not (root / derivation["source"]).is_file():
                    errors.append(f"{name}: missing derivation source")
                for dependency in derivation["inputs"]:
                    if dependency not in registry:
                        errors.append(f"{name}: unknown derivation input {dependency}")
            continue
        if "pointClass" not in row:
            # A source-defined signal can have precise meaning without an exact class.
            # Encoding never decides whether its meaning is a status or measurement.
            if row["newName"] != name:
                errors.append(f"{name}: unclassified source signal must retain its source name")
            continue
        term = expand(row["pointClass"], namespace)
        if (term, RDF.type, OWL.Class) not in graph:
            errors.append(f"{name}: unknown point class {term}")
        if (term, OWL.deprecated, Literal(True)) in graph:
            errors.append(f"{name}: deprecated point class {term}")
        if class_kind(graph, term) != row["inputKind"]:
            errors.append(f"{name}: input kind differs from point hierarchy")
        local = row["pointClass"].split(":", 1)[1].lower()
        prefix = row.get("scopePrefix")
        expected_name = f"{prefix}__{local}" if prefix else local
        if row["newName"] != expected_name:
            errors.append(f"{name}: expected canonical name {expected_name}")
        if prefix and not row["equipmentPath"]:
            errors.append(f"{name}: scoped name needs an equipment path")
        root_key = "locationClass" if "locationClass" in row else "equipmentClass"
        root_value = row[root_key]
        location_root = root_key == "locationClass"
        root_class = expand(root_value, namespace)
        for alternative in row.get("equipmentAnyOf", []):
            candidate = expand(alternative, namespace)
            ancestors = {candidate, *graph.transitive_objects(candidate, RDFS.subClassOf)}
            if (candidate, RDF.type, OWL.Class) not in graph or root_class not in ancestors:
                errors.append(f"{name}: equipment alternative is outside its root class")
            if (candidate, OWL.deprecated, Literal(True)) in graph:
                errors.append(f"{name}: deprecated equipment alternative")
        for index, cls in enumerate(
            [root_value, *(step["class"] for step in row["equipmentPath"])]
        ):
            equipment = expand(cls, namespace)
            ancestors = {equipment, *graph.transitive_objects(equipment, RDFS.subClassOf)}
            spatial = URIRef("https://w3id.org/rec#Space") in ancestors
            scope_kind = (
                spatial
                if index == 0 and location_root
                else BRICK.Equipment in ancestors or (index > 0 and spatial)
            )
            declared = (equipment, RDF.type, OWL.Class) in graph or (
                (index > 0 or location_root) and (equipment, RDF.type, RDFS.Class) in graph
            )
            if not declared or not scope_kind:
                label = "location" if index == 0 and location_root else "equipment"
                errors.append(f"{name}: unknown/non-{label} class {cls}")
            if (equipment, OWL.deprecated, Literal(True)) in graph:
                errors.append(f"{name}: deprecated equipment class {cls}")
        key = json.dumps(
            [
                row["pointClass"],
                root_key,
                root_value,
                row["equipmentPath"],
                sorted(row.get("equipmentAnyOf", [])),
            ],
            sort_keys=True,
        )
        if key in bindings and bindings[key] != row["newName"]:
            errors.append(f"{name}: duplicate class and equipment relation")
        bindings[key] = row["newName"]
    return {
        "mappedRoles": len(names),
        "registeredRoles": len(registry),
        "distinctProposedNames": len({row["newName"] for row in body["mappings"]}),
        "classProposedRoles": sorted(
            row["currentName"] for row in body["mappings"] if "pointClass" in row
        ),
        "sourceDefinedSignalRoles": sorted(
            row["currentName"]
            for row in body["mappings"]
            if row["inputKind"] in POINT_KINDS and "pointClass" not in row
        ),
        "unmappedRoles": sorted(set(registry) - names),
        "unresolvedBindingRoles": sorted(
            row["currentName"] for row in body["mappings"] if row.get("bindingGaps")
        ),
        "reviewState": body["reviewState"],
        "errors": errors,
    }


def migration_errors(result: dict[str, Any]) -> list[str]:
    errors = list(result["errors"])
    if result["unmappedRoles"]:
        errors.append("KG1 incomplete: all registered roles must be mapped before migration")
    if result["reviewState"] != "reviewed":
        errors.append("KG1 domain review required before migration")
    if result.get("unresolvedBindingRoles"):
        errors.append("KG1 binding alternatives remain unresolved before migration")
    return errors
