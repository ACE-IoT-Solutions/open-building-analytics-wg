"""Publish literal multi-relation requests and aggregates, never dummy CSV/series."""

import hashlib
import json
import xml.etree.ElementTree as ET
from typing import Any

FILES = ("case.json", "request.json", "expected.json", "expected-sql.json")


def teaching_figures(folder, identifier, public_files):
    directory = folder / "figures"
    if not directory.exists():
        return []
    figures = []
    namespace = {"svg": "http://www.w3.org/2000/svg"}
    for kind in ("equipment", "logic", "aggregation"):
        source = directory / f"{kind}.svg"
        data = source.read_bytes()
        document = ET.fromstring(data)
        title = document.findtext("svg:title", namespaces=namespace)
        description = document.findtext("svg:desc", namespaces=namespace)
        if not title or not description:
            raise ValueError(f"{source}: original figure needs title and description")
        asset = f"{identifier}/figures/{kind}.svg"
        public_files[asset] = data
        figures.append(
            {"kind": kind, "title": title, "alt": description, "url": "./vectors/" + asset}
        )
    return figures


def case_record(path, identifier, public_files=None) -> dict[str, Any]:
    folder = path.parent
    case = json.loads(path.read_bytes())
    prefix = f"../vectors/{identifier}/{folder.name}"
    links = {name.removesuffix(".json"): prefix + "/" + name for name in FILES}
    if public_files is not None:
        for name in FILES:
            public_files[f"{identifier}/{folder.name}/{name}"] = (folder / name).read_bytes()
    return {
        "id": case["id"],
        "kind": case["kind"],
        "title": case["title"],
        "basis": case["basis"],
        "inputFormat": "utility-si-multi-relation-json-v1",
        "links": {**links, "input": links["request"]},
    }


def presentation(path, public_files) -> dict[str, Any]:
    identifier = json.loads(path.read_bytes())["id"]
    examples = []
    for case_path in sorted(path.parent.glob("vectors/*/case.json")):
        metadata = case_record(case_path, json.loads(path.read_bytes())["id"], public_files)
        metadata["links"] = {
            key: url.replace("../vectors/", "./vectors/", 1)
            for key, url in metadata["links"].items()
        }
        folder = case_path.parent
        examples.append(
            {
                **metadata,
                "requestJson": (folder / "request.json").read_text(),
                "expectedJson": (folder / "expected.json").read_text(),
                "typedSqlJson": (folder / "expected-sql.json").read_text(),
                "sha256": {
                    name: hashlib.sha256((folder / name).read_bytes()).hexdigest() for name in FILES
                },
            }
        )
    return {
        "profileId": "oba-utility-si-pg17.12-v1",
        "conformanceLevel": 1,
        "coverage": "Whole typed aggregate; no raw/confirmed series or measured duration.",
        "historyRolesOptional": True,
        "relatedInputs": [
            "history",
            "utility_interval" if path.parent.name == "util-interval" else "utility_monthly",
        ],
        "readiness": "Headers cannot establish readiness: verify the separate utility relation, scope, units, timestamp/billing-period semantics and qualified bindings.",
        "examples": examples,
        "figures": teaching_figures(path.parent, identifier, public_files),
    }
