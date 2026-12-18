"""C6 card/fixture custody, symbolic presentation and static admission only."""

import json
from datetime import timedelta
from pathlib import Path
from typing import Any, cast

import jsonschema
import referencing

from scripts.aircx_clock import (
    ContractError,
    load_zone,
    parse_clock,
    segment,
    unique_midnight,
    utc_from_tick,
)
from scripts.aircx_figures import equipment, process_graph, timing
from scripts.aircx_projection import custody_errors, literal_input
from scripts.aircx_static import inspect_request

POLICY = "oba-aircx-pnnl27338-corrected-v1"
KINDS = {"fault", "healthy", "boundary", "missing", "gap", "irregular", "gate-off"}
LANGUAGES = {"python", "rust", "sql", "r", "axon", "cdl"}


def definition(card, root):
    branch = card.get("pipeline", {}).get("aircx")
    if branch is None:
        return None
    index = json.loads((root / "spec/aircx/registry.json").read_text())
    item = next((v for v in index["conditions"] if v["conditionId"] == card["id"]), None)
    if item is None or branch != {
        "policyId": POLICY,
        "conditionId": card["id"],
        "groupId": item["groupId"],
    }:
        raise ValueError("Unknown or mismatched C6 condition/policy/group")
    return json.loads((root / "spec/aircx" / item["path"]).read_text())


def symbol_errors(card, condition):
    errors = []
    seen = {}
    if card["math"] != condition["metadataPresentation"]["math"]:
        errors.append("C6 math differs from its readonly source-qualified symbolic declaration")
    for item in card["math"]["symbols"]:
        name = item.get("aircxOperand")
        symbol = item["symbol"]
        if symbol in seen and seen[symbol] != name:
            errors.append("Distinct C6 operands share an ambiguous symbol")
        seen[symbol] = name
    return errors


def presentation(card, root):
    try:
        condition = definition(card, root)
    except (ValueError, OSError, KeyError) as error:
        return {
            "expressible": False,
            "reason": str(error),
            "errors": [str(error)],
            "latex": None,
            "latexMatches": False,
            "graph": None,
        }
    assert condition is not None
    errors = symbol_errors(card, condition)
    if card["logic"] != condition["metadataPresentation"]["logic"]:
        errors.append("C6 procedural steps differ from the readonly policy declaration")
    return {
        "expressible": False,
        "reason": card["logic"]["cdlReason"],
        "errors": errors,
        "latex": card["math"]["latex"],
        "latexMatches": not errors,
        "graph": process_graph(condition),
    }


def schema_errors(root, filename, value):
    resources = []
    for path in (root / "spec").glob("aircx-*.schema.json"):
        schema = json.loads(path.read_text())
        resource = referencing.Resource.from_contents(schema)
        resources.extend([(schema["$id"], resource), (path.name, resource)])
    registry = referencing.Registry().with_resources(resources)
    schema = json.loads((root / "spec" / filename).read_text())
    concrete = cast(Any, jsonschema.validators.validator_for(schema))
    return [
        f"/{'/'.join(segment(k) for k in error.absolute_path)}: {error.message}"
        for error in concrete(schema, registry=registry).iter_errors(value)
    ]


def _expected_clock_errors(envelope, table, binding):
    ticks = {parse_clock(row, f"/input/rows/{i}") for i, row in enumerate(table["rows"])}
    errors = []
    for record in envelope["completedRecords"]:
        if int(record["emittedAtMicros"]) not in ticks:
            errors.append("C6 completion is not an actual original observation")
        bounds = record["bounds"]
        if bounds:
            first, last = int(bounds["firstSampleMicros"]), int(bounds["lastSampleMicros"])
            if (
                first not in ticks
                or last not in ticks
                or last - first != int(bounds["spanMicroseconds"])
            ):
                errors.append("C6 record bounds are not exact original clock coordinates")
        calendar = record["calendar"]
        if calendar:
            zone = load_zone(binding["reportingTimezone"])
            start, end = int(calendar["startMidnightMicros"]), int(calendar["endMidnightMicros"])
            day = utc_from_tick(start, "/calendar").astimezone(zone).date()
            if (
                calendar["timezone"] != binding["reportingTimezone"]
                or calendar["localDate"] != day.isoformat()
            ):
                errors.append("C6 date/timezone labels differ from exact calendar bounds")
            if (
                unique_midnight(day, zone, "/calendar") != start
                or unique_midnight(day + timedelta(days=1), zone, "/calendar") != end
            ):
                errors.append("C6 local-date bounds differ from pinned calendar")
    return errors


def validate_aircx(card_path: Path, root: Path):
    card = json.loads(card_path.read_text())
    errors = []
    try:
        condition = definition(card, root)
    except (OSError, ValueError, KeyError) as error:
        return [str(error)]
    if condition is None:
        return []
    declaration = condition["metadataPresentation"]
    for field in ("roles", "parameters", "logic", "math"):
        if card[field] != declaration[field]:
            errors.append(f"C6 {field} differs from readonly declaration")
    errors.extend(symbol_errors(card, condition))
    native_paths = {
        "python": "packages/python/src/open_building_analytics/aircx/__init__.py",
        "rust": "packages/rust/crates/oba-rules/src/aircx/mod.rs",
        "r": "packages/r/R/aircx-api.R",
        "sql": "packages/sql/aircx/rules/" + condition["conditionId"][6:] + ".sql",
    }
    if card["status"] != "draft":
        errors.append("C6 content remains draft")
    for lang in LANGUAGES:
        item = card["implementations"][lang]
        if item["status"] in {"implemented", "verified"}:
            if lang not in native_paths or item["path"] != native_paths[lang]:
                errors.append(f"C6 native path is not admitted for {lang}")
        elif item["status"] != "not_implemented" or item["path"] is not None:
            errors.append(f"C6 unavailable capability is invalid for {lang}")
    sources = {s["id"] for s in json.loads((root / "spec/sources.json").read_text())["sources"]}
    roles = {
        r["name"]: r for r in json.loads((root / "spec/roles/oba-roles.json").read_text())["roles"]
    }
    for source in card["sources"]:
        if source["id"] not in sources:
            errors.append("C6 source ID is absent from source registry")
    for role in card["roles"]["required"] + card["roles"]["optional"]:
        if role["name"] not in roles or role["unit"] != roles[role["name"]]["unit"]:
            errors.append("C6 role/unit differs from qualified registry")
    errors.extend(custody_errors(card_path, root))
    kinds = set()
    case_ids = set()
    for path in sorted(card_path.parent.glob("vectors/*/case.json")):
        case = json.loads(path.read_text())
        expected = json.loads((path.parent / "expected.json").read_text())
        current = schema_errors(root, "aircx-vector-case.schema.json", case) + schema_errors(
            root, "aircx-vector-expected.schema.json", expected
        )
        if current:
            errors.extend(f"{path.parent.name}: {e}" for e in current)
            continue
        kinds.add(case["kind"])
        if (
            case["id"] in case_ids
            or case["id"] != path.parent.name
            or case["conditionId"] != card["id"]
        ):
            errors.append("C6 duplicate/mismatched case identity")
        case_ids.add(case["id"])
        try:
            table = literal_input(case)
            inspected = inspect_request(card["id"], case["binding"], table, case["parameters"])
            envelope = expected["envelope"]
            if envelope["parameterEvidence"] != inspected["resolvedParameters"]["evidence"]:
                errors.append(f"{case['id']}: static parameter evidence differs")
            if envelope["inputCount"] != len(table["rows"]) or sum(
                v["repeat"] for v in expected["observationBlocks"]
            ) != len(table["rows"]):
                errors.append(f"{case['id']}: literal/RLE cardinality differs")
            if (
                envelope["profileId"],
                envelope["conditionId"],
                envelope["groupId"],
                envelope["equipmentId"],
            ) != (POLICY, card["id"], condition["groupId"], case["binding"]["equipmentId"]):
                errors.append(f"{case['id']}: expected context identity differs")
            errors.extend(_expected_clock_errors(envelope, table, case["binding"]))
        except (ContractError, ValueError, KeyError) as error:
            errors.append(f"{case['id']}: static admission: {error}")
    if not KINDS <= kinds:
        errors.append("C6 seven minimum kinds are not all present")
    if card["workedExample"] not in case_ids:
        errors.append("C6 worked example is absent")
    figure_paths = [
        {"kind": kind, "path": f"figures/{kind}.json"} for kind in ("equipment", "logic", "timing")
    ]
    if card["figures"] != figure_paths:
        errors.append("C6 figure paths differ from the fixed owned figure set")
    elif card["workedExample"] in case_ids:
        worked = card_path.parent / "vectors" / card["workedExample"]
        example = {
            "case": json.loads((worked / "case.json").read_text()),
            "expected": json.loads((worked / "expected.json").read_text()),
        }
        declared = {
            "equipment": equipment(card, condition),
            "logic": presentation(card, root),
            "timing": timing(card, example),
        }
        for figure in figure_paths:
            target = card_path.parent / figure["path"]
            try:
                if json.loads(target.read_text()) != declared[figure["kind"]]:
                    errors.append(
                        f"C6 {figure['kind']} figure differs from readonly declaration/hand evidence"
                    )
            except (OSError, ValueError) as error:
                errors.append(f"C6 missing/malformed {figure['kind']} figure: {error}")
    return errors
