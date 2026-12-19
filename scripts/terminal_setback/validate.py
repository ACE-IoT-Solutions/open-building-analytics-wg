"""Data-only terminal setback card validation, before generic bounds/CSV paths."""

from pathlib import Path
import struct
from typing import Any
from scripts.terminal_setback.data import (
    AUTHORITY,
    INDEX,
    INDEX_SHA,
    MEMBERSHIP,
    OUTPUT,
    PROFILE,
    RULE,
    RULE_DIR,
    SPEC,
    load,
    owned,
    raw,
    records,
)


def exact(value: Any) -> Any:
    if type(value) is float:
        return ("binary64", struct.pack(">d", value).hex())
    if type(value) is dict:
        return ("mapping", [(key, exact(v)) for key, v in value.items()])
    if type(value) is list:
        return ("list", [exact(v) for v in value])
    if type(value) in (str, bool, int, type(None)):
        return (type(value).__name__, value)
    raise ValueError("Unexpected nonliteral metadata")


def checked_card(path: Path, root: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    if path.resolve() != owned(root, RULE_DIR + "card.yaml"):
        raise ValueError("Wrong terminal setback card path")
    card = load(root, RULE_DIR + "card.yaml")
    if card["id"] != RULE or card["pipeline"] != {
        "terminalSetback": dict(
            profileId=PROFILE,
            sourceRuleId="VAV-2",
            outputContractId=OUTPUT,
            sourceContract="terminal-setback/v1/source-profile-contract.json",
            fieldMap="terminal-setback/v1/field-map.json",
        )
    }:
        raise ValueError("Wrong exact terminal setback identity/pipeline")
    rows = records(root)
    if card["workedExample"] != next(
        r["id"] for r in rows if r["minimum"] and r["kind"] == "fault"
    ):
        raise ValueError("Worked example does not resolve to the actual minimum fault case")
    expected_roles = [
        dict(name="terminal_setback_zone_air_temperature", quantityKind="temperature", unit="°C"),
        dict(name="terminal_setback_occupancy_status", quantityKind="opaque-observation", unit="1"),
    ]
    if exact(card["roles"]) != exact(dict(required=expected_roles, optional=[])):
        raise ValueError("Local Source role definitions differ")
    registry = {r["name"]: r for r in load(root, "spec/roles/oba-roles.json")["roles"]}
    for role in expected_roles:
        actual = registry[role["name"]]
        if any(actual[k] != role[k] for k in ("unit", "quantityKind")):
            raise ValueError("Local role/registry mismatch")
    for parameter, name, unit, default in zip(
        card["parameters"],
        ("setbackTemperature", "confirmationSeconds"),
        ("°C", "s"),
        (20.0, 900.0),
    ):
        if (
            parameter["name"] != name
            or parameter["unit"] != unit
            or exact(parameter["default"]) != exact(default)
            or parameter["kind"] != "number"
            or parameter["domain"] != "finite-binary64"
            or parameter["min"] is not None
            or parameter["max"] is not None
        ):
            raise ValueError("Wrong scientific defaults/unit/unbounded domain")
        if not all(
            type(parameter[k]) is str and parameter[k]
            for k in ("label", "description", "defaultSource")
        ):
            raise ValueError("Missing parameter prose/source")
        if parameter["defaultSource"] not in {
            r["id"] for r in load(root, "spec/sources.json")["sources"]
        }:
            raise ValueError("Unknown default source")
    if len(card["parameters"]) != 2:
        raise ValueError("Wrong parameter membership")
    mapping = load(root, SPEC + "field-map.json")["roles"]
    if [
        (r["canonicalRole"], r["canonicalUnit"], r["SourceColumn"], r["SourceUnit"])
        for r in mapping
    ] != [
        (expected_roles[0]["name"], "°C", "zone_air_temperature", "°C"),
        (expected_roles[1]["name"], "1", "occupancy_status", "1"),
    ]:
        raise ValueError("Wrong explicit Source field/unit map")
    contract = load(root, SPEC + "source-profile-contract.json")
    if any(
        contract[key] != value
        for key, value in dict(
            profileId=PROFILE,
            sourceRuleId="VAV-2",
            sourceCommit="16b34032255f76fc4ff527c094c1b63f6f7085bd",
            outputContractId=OUTPUT,
            entry="open_building_analytics.terminal_setback.evaluate_terminal_setback",
        ).items()
    ):
        raise ValueError("Wrong Source parameter/publication contract identity")
    for key, unit, default in [("setback_hi", "°C", 20.0), ("confirm_min", "min", 15.0)]:
        parameter = contract["parameters"][key]
        if parameter["unit"] != unit or exact(parameter["default"]) != exact(default):
            raise ValueError("Source parameter contract differs from frozen scientific defaults")
    authority = load(root, INDEX, INDEX_SHA)
    if (
        contract["publicationFields"]
        != authority["cases"][0]["expectedSourceObserved"]["publishedFields"]
    ):
        raise ValueError("Source full16 publication field membership differs")
    if card["outputs"] != dict(
        kind="terminal-setback-source16-typed-indexed",
        fields=contract["publicationFields"],
        sidecars=authority["cases"][0]["expectedSourceObserved"]["sidecarFields"],
    ):
        raise ValueError("Card full16/typed sidecar contract differs")
    for value in card["implementations"].values():
        if value["status"] != "not_implemented" or value["path"] is not None:
            raise ValueError("Global implementations must remain unavailable")
    cap = card["implementations"]["python"]["profiles"][PROFILE]
    identities = dict(
        schemaVersion="oba-profile-capability-v3",
        profileId=PROFILE,
        authorityId=AUTHORITY,
        outputContractId=OUTPUT,
        conformanceLevel=2,
        seriesSemantics="source-screening-booleans",
    )
    if any(exact(cap[k]) != exact(value) for k, value in identities.items()):
        raise ValueError("Wrong named Source capability identity")
    if set(card["implementations"]["python"]["profiles"]) != {PROFILE}:
        raise ValueError("Unexpected named terminal setback profile")
    reference = cap["membershipManifest"]
    if reference["path"] != MEMBERSHIP:
        raise ValueError("Wrong fixed owned membership path")
    manifest = load(root, MEMBERSHIP, reference["sha256"])
    if any(
        exact(manifest[k]) != exact(v)
        for k, v in dict(
            schemaVersion="oba-terminal-setback-membership-v1",
            profileId=PROFILE,
            authorityId=AUTHORITY,
            outputContractId=OUTPUT,
            conformanceLevel=2,
            seriesSemantics="source-screening-booleans",
        ).items()
    ):
        raise ValueError("Wrong real membership identity")
    if cap["status"] == "not_implemented":
        if cap["path"] is not None or manifest["availability"] != "metadata_only":
            raise ValueError("Wrong unavailable state pairing")
    elif cap["status"] == "implemented":
        if (
            cap["path"]
            != "packages/python/src/open_building_analytics/terminal_setback/__init__.py"
            or manifest["availability"] != "implemented"
            or manifest["nativeQualification"] != "unverified"
        ):
            raise ValueError("Wrong implemented/unverified state pairing")
    else:
        raise ValueError("No verified claim admitted by this source phase")
    expected_cases = [
        dict(ruleId=RULE, caseId=r["id"], kind=r["kind"], minimum=r["minimum"], **r["files"])
        for r in rows
    ]
    if exact(manifest["cases"]) != exact(expected_cases):
        raise ValueError("Real membership differs from exact Source15 resources")
    if load(root, "spec/evaluation-profiles/registry.json")["profiles"][PROFILE] != reference:
        raise ValueError("Profile registry/membership mismatch")
    if {f["kind"] for f in card["figures"]} != {"equipment", "logic", "timing"} or len(
        card["figures"]
    ) != 3:
        raise ValueError("Missing three original figures")
    for figure in card["figures"]:
        descriptor = load(root, RULE_DIR + figure["path"])
        raw(root, RULE_DIR + descriptor["svg"])
        if descriptor["authority"] != "vectors/fault/case.json":
            raise ValueError("Wrong figure teaching authority")
    notes = raw(root, RULE_DIR + "notes.md").decode()
    if any(f"## {n}." not in notes for n in range(1, 15)):
        raise ValueError("Missing fourteen teaching sections")
    raw(root, INDEX, INDEX_SHA)
    return card, rows


def validate_card(path: Path, root: Path) -> list[str]:
    try:
        checked_card(path, root)
    except (OSError, ValueError, KeyError, TypeError, StopIteration) as error:
        return [str(error)]
    return []
