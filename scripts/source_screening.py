"""Immutable six-screen metadata coupling; native arithmetic stays in target packages."""

import json
import math
from pathlib import Path

PROFILE = "openfdd-ahu-screening-postgres-16b34032-v1"
ROOT = Path(__file__).resolve().parents[1]


def definition(card, root=ROOT):
    selected = card["pipeline"].get("sourceScreening")
    if selected is None:
        return None
    if selected.get("id") != PROFILE:
        raise ValueError("Unknown source-screening profile")
    registry = json.loads((root / f"spec/profiles/{PROFILE}/registry.json").read_text())
    for rule in registry["rules"]:
        if rule["sourceRuleId"] == selected.get("sourceRuleId"):
            return json.loads((root / f"spec/profiles/{PROFILE}" / rule["path"]).read_text())
    raise ValueError("Unknown exact screening source ID")


def validate_card(card, root=ROOT):
    try:
        rule = definition(card, root)
    except (OSError, ValueError, KeyError) as error:
        return [str(error)]
    if rule is None:
        return []
    errors = []
    if card["id"] != rule["cardId"] or card["family"] != "openfdd":
        errors.append("Screening identity/family differs from immutable binding")
    if card["specVersion"] != "0.4.0" or card["status"] != "draft":
        errors.append("Screening is readable draft metadata0.4 only")
    if card["roles"] != rule["roles"] or card["parameters"] != rule["parameters"]:
        errors.append("Screening role/parameter bindings differ from immutable registry")
    if card["logic"]["kind"] != "procedural" or card["logic"].get("steps") != rule["steps"]:
        errors.append("Screening requires its exact numbered source procedure")
    if card["math"]["symbols"]:
        errors.append("Screening does not admit expression operands or foreign family symbols")
    paths = {
        "python": "packages/python/src/open_building_analytics/source_screening/public.py",
        "rust": "packages/rust/crates/oba-rules/src/screening_profile.rs",
        "r": "packages/r/R/screening-engine.R",
    }
    from scripts.firstsix_sql_custody import SQL_PATHS, sql_capability

    if card["id"] in SQL_PATHS:
        paths["sql"] = SQL_PATHS[card["id"]]
    for target, capability in card["implementations"].items():
        status = capability["status"]
        if status == "not_implemented":
            if capability["path"] is not None:
                errors.append(f"Unavailable screening {target} requires path:null")
        elif (
            target not in paths
            or status not in {"implemented", "verified"}
            or capability["path"] != paths[target]
        ):
            errors.append(f"Screening {target} lacks the fixed admitted target binding")
        elif target == "sql" and capability != sql_capability(card["id"]):
            errors.append("Screening SQL metadata differs from reviewed six-card admission")

    return errors


def validate_case(card, case, expected, headers, rows, root=ROOT):
    """Validate wrapper identity, binding and array shape without computing outcomes."""
    try:
        rule = definition(card, root)
    except (OSError, ValueError, KeyError) as error:
        return [str(error)]
    if rule is None:
        return []
    errors = []
    binding = case["screeningBinding"]
    mapping = binding["sourceRoleColumns"]
    declared = {r["name"] for kind in ("required", "optional") for r in rule["roles"][kind]}
    required = {r["name"] for r in rule["roles"]["required"]}
    if not required <= set(mapping) or not set(mapping) <= declared:
        errors.append("Screening mapping must cover required roles and no undeclared roles")
    if any(name != column or column not in headers for name, column in mapping.items()):
        errors.append("Screening source-role columns require explicit identity bindings")
    if len(set(mapping.values())) != len(mapping):
        errors.append("Screening role columns must be distinct")
    if "equipment_id" in headers and any(
        row["equipment_id"] != binding["equipmentId"] for row in rows
    ):
        errors.append("Screening equipment labels differ from explicit binding")
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        errors.append("Screening CSV has unequal row width")
    if len(headers) != len(set(headers)) or any(not name for name in headers):
        errors.append("Screening CSV requires unique nonempty headers")
    if expected["profileId"] != PROFILE:
        errors.append("Screening expected profile differs from card")
    source = expected["sourceSummary"]
    fields = set(rule["sourceSummaryFields"])
    if not rows and source is not None:
        errors.append("Empty screening SQL grouping must preserve sourceSummary:null")
    if rows and (not isinstance(source, dict) or set(source) != fields):
        errors.append("Screening source-summary member set differs from exact source")
    if expected["summary"]["faultSeconds"] > expected["summary"]["coveredSeconds"]:
        errors.append("Screening fault held time exceeds source covered time")
    if any(len(expected[key]) != len(rows) for key in ("raw", "confirmed")):
        errors.append("Screening array length differs from original rows")
    poll = case.get("pollSeconds")
    if isinstance(poll, bool) or not isinstance(poll, (int, float)) or not 1 <= poll <= 86400:
        errors.append("Screening declared poll cadence outside OBA bounds")
    values = list(case["params"].values()) + [
        expected["summary"][key] for key in ("faultSeconds", "coveredSeconds", "activeSeconds")
    ]
    for value in values:
        try:
            finite = not isinstance(value, bool) and math.isfinite(value)
        except (TypeError, OverflowError):
            finite = False
        if not finite:
            errors.append("Screening overrides and common counters require finite binary64 numbers")
    return errors
