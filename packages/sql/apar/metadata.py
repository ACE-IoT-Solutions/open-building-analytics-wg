"""Availability-first installed APAR metadata, with no checkout fallback."""

import hashlib
import json
from pathlib import Path
from typing import Any

from .values import fail

BASE = Path(__file__).parent
IDS = tuple(f"apar.r{number:02}" for number in range(1, 29))
PROFILES = {"oba-apar-postgres-v1": "postgres", "oba-apar-duckdb-v1": "duckdb"}


def read_json(path) -> Any:
    try:
        return json.loads(path.read_bytes())
    except (OSError, ValueError):
        fail("/card", "Installed APAR metadata is absent or malformed")


def payload_paths():
    if any(path.is_symlink() for path in BASE.rglob("*")):
        fail("/card", "Installed APAR payload contains a symbolic link")
    excluded = {BASE / "_artifact.json", BASE / "artifact_lock.json"}
    return {
        path.relative_to(BASE).as_posix(): path
        for path in BASE.rglob("*")
        if path.is_file()
        and path not in excluded
        and not (path.suffix == ".pyc" and "__pycache__" in path.relative_to(BASE).parts)
    }


def verify():
    lock = read_json(BASE / "artifact_lock.json")
    if type(lock) is not dict or set(lock) != {"manifestSha256"}:
        fail("/card", "Installed APAR artifact lock is malformed")
    if type(lock["manifestSha256"]) is not str:
        fail("/card", "Installed APAR artifact lock requires a hash string")
    path = BASE / "_artifact.json"
    try:
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != lock["manifestSha256"]:
            fail("/card", "Installed APAR artifact manifest differs")
        manifest = json.loads(raw)
        files = manifest["files"]
        actual = payload_paths()
        if type(files) is not dict or files.keys() != actual.keys():
            fail("/card", "Installed APAR payload membership differs")
        for name, member in actual.items():
            if (
                member.is_symlink()
                or hashlib.sha256(member.read_bytes()).hexdigest() != files[name]
            ):
                fail("/card", "Installed APAR payload bytes differ")
    except (OSError, ValueError, KeyError, TypeError):
        fail("/card", "Installed APAR artifact closure is invalid")


def preflight(selected, profile):
    if type(selected) is not str or selected not in IDS:
        fail("/ruleId", "Unknown APAR selector", "unknown_rule")
    number = IDS.index(selected) + 1
    card = read_json(BASE / "cards" / f"r{number:02}.json")
    implementations = card.get("implementations") if type(card) is dict else None
    capability = implementations.get("sql") if type(implementations) is dict else None
    if type(capability) is not dict or capability.get("status") not in (
        "implemented",
        "verified",
    ):
        return fail("/ruleId", "Native APAR SQL is unavailable", "not_implemented")
    pipeline = card.get("pipeline")
    selection = pipeline.get("apar") if type(pipeline) is dict else None
    if (
        type(selection) is not dict
        or selection != {"policyId": "oba-apar-table-v1", "ruleNumber": number}
        or type(selection.get("ruleNumber")) is not int
        or card.get("id") != selected
        or card.get("family") != "apar"
        or capability.get("path") != f"packages/sql/apar/rules/r{number:02}.sql"
        or capability.get("expressible") is not True
        or capability.get("reason") is not None
    ):
        fail("/card", "Installed APAR card binding is inconsistent")
    verify()
    if type(profile) is not str or profile not in PROFILES:
        fail("/profileId", "An explicit APAR SQL backend profile is required")
    registry = read_json(BASE / "registry.json")
    if type(registry) is not dict or type(registry.get("rules")) is not list:
        fail("/card", "Installed APAR registry is malformed")
    rules = [
        rule for rule in registry["rules"] if type(rule) is dict and rule.get("cardId") == selected
    ]
    if len(rules) != 1 or rules[0].get("ruleNumber") != number:
        fail("/card", "Installed APAR registry identity differs")
    return card, rules[0], PROFILES[profile]
