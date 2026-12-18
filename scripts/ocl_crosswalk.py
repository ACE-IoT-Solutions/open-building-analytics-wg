"""Resolve reviewed physical-idea links against the pinned OCL registry, without execution."""

import hashlib
import json
from pathlib import Path


def load_references(root: Path) -> dict[str, dict]:
    authored = json.loads((root / "rules/ocl-crosswalk.yaml").read_text())
    source = root / "docs/evidence/ocl-crosswalk-20261218/_generated"
    pins = json.loads((source / "source-pins.json").read_text())
    raw = (source / "upstream/registry.json").read_bytes()
    commit = authored["commit"]
    if (
        len(commit) != 40
        or any(c not in "0123456789abcdef" for c in commit)
        or commit != pins["commit"]
        or hashlib.sha256(raw).hexdigest() != authored["registrySha256"]
        or authored["relationship"] != "related-physical-idea"
    ):
        raise ValueError("OCL crosswalk source pin or relationship differs")
    registry = json.loads(raw)
    faults = {row["id"]: row for row in registry["bundles"] if row["kind"] == "fault"}
    references: dict[str, dict] = {}
    for entry in authored["references"]:
        code = entry["code"]
        if code in references or code not in faults:
            raise ValueError(f"Duplicate or unknown OCL fault code: {code}")
        fault = faults[code]
        differences = entry["differences"]
        if (
            not isinstance(differences, list)
            or not differences
            or any(not isinstance(value, str) or not value for value in differences)
        ):
            raise ValueError(f"OCL crosswalk requires reviewed differences: {code}")
        references[code] = {
            "id": code,
            "cardId": entry["card"],
            "title": fault["name"],
            "url": f"{pins['repository']}/blob/{commit}/{fault['path']}/card.md",
            "commit": commit,
            "relationship": authored["relationship"],
            "scope": authored["scope"],
            "differences": differences,
        }
    return references


def resolve_references(idea: dict, references: dict[str, dict]) -> list[dict]:
    codes = idea.get("openControlLibrary")
    if codes is None:
        codes = []
    if not isinstance(codes, list) or any(not isinstance(code, str) for code in codes):
        raise ValueError("OCL crosswalk codes must be a list of identifiers")
    if len(codes) != len(set(codes)):
        raise ValueError("Duplicate OCL reference in fault idea")
    result = []
    for code in codes:
        if code not in references or references[code]["cardId"] not in idea["cards"]:
            raise ValueError(f"Unreviewed OCL fault association: {code}")
        result.append(references[code])
    return result
