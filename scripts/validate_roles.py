"""Validate slice roles against pinned term witnesses and unchanged upstream definitions."""

import hashlib
import json
import re
from pathlib import Path

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF

ROOT = Path(__file__).resolve().parents[1]


def validate():
    errors = []
    lock = json.loads((ROOT / "spec/ontologies/lock.json").read_text())
    subjects, markers, classes, deprecated = set(), set(), set(), set()
    for entry in lock["files"]:
        path = ROOT / entry["path"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            errors.append(f"ontology hash mismatch: {entry['path']}")
        if path.suffix == ".ttl":
            graph = Graph().parse(path)
            subjects.update(str(s) for s in graph.subjects())
            classes.update(str(s) for s in graph.subjects(RDF.type, OWL.Class))
            deprecated.update(str(s) for s in graph.subjects(OWL.deprecated, Literal(True)))
        else:
            markers.update(re.findall(r"^def: \^(\S+)", path.read_text(), re.MULTILINE))
    upstream = {
        r["role"]: r
        for r in json.loads((ROOT / "spec/roles/upstream/openfdd-roles.json").read_text())["roles"]
    }
    roles = json.loads((ROOT / "spec/roles/oba-roles.json").read_text())["roles"]
    names = set()
    for role in roles:
        name = role["name"]
        if name in names:
            errors.append(f"duplicate role: {name}")
        names.add(name)
        if str(URIRef(role["canonicalUnit"])) not in subjects:
            errors.append(f"{name}: QUDT unit not witnessed: {role['canonicalUnit']}")
        if role["upstreamRole"]:
            source = upstream.get(role["upstreamRole"])
            if not source:
                errors.append(f"{name}: upstream role not found")
            elif role["s223"] != source["s223"] or role["valueType"] != source["value_type"]:
                errors.append(f"{name}: upstream grounding or value type altered")
        elif not role["grounding"].startswith("oba:"):
            errors.append(f"{name}: ungrounded extension")
        brick = role["brick"]
        if brick["class"] is None:
            if not brick["reason"]:
                errors.append(f"{name}: null Brick mapping needs reason")
        elif brick["class"] not in classes:
            errors.append(f"{name}: Brick class not declared: {brick['class']}")
        elif brick["class"] in deprecated:
            errors.append(f"{name}: deprecated Brick class: {brick['class']}")
        haystack = role["haystack"]
        if haystack["markers"] is None:
            if not haystack["reason"]:
                errors.append(f"{name}: null Haystack mapping needs reason")
        else:
            missing = set(haystack["markers"]) - markers
            if missing:
                errors.append(f"{name}: Haystack terms not witnessed: {sorted(missing)}")
    return roles, errors


def main():
    roles, errors = validate()
    print("\n".join(errors) if errors else f"{len(roles)} roles pass pinned term validation")
    raise SystemExit(bool(errors))


if __name__ == "__main__":
    main()
