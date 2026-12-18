"""Installed source/card custody and lazy exact SQL-path availability."""

import hashlib
import json
from pathlib import Path

from .definitions import IDS, selected
from .errors import POLICY, Refusal

BASE = Path(__file__).parent
PROFILES = {"oba-vpacc-postgres-v1": "postgres", "oba-vpacc-duckdb-v1": "duckdb"}


def _object(path):
    try:
        raw = json.loads(path.read_bytes())
    except (OSError, ValueError) as error:
        raise Refusal("invalid_configuration", "/card") from error
    if type(raw) is not dict:
        raise Refusal("invalid_configuration", "/card")
    return raw


def verify():
    lock = _object(BASE / "artifact_lock.json")
    if set(lock) != {"files"}:
        raise Refusal("invalid_configuration", "/card/source")
    files = lock.get("files")
    if type(files) is not dict or any(
        type(k) is not str or type(v) is not str for k, v in files.items()
    ):
        raise Refusal("invalid_configuration", "/card/source")
    actual = {}
    for path in BASE.rglob("*"):
        if "__pycache__" in path.parts:
            continue
        if path.is_symlink():
            raise Refusal("invalid_configuration", "/card/source")
        if path.is_file() and path not in (BASE / "artifact_lock.json", BASE / "_artifact.json"):
            actual[path.relative_to(BASE).as_posix()] = hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
    if actual != files:
        raise Refusal("invalid_configuration", "/card/source")
    provenance = _object(BASE / "source-provenance.json")
    if provenance.get("policyId") != POLICY or provenance.get("ids") != sorted(IDS):
        raise Refusal("invalid_configuration", "/card/source")


def preflight(rule_id, profile):
    selected(rule_id)
    name = rule_id.removeprefix("vpacc.")
    card = _object(BASE / "cards" / (name + ".json"))
    implementations = card.get("implementations")
    if type(implementations) is not dict:
        raise Refusal("invalid_configuration", "/card/implementations")
    capability = implementations.get("sql")
    if type(capability) is not dict:
        raise Refusal("invalid_configuration", "/card/implementations/sql")
    status = capability.get("status")
    if type(status) is not str or status not in ("implemented", "verified"):
        raise NotImplementedError("not_implemented: no native SQL kernel for " + rule_id)
    if card.get("id") != rule_id or card.get("pipeline") != {
        "vpacc": {"policyId": POLICY, "channel": name}
    }:
        raise Refusal("invalid_configuration", "/card/pipeline")
    if (
        capability.get("path") != "packages/sql/vpacc/rules/" + name + ".sql"
        or capability.get("expressible") is not True
    ):
        raise Refusal("invalid_configuration", "/card/implementations/sql")
    if type(profile) is not str or profile not in PROFILES:
        raise Refusal("invalid_configuration", "/profile")
    verify()
    return PROFILES[profile]
