"""Owned named-profile metadata admission; no caller-selected resource roots.

All reads here are metadata/resource checks, never detector execution. The
scientific witness excludes implementation records; child semantics are checked
separately against the trusted complete descriptor. Default cards remain NIM.
"""

import hashlib
import json
import math
from pathlib import Path
from typing import Any

from .contracts import PATHS, PROFILES, RULES, SweepError, profile, selection

OWNER = Path(__file__).parent
CONTRACTS_SHA = "804ea356de814f00d5c5a3a5dc2f239f78f043b99b27a327f431b98e9194710e"
MESSAGE = "Native sensor metadata is invalid"


def same_metadata(left, right) -> bool:
    return json.dumps(left, sort_keys=True, allow_nan=False) == json.dumps(
        right, sort_keys=True, allow_nan=False
    )


def invalid() -> SweepError:
    return SweepError("invalid_configuration", "/card", MESSAGE)


def physical(base: Path, relative: str) -> Path:
    """Reject every resource alias below its exact owner, including same-byte aliases."""
    try:
        name = Path(relative)
        if name.is_absolute() or not name.parts or any(p in {".", ".."} for p in name.parts):
            raise invalid()
        target = base
        if target.is_symlink() or target.parent.is_symlink():
            raise invalid()
        for part in name.parts:
            target = target / part
            if target.is_symlink():
                raise invalid()
        return target
    except (OSError, ValueError) as error:
        raise invalid() from error


def raw(base: Path, relative: str, expected: str | None = None) -> bytes:
    try:
        body = physical(base, relative).read_bytes()
        if expected is not None and hashlib.sha256(body).hexdigest() != expected:
            raise invalid()
        return body
    except (OSError, ValueError) as error:
        raise invalid() from error


def object_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate metadata member")
        result[key] = value
    return result


def constant(_token):
    raise ValueError("Non-JSON metadata token")


def decoded(body: bytes) -> dict[str, Any]:
    try:
        value = json.loads(
            body.decode("utf-8"), object_pairs_hook=object_pairs, parse_constant=constant
        )
        if type(value) is not dict:
            raise invalid()
        pending = [value]
        while pending:
            item = pending.pop()
            if type(item) is dict:
                pending.extend(item.keys())
                pending.extend(item.values())
            elif type(item) is list:
                pending.extend(item)
            elif type(item) is str and any(0xD800 <= ord(c) <= 0xDFFF for c in item):
                raise invalid()
            elif type(item) is float and not math.isfinite(item):
                raise invalid()
        return value
    except (UnicodeError, ValueError, TypeError, RecursionError) as error:
        raise invalid() from error


def read_object(base: Path, relative: str, expected: str | None = None) -> dict[str, Any]:
    return decoded(raw(base, relative, expected))


def card_owner() -> Path:
    """An installed owner must be intact; only exact source layout can use rules."""
    package = OWNER.parent
    cards = package / "data"
    try:
        if not cards.exists() and not cards.is_symlink():
            if len(package.parents) <= 3:
                raise invalid()
            repository = package.parents[3]
            canonical = repository / "packages/python/src/open_building_analytics"
            if package != canonical or not (repository / "spec/VERSION").is_file():
                raise invalid()
            cards = repository / "rules"
        if cards.is_symlink() or not cards.is_dir():
            raise invalid()
        return cards
    except SweepError:
        raise
    except (OSError, ValueError) as error:
        raise invalid() from error


def registration(contracts: dict[str, Any], cards: Path) -> bool:
    """Two trusted full states, never inferred from caller profile or missing card."""
    policy = contracts.get("registrationPolicy")
    if type(policy) is not dict:
        raise invalid()
    body = raw(OWNER, "_source/registration.json")
    digest = hashlib.sha256(body).hexdigest()
    if digest == policy.get("unregisteredSha256"):
        expected = policy.get("unregistered")
        registered = False
    elif digest == policy.get("registeredSha256"):
        expected = policy.get("registered")
        registered = True
    else:
        raise invalid()
    if not same_metadata(decoded(body), expected):
        raise invalid()
    activation = raw(OWNER, "_source/admission.json")
    active_hash = hashlib.sha256(activation).hexdigest()
    allowed = {policy.get("inactiveActivationSha256"), policy.get("activeActivationSha256")}
    if active_hash not in allowed or (
        not registered and active_hash != policy.get("inactiveActivationSha256")
    ):
        raise invalid()
    # An unregistered default has NONE of these cards. A registered artifact has
    # ALL four, including inactive children. A single missing card cannot mask it.
    for selected in RULES:
        relative = "openfdd/" + selected.removeprefix("openfdd.") + "/card.yaml"
        if physical(cards, relative).exists() != registered:
            raise invalid()
    return registered


def card(selected: str, cards: Path) -> dict[str, Any]:
    relative = "openfdd/" + selected.removeprefix("openfdd.") + "/card.yaml"
    result = read_object(cards, relative)
    if (
        result.get("id") != selected
        or type(result.get("revision")) is not int
        or result["revision"] < 1
    ):
        raise invalid()
    return result


def child(card_body: dict[str, Any], expected_profile: str) -> dict[str, Any]:
    implementations = card_body.get("implementations")
    if type(implementations) is not dict:
        raise invalid()
    python = implementations.get("python")
    if (
        type(python) is not dict
        or python.get("status") != "not_implemented"
        or python.get("path") is not None
    ):
        raise invalid()
    profiles = python.get("profiles")
    if type(profiles) is not dict:
        raise invalid()
    result = profiles.get(expected_profile)
    if type(result) is not dict:
        raise invalid()
    return result


def reference(value) -> tuple[str, str]:
    if type(value) is not dict or not {"path", "sha256"} <= set(value):
        raise invalid()
    name, digest = value["path"], value["sha256"]
    if type(name) is not str or type(digest) is not str or len(digest) != 64:
        raise invalid()
    if any(c not in "0123456789abcdef" for c in digest):
        raise invalid()
    return name, digest


def bundle_object(ref) -> dict[str, Any]:
    name, digest = reference(ref)
    return read_object(OWNER / "bundle", name, digest)


def resources(selected: str, descriptor: dict[str, Any], card_body: dict[str, Any]):
    """No repository or sibling-bundle fallback is available from this boundary."""
    authority = bundle_object(descriptor["authorityIndex"])
    if (
        authority.get("authorityId") != descriptor["authorityId"]
        or type(authority.get("files")) is not list
    ):
        raise invalid()
    for witness in authority["files"]:
        name, digest = reference(witness)
        raw(OWNER / "bundle", name, digest)
    membership = bundle_object(descriptor["membershipManifest"])
    if (
        membership.get("profileId") != PROFILES[selected]
        or type(membership.get("cases")) is not list
    ):
        raise invalid()
    ids = []
    for row in membership["cases"]:
        if type(row) is not dict or type(row.get("caseId")) is not str:
            raise invalid()
        ids.append(row["caseId"])
        for key in ["case", "request", "expected"]:
            name, digest = reference(row.get(key))
            raw(OWNER / "bundle", name, digest)
    if ids != descriptor["caseIds"] or len(set(ids)) != len(ids):
        raise invalid()
    bundle_object(descriptor["outputSchema"])
    native = read_object(
        OWNER, "_source/native-source-index.json", descriptor["nativeSourceIndexSha256"]
    )
    if type(native.get("files")) is not dict:
        raise invalid()
    for name, digest in native["files"].items():
        if type(name) is not str or type(digest) is not str:
            raise invalid()
        raw(OWNER, name, digest)
    activation = read_object(OWNER, "_source/admission.json", descriptor["activationSha256"])
    if activation != descriptor["activation"]:
        raise invalid()
    protected = {
        key: value for key, value in card_body.items() if key not in {"implementations", "revision"}
    }
    try:
        encoded = json.dumps(protected, sort_keys=True, allow_nan=False).encode()
    except (UnicodeError, ValueError, TypeError, RecursionError) as error:
        raise invalid() from error
    if hashlib.sha256(encoded).hexdigest() != descriptor["scientificCardSha256"]:
        raise invalid()


def preflight(rule_id: object, profile_id: object) -> str:
    selected = selection(rule_id)
    # Expected metadata child is selected only from the trusted rule table.
    expected_profile = PROFILES[selected]
    contracts = read_object(OWNER, "_source/profile-contracts.json", CONTRACTS_SHA)
    cards = card_owner()
    if not registration(contracts, cards):
        raise SweepError("not_implemented", "/ruleId", "Native sensor sweep is not admitted")
    body = card(selected, cards)
    capability = child(body, expected_profile)
    definitions = contracts.get("profiles")
    if type(definitions) is not dict or set(definitions) != set(RULES):
        raise invalid()
    descriptor = definitions.get(selected)
    if type(descriptor) is not dict or descriptor.get("profileId") != expected_profile:
        raise invalid()
    expected = descriptor.get("activeCapability")
    if type(expected) is not dict or expected.get("path") != PATHS[selected]:
        raise invalid()
    status = capability.get("status")
    if type(status) is not str:
        raise invalid()
    if status == "not_implemented":
        inactive = {**expected, "status": "not_implemented", "path": None}
        if not same_metadata(capability, inactive) or not same_metadata(
            body["implementations"], descriptor.get("defaultImplementations")
        ):
            raise invalid()
        raise SweepError("not_implemented", "/ruleId", "Native sensor sweep is not admitted")
    if status not in {"implemented", "verified"} or not same_metadata(
        {**capability, "status": "implemented"}, expected
    ):
        raise invalid()
    implementations = body["implementations"]
    python = implementations["python"]
    normalized = {
        **implementations,
        "python": {
            **python,
            "profiles": {
                **python["profiles"],
                expected_profile: {**capability, "status": "implemented"},
            },
        },
    }
    if not same_metadata(normalized, descriptor.get("activeImplementations")):
        raise invalid()
    # Only trusted, hash-authenticated descriptor fields are indexed below.
    try:
        resources(selected, descriptor, body)
    except (KeyError, TypeError, AttributeError) as error:
        raise invalid() from error
    # Caller profile and payload are untouched until the full physical contract.
    profile(selected, profile_id)
    return selected
