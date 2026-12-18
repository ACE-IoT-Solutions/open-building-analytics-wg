"""Portable spec/card/fixture validation; historical custody is a separate required audit."""

import csv
import hashlib
import json
from pathlib import Path

from scripts.r12_schema_admission import R12_PATHS
from scripts.source_sql_custody import PATHS as SQL_PATHS
from typing import Any, cast

import jsonschema

PROFILE = "openfdd-economizer-postgres-16b34032-v1"
EVIDENCE = "docs/evidence/openfdd-economizer-metadata-20261215"
KINDS = {"healthy", "fault", "boundary", "missing", "gap", "gate_off", "irregular"}


def validate_economizer(path: Path, root: Path) -> list[str]:
    card = json.loads(path.read_text())
    registry = json.loads((root / f"spec/profiles/{PROFILE}/registry.json").read_text())
    definitions = [r for r in registry["rules"] if r["cardId"] == card["id"]]
    if len(definitions) != 1:
        return ["Unknown fixed economizer identity"]
    rule, errors = definitions[0], []
    selected = {
        "profileId": PROFILE,
        "sourceId": rule["sourceId"],
        "pollSecondsParameter": "pollSeconds",
    }
    if card["pipeline"] != {"economizerScreening": selected}:
        errors.append("Pipeline differs from fixed metadata identity")
    for field in ("roles", "parameters"):
        if card[field] != rule[field]:
            errors.append(f"{field} differ from frozen definition")
    if card["logic"]["kind"] != "procedural" or card["logic"]["steps"] != rule["steps"]:
        errors.append("Procedure differs from frozen definition")
    presentation = json.loads(
        (
            root / f"spec/profiles/{PROFILE}/presentation" / f"{rule['sourceId'].lower()}.json"
        ).read_text()
    )
    if card["math"] != presentation["math"]:
        errors.append("Math differs from the read-only source presentation")
    role_units = {r["name"]: r["unit"] for group in card["roles"].values() for r in group}
    parameter_units = {p["name"]: p["unit"] for p in card["parameters"]}
    for symbol in card["math"]["symbols"]:
        for key, units in (("role", role_units), ("parameter", parameter_units)):
            if key in symbol and units.get(symbol[key]) != symbol["unit"]:
                errors.append("Presentation symbol reference/unit differs from declared input")
    native_paths = {
        "python": "packages/python/src/open_building_analytics/economizer_screening/public.py",
        "rust": "packages/rust/crates/oba-rules/src/economizer_screening/mod.rs",
    }
    if card["id"] in R12_PATHS:
        native_paths["r"] = R12_PATHS[card["id"]]
    if card["id"] in SQL_PATHS:
        native_paths["sql"] = SQL_PATHS[card["id"]]
    for language, cap in card["implementations"].items():
        unavailable = cap["path"] is None and cap["status"] == "not_implemented"
        admitted = (
            language in native_paths
            and cap["path"] == native_paths[language]
            and cap["status"] == "implemented"
        )
        if not (unavailable or admitted):
            errors.append(f"{language} capability differs from admitted paths")
    role_defs = {
        r["name"]: r for r in json.loads((root / "spec/roles/oba-roles.json").read_text())["roles"]
    }
    declared = {r["name"] for group in card["roles"].values() for r in group}
    required = {r["name"] for r in card["roles"]["required"]}
    for group in card["roles"].values():
        for role in group:
            if role["name"] not in role_defs or role["unit"] != role_defs[role["name"]]["unit"]:
                errors.append("Unknown role or unit mismatch")
    if len(declared) != sum(map(len, card["roles"].values())):
        errors.append("Required-wins dedup was not preserved")
    validators = {
        name: cast(Any, jsonschema.Draft202012Validator)(
            json.loads((root / f"spec/economizer-{name}.schema.json").read_text())
        )
        for name in ("case", "expected")
    }
    corpus = json.loads(
        (
            root / f"spec/profiles/{PROFILE}/corpus-pins" / f"{rule['sourceId'].lower()}.json"
        ).read_text()
    )
    if corpus["cardId"] != card["id"]:
        errors.append("Portable corpus identity differs")
    entries = {entry["id"]: entry for entry in corpus["cases"]}
    kinds, ids = set(), set()
    for case_path in sorted(path.parent.glob("vectors/*/case.json")):
        case = json.loads(case_path.read_text())
        expected = json.loads(case_path.with_name("expected.json").read_text())
        for name, value in (("case", case), ("expected", expected)):
            errors.extend(
                f"{case_path.parent.name}/{name}: {e.message}"
                for e in validators[name].iter_errors(value)
            )
        if case["id"] in ids or case["id"] != case_path.parent.name:
            errors.append("Invalid/duplicate vector identity")
        ids.add(case["id"])
        kinds.add(case["kind"])
        if case["ruleId"] != card["id"]:
            errors.append("Case rule identity differs")
        entry = entries.get(case_path.parent.name)
        if entry is None:
            errors.append("Case lacks immutable portable corpus pins")
            continue
        files = {p.name for p in case_path.parent.iterdir() if p.is_file()}
        if files != set(entry["files"]):
            errors.append("Fixture file inventory differs from portable corpus")
        for filename, expected_hash in entry["files"].items():
            target = case_path.parent / filename
            if (
                not target.is_file()
                or hashlib.sha256(target.read_bytes()).hexdigest() != expected_hash
            ):
                errors.append(f"Changed immutable fixture bytes: {target.name}")
        binding = case["economizerBinding"]
        mapping = binding["sourceRoleColumns"]
        if not required <= set(mapping) or not set(mapping) <= declared:
            errors.append("Binding requires all required roles and declared optional roles")
        if any(role != column for role, column in mapping.items()):
            errors.append("Identity role mapping required")
        with case_path.with_name("input.csv").open(newline="") as stream:
            reader = csv.DictReader(stream)
            rows, headers = list(reader), reader.fieldnames or []
        if not set(mapping.values()) <= set(headers):
            errors.append("Mapped role column missing")
        if "equipment_id" in headers and any(
            row["equipment_id"] != binding["equipmentId"] for row in rows
        ):
            errors.append("Equipment labels differ from binding")
        if (
            "weatherAssociation" in binding
            and binding["weatherAssociation"]["historyEquipmentId"] != binding["equipmentId"]
        ):
            errors.append("Weather association differs from equipment")
        if "error" not in expected and any(
            len(expected[key]) != len(rows) for key in ("raw", "confirmed")
        ):
            errors.append("Expected array shape differs from literal history")
    if KINDS - kinds:
        errors.append(f"Missing minimum kinds: {sorted(KINDS - kinds)}")
    if ids != set(entries):
        errors.append("Fixture identities differ from portable corpus")
    if len(ids) != rule["vectors"] or card["workedExample"] not in ids:
        errors.append("Vector count/worked example differs")
    return errors
