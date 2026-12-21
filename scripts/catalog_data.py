"""Build browse metadata from cards and freshly checked conformance evidence only."""

import hashlib
import json
from pathlib import Path
import subprocess
from typing import Any

from conformance.build_matrix import build_matrix, load_reports
from conformance.profiles import load_profile_reports
from scripts.crosswalk_data import related_card_ids
from scripts.utility_si_presentation import case_record as utility_case
from scripts.vpacc_fixture import input_filename
from scripts.reset_trim_presentation import catalog_case
from scripts.kb.equipment_discovery import EquipmentDiscovery
from scripts.kb.point_requirements import PointRequirements


def encoded(value: Any) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def source_record(root: Path, path: Path, site: dict[str, Any]) -> dict[str, Any]:
    relative = path.relative_to(root).as_posix()
    commit = subprocess.run(
        ["git", "log", "-1", "--format=%H", "--", relative],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    pinned = subprocess.run(
        ["git", "show", f"{commit.stdout.strip() or 'HEAD'}:{relative}"],
        cwd=root,
        capture_output=True,
        check=False,
    )
    exact = (
        commit.stdout.strip()
        if commit.returncode == 0
        and commit.stdout.strip()
        and pinned.returncode == 0
        and pinned.stdout == path.read_bytes()
        else None
    )
    return {
        "path": relative,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "commit": exact,
        "url": f"{site['sourceRepository']}/blob/{exact or 'main'}/{relative}",
    }


def build_catalog(root: Path, matrix: dict[str, Any] | None = None):
    site = json.loads((root / "web/site.json").read_text())
    equipment = EquipmentDiscovery(root)
    points = PointRequirements(root, equipment.graph)
    if matrix is None:
        matrix = build_matrix(
            load_reports(sorted((root / "conformance/results").glob("*.json")), root=root),
            root=root,
            profile_reports=load_profile_reports(
                sorted((root / "conformance/profile-results").glob("*.json")), root
            ),
        )
        # Retain the recorded matrix build provenance when its evidence is still fresh.
        previous = root / "web/public/conformance.json"
        if previous.exists():
            stored = json.loads(previous.read_text())
            keys = [
                "specVersion",
                "corpusDigest",
                "implementationDigests",
                "languages",
                "rules",
                "upstream",
            ]
            if all(stored.get(key) == matrix.get(key) for key in keys):
                matrix = stored
    rows = {row["id"]: row for row in matrix["rules"]}
    registry = json.loads((root / "spec/roles/oba-roles.json").read_text())["roles"]
    roles = {r["name"]: r for r in registry}
    crosswalk = json.loads((root / "rules/crosswalk.yaml").read_text())
    family_notes = {
        f["id"]: f for f in json.loads((root / "web/src/data/families.json").read_text())
    }
    entries = []
    seen = set()
    assets: dict[str, bytes] = {}
    families: dict[str, dict[str, Any]] = {}
    for path in sorted((root / "rules").rglob("card.yaml")):
        card = json.loads(path.read_text())
        identifier = card["id"]
        if identifier in seen:
            raise ValueError(f"Duplicate catalog rule ID: {identifier}")
        seen.add(identifier)
        row = rows.get(identifier)
        if row is None or row["revision"] != card["revision"] or row["status"] != card["status"]:
            raise ValueError(f"{identifier}: matrix/card identity mismatch")
        required = [r["name"] for r in card["roles"]["required"]]
        if any(role not in roles for role in required):
            raise ValueError(f"{identifier}: required role is not in the role registry")
        cases = []
        for case_path in sorted(path.parent.glob("vectors/*/case.json")):
            if "terminalSetback" in card["pipeline"]:
                continue  # Dedicated exact typed JSON, never generic CSV.
            if "zoneComfort" in card["pipeline"]:
                continue  # Dedicated typed links; no generic CSV/title access.
            if "utilitySIAggregate" in card["pipeline"]:
                cases.append(utility_case(case_path, identifier))
                continue
            if "resetTrim" in card["pipeline"]:
                cases.append(catalog_case(case_path, identifier))
                continue
            case = json.loads(case_path.read_text())
            prefix = f"../vectors/{identifier}/{case_path.parent.name}"
            cases.append(
                {
                    "id": case["id"],
                    "kind": case["kind"],
                    "title": case["title"],
                    "basis": case["basis"],
                    **({"inputFormat": "embedded-json-rle"} if "aircx" in card["pipeline"] else {}),
                    **({"inputFormat": "vpacc-typed-rows-v1"} if "typedInput" in case else {}),
                    "links": {
                        "case": prefix + "/case.json",
                        "input": prefix
                        + (
                            "/case.json#/input"
                            if "aircx" in card["pipeline"]
                            else "/" + input_filename(case)
                        ),
                        "expected": prefix + "/expected.json",
                    },
                }
            )
        if "terminalSetback" in card["pipeline"]:
            from scripts.terminal_setback.presentation import catalog_cases as setback_cases

            cases = setback_cases(root, path)
        if "zoneComfort" in card["pipeline"]:
            from scripts.zone_comfort.presentation import catalog_cases

            cases = catalog_cases(root, path)
        entry = {
            key: card[key]
            for key in [
                "id",
                "title",
                "family",
                "category",
                "equipment",
                "summary",
                "revision",
                "status",
            ]
        }
        entry.update(
            **equipment.rule_metadata(card["equipment"]),
            pointRequirements=points.for_roles(
                [*required, *[role["name"] for role in card["roles"]["optional"]]]
            ),
            requiredRoles=required,
            optionalRoles=[role["name"] for role in card["roles"]["optional"]],
            **(
                {
                    "relatedInputs": {
                        "kind": "multi-relation",
                        "headerMatchSufficient": False,
                        "relations": [
                            "history",
                            "utility_interval"
                            if identifier.endswith("interval")
                            else "utility_monthly",
                        ],
                        "note": "History roles are optional; utility tables, scope, units and temporal bindings require separate review.",
                    }
                }
                if "utilitySIAggregate" in card["pipeline"]
                else {}
            ),
            **(
                {
                    "relatedInputs": {
                        "kind": "multi-relation",
                        "headerMatchSufficient": False,
                        "relations": [
                            "zone_frame",
                            "commissioned_binding",
                            "occupancy_or_calendar",
                            "optional_weather_frame",
                        ],
                        "note": "Headers alone cannot qualify native logical bindings, units/carriers, conditional occupancy or optional weather. Missing RH roles do not establish comfort.",
                    }
                }
                if "zoneComfort" in card["pipeline"]
                else {}
            ),
            **(
                {
                    "relatedInputs": {
                        "kind": "multi-relation",
                        "headerMatchSufficient": False,
                        "relations": ["own_zone_frame", "explicit_occupancy", "Source_context"],
                        "note": "Headers alone do not establish own-zone binding, opaque occupancy, actual units/clock or Source kwargs.",
                    }
                }
                if "terminalSetback" in card["pipeline"]
                else {}
            ),
            faultIdeas=[
                idea["faultIdea"]
                for idea in crosswalk
                if identifier in related_card_ids(idea, rows)
            ],
            verification=row["languages"],
            verifiedLanguages=[
                lang
                for lang in matrix["languages"]
                if row["languages"][lang]["status"] == "verified"
            ],
            browserExampleDeclared=bool(
                cases
                and card["implementations"]["rust"]["path"]
                and card["implementations"]["rust"]["status"] != "not_implemented"
            ),
            vectorCount=len(cases),
            source=source_record(root, path, site),
            links={
                "page": f"./#rules/{identifier}",
                "definition": f"./rules/{identifier}.json",
                "vectors": f"./rule-vectors/{identifier}.json",
                "family": f"./#families/{card['family']}",
            },
        )
        entries.append(entry)
        assets[f"rules/{identifier}.json"] = path.read_bytes()
        assets[f"rule-vectors/{identifier}.json"] = encoded(
            {"ruleId": identifier, "vectors": cases}
        )
        family = card["family"]
        if family not in family_notes:
            raise ValueError(f"{family}: add original family scope/limits before publishing")
        if family not in families:
            families[family] = {**family_notes[family], "ruleIds": [], "sourceIds": []}
        families[family]["ruleIds"].append(identifier)
        families[family]["sourceIds"] = sorted(
            set(families[family]["sourceIds"]) | {s["id"] for s in card["sources"]}
        )
    used_roles = sorted(
        {name for entry in entries for name in [*entry["requiredRoles"], *entry["optionalRoles"]]}
    )
    source_registry = json.loads((root / "spec/sources.json").read_text())["sources"]
    used_sources = {source for family in families.values() for source in family["sourceIds"]}
    if used_sources - {source["id"] for source in source_registry}:
        raise ValueError("A family source is absent from the source register")
    catalog: dict[str, Any] = {
        "schemaVersion": "1.1.0",
        "specVersion": matrix["specVersion"],
        "title": site["title"],
        "links": {
            "catalog": "./rules.json",
            "spec": "./spec/index.json",
            "capabilities": "./capabilities.json",
            "guide": "./agent-guide.html",
            "schema": "./schemas/catalog.schema.json",
            "conformance": "./conformance.json",
            "sources": "./sources.json",
            "roles": "./roles.json",
            "provenance": "./catalog-provenance.json",
            "equipment": "./equipment.json",
            "equipmentGraph": "./equipment.ttl",
            "inputShapes": "./input-requirements.ttl",
            "equipmentShapes": "./equipment-profiles.ttl",
        },
        "provenance": {
            key: matrix[key]
            for key in [
                "buildCommit",
                "worktreeDirty",
                "corpusDigest",
                "implementationDigests",
                "upstream",
            ]
        },
        "languages": matrix["languages"],
        "families": list(families.values()),
        "roles": [
            {"name": name, "unit": roles[name]["unit"], "quantityKind": roles[name]["quantityKind"]}
            for name in used_roles
        ],
        "sources": [s for s in source_registry if s["id"] in used_sources],
        "rules": entries,
        "equipmentVocabulary": equipment.vocabulary(),
        "pointVocabulary": points.vocabulary(),
    }
    assets["equipment.json"] = encoded(catalog["equipmentVocabulary"])
    assets["equipment.ttl"] = equipment.turtle(entries, site["canonicalUrl"]).encode()
    assets["equipment-profiles.ttl"] = (root / "spec/ontology/equipment-profiles.ttl").read_bytes()
    assets["input-requirements.ttl"] = points.turtle().encode()
    assets["rules.json"] = encoded(catalog)
    assets["conformance.json"] = encoded(matrix)
    assets["roles.json"] = (root / "spec/roles/oba-roles.json").read_bytes()
    assets["sources.json"] = (root / "spec/sources.json").read_bytes()
    assets["catalog-provenance.json"] = encoded(
        {
            **catalog["provenance"],
            "specVersion": catalog["specVersion"],
            "cards": [{"id": e["id"], **e["source"]} for e in entries],
        }
    )
    return catalog, assets, site
