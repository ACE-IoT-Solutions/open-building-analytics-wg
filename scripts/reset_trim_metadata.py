"""Validate the dedicated RESET/TRIM metadata batch without evaluating any rule."""

import hashlib
import json
from pathlib import Path

from scripts.r12_schema_admission import R12_PATHS
from scripts.source_sql_custody import PATHS as SQL_PATHS

PROFILE = "openfdd-reset-trim-pg17.12-fixed-v1"
EVIDENCE = "docs/evidence/openfdd-reset-trim-authority-20261215"
KINDS = {"healthy", "fault", "boundary", "missing", "gap", "gate-off", "irregular"}


def validate_reset_trim(path: Path, root: Path) -> list[str]:
    card = json.loads(path.read_text())
    identities = {"openfdd.reset-1": "RESET-1", "openfdd.trim-1": "TRIM-1"}
    source = identities.get(card["id"])
    if source is None:
        return ["Unknown dedicated canonical identity"]
    short = source.lower()
    profile = root / "spec/profiles" / PROFILE
    definition = json.loads((profile / f"{short}.json").read_text())
    errors = []
    if card["pipeline"] != {"resetTrim": {"profileId": PROFILE, "sourceId": source}}:
        errors.append("Fixed profile/source/canonical identity mismatch")
    for key, value in definition.items():
        if card[key] != value:
            errors.append(f"{key} differs from frozen source-derived definition")
    native = {
        "python": "packages/python/src/open_building_analytics/reset_trim/public.py",
        "rust": "packages/rust/crates/oba-rules/src/reset_trim/mod.rs",
    }
    if card["id"] in R12_PATHS:
        native["r"] = R12_PATHS[card["id"]]
    if card["id"] in SQL_PATHS:
        native["sql"] = SQL_PATHS[card["id"]]
    for language, capability in card["implementations"].items():
        unavailable = capability["path"] is None and capability["status"] == "not_implemented"
        implemented = (
            language in native
            and capability["path"] == native[language]
            and capability["status"] == "implemented"
        )
        if not (unavailable or implemented):
            errors.append(f"{language}: unsupported native capability or implementation path")
    roles = {
        r["name"]: r for r in json.loads((root / "spec/roles/oba-roles.json").read_text())["roles"]
    }
    declared = [r for group in card["roles"].values() for r in group]
    if len({r["name"] for r in declared}) != len(declared):
        errors.append("Duplicate physical role declaration")
    for role in declared:
        canonical = roles.get(role["name"], {})
        if any(role.get(key) != canonical.get(key) for key in ("unit", "quantityKind")):
            errors.append(f"Physical role/unit differs from registry: {role['name']}")
    parameters = {p["name"]: p for p in card["parameters"]}
    role_units = {r["name"]: r["unit"] for r in declared}
    for symbol in card["math"]["symbols"]:
        key = symbol.get("role")
        if key is not None and role_units.get(key) != symbol["unit"]:
            errors.append("Math role/unit mismatch")
        key = symbol.get("parameter")
        if key is not None and parameters.get(key, {}).get("unit") != symbol["unit"]:
            errors.append("Math parameter/unit mismatch")
    for parameter in parameters.values():
        if not parameter["min"] <= parameter["default"] <= parameter["max"]:
            errors.append("Source control default outside inclusive bounds")
    corpus = json.loads((profile / f"{short}-corpus.json").read_text())
    pins = {entry["id"]: entry for entry in corpus["cases"]}
    found, kinds = set(), set()
    for case_path in sorted(path.parent.glob("vectors/*/case.json")):
        name = case_path.parent.name
        found.add(name)
        pin = pins.get(name)
        if pin is None:
            errors.append(f"Unpinned literal hand case: {name}")
            continue
        if pin["path"] != case_path.relative_to(root).as_posix():
            errors.append(f"Literal path differs: {name}")
        if hashlib.sha256(case_path.read_bytes()).hexdigest() != pin["sha256"]:
            errors.append(f"Literal hand bytes changed: {name}")
        case = json.loads(case_path.read_text())
        kinds.add(case["kind"])
        if (
            case["case_id"] != name
            or case["request"]["rule_id"] != source
            or case["request"]["profile_id"] != PROFILE
            or pin["ruleId"] != card["id"]
            or pin["kind"] != case["kind"]
        ):
            errors.append(f"Literal hand identity differs: {name}")
        if {p.name for p in case_path.parent.iterdir()} != {"case.json"}:
            errors.append(f"Unexpected literal vector members: {name}")
    if found != set(pins):
        errors.append("Literal hand membership differs from complete frozen corpus")
    if KINDS - kinds:
        errors.append(f"Missing minimum kinds: {sorted(KINDS - kinds)}")
    if card["workedExample"] not in found:
        errors.append("Worked example is not a literal hand case")
    return errors


def validate_custody(root: Path) -> list[str]:
    """Verify exact source and hand records without importing their private tools."""
    errors = []
    for filename in ("custody.json", "hand-custody.json", "source-identity-erratum-pins.json"):
        custody = json.loads((root / EVIDENCE / filename).read_text())
        for pin in custody["files"]:
            path = root / pin["path"]
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != pin["sha256"]:
                errors.append(f"Changed preserved authority: {pin['path']}")
    return errors
