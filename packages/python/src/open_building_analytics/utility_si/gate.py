"""Card/resource-bound named SQL gate. Caller never supplies a root/profile descriptor."""

import hashlib
import json
from pathlib import Path
from typing import NoReturn

from ._identity import METADATA_SHA256
from .constants import CONTRACT_SHA256, PROFILE, RULES
from .errors import UtilitySIError

ROOT = Path(__file__).absolute().parent


def invalid() -> NoReturn:
    raise UtilitySIError("invalid_configuration", "/card", "Invalid owned utility SI artifact")


def read(name, bundled=False):
    relative = Path(name)
    if relative.is_absolute() or ".." in relative.parts:
        invalid()
    path = ROOT / "bundle" / relative if bundled else ROOT / relative
    for part in (path, *path.parents):
        if part.is_symlink():
            invalid()
    try:
        if not path.is_file():
            invalid()
        return path.read_bytes()
    except OSError:
        invalid()


def decoded(raw):
    try:
        value = json.loads(raw)
    except (ValueError, UnicodeDecodeError):
        return invalid()
    if type(value) is not dict:
        invalid()
    return value


def preflight(rule):
    if type(rule) is not str or rule not in RULES:
        raise UtilitySIError("not_implemented", "/ruleId", "Unknown utility SI rule")
    raw = read("artifact.json")
    if hashlib.sha256(raw).hexdigest() != METADATA_SHA256:
        invalid()
    meta = decoded(raw)
    if meta == {
        "schemaVersion": "oba-utility-si-source-unavailable-v1",
        "profileId": PROFILE,
        "registered": False,
    }:
        raise UtilitySIError(
            "not_implemented", "/ruleId", "Utility SI source has not been assembled"
        )
    required = {
        "schemaVersion",
        "profileId",
        "registered",
        "contractSha256",
        "cards",
        "membershipManifest",
        "members",
    }
    if (
        set(meta) != required
        or meta["schemaVersion"] != "oba-utility-si-card-bound-artifact-v1"
        or meta["profileId"] != PROFILE
    ):
        invalid()
    contract_raw = read("source/contract.json")
    if (
        hashlib.sha256(contract_raw).hexdigest() != CONTRACT_SHA256
        or meta["contractSha256"] != CONTRACT_SHA256
    ):
        invalid()
    contract = decoded(contract_raw)
    if (
        meta["cards"] != contract["cards"]
        or meta["membershipManifest"] != contract["membershipManifest"]
    ):
        invalid()
    if type(meta["members"]) is not dict or type(meta["registered"]) is not bool:
        invalid()
    resources = {}
    bodies = {}
    for name, row in meta["members"].items():
        if (
            type(row) is not dict
            or set(row) != {"sha256", "bytes", "location"}
            or row["location"] not in {"code", "bundle"}
        ):
            invalid()
        data = read(name, row["location"] == "bundle")
        if len(data) != row["bytes"] or hashlib.sha256(data).hexdigest() != row["sha256"]:
            invalid()
        bodies[name] = data
        if name.startswith("packages/sql/utility_si/") and name.endswith(".sql"):
            try:
                resources[name.removeprefix("packages/sql/utility_si/")] = data.decode("utf-8")
            except UnicodeDecodeError:
                invalid()
    if contract.get("availability") not in {"metadata_only", "qualified"}:
        invalid()
    registered = contract["availability"] == "qualified"
    if meta["registered"] != registered:
        invalid()
    if set(contract["cards"]) != set(RULES):
        invalid()
    for source, ref in contract["cards"].items():
        if (
            ref["path"] not in bodies
            or hashlib.sha256(bodies[ref["path"]]).hexdigest() != ref["sha256"]
        ):
            invalid()
        card = decoded(bodies[ref["path"]])
        child = card.get("implementations", {}).get("sql", {}).get("profiles", {}).get(PROFILE)
        if (
            type(child) is not dict
            or child.get("membershipManifest") != contract["membershipManifest"]
        ):
            invalid()
        expected_path = (
            "packages/sql/utility_si/rules/" + card["id"].split(".")[-1] + ".sql"
            if registered
            else None
        )
        if (
            child.get("status") != ("implemented" if registered else "not_implemented")
            or child.get("path") != expected_path
        ):
            invalid()
        if card.get("pipeline", {}).get("utilitySIAggregate", {}).get("sourceRuleId") != source:
            invalid()
    if not registered:
        raise UtilitySIError(
            "not_implemented",
            "/ruleId",
            "Utility SI public qualification and admission are pending",
        )
    if not {
        "resources.sql",
        "fold/eligible-history.sql",
        "rules/util-interval.sql",
        "rules/util-monthly.sql",
    } <= set(resources):
        invalid()
    return resources
