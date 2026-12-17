"""Named physical card/authority admission before caller selector or raw payload access."""

import hashlib
import json
from pathlib import Path

from .errors import PROFILE, unavailable

SOURCE = Path(__file__).parent / "source/_generated"
# Filled from the reviewed metadata snapshot, not caller input or a runtime fixture flag.
CONTRACT_SHA = "51e1f8acd143cd7ab28ca70c1865225ce89be05a57493dbc15328691077a752e"
IMPLEMENTATION = "packages/python/src/open_building_analytics/minimum_oa/public.py"
LANGUAGES = ("python", "rust", "sql", "r", "axon", "cdl")


def _sha(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def _strict(body: bytes) -> dict:
    text = body.decode("utf-8", errors="strict")
    depth = 0
    quoted = escaped = False
    for char in text:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "{[":
            depth += 1
            if depth > 96:
                raise ValueError("Metadata depth exceeds96")
        elif char in "}]":
            depth -= 1

    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("Duplicate decoded metadata member")
            result[key] = value
        return result

    def bad(_):
        raise ValueError("Nonstandard metadata constant")

    value = json.loads(text, object_pairs_hook=pairs, parse_constant=bad)

    def strings(item):
        if isinstance(item, str) and any(0xD800 <= ord(c) <= 0xDFFF for c in item):
            raise ValueError("Unpaired metadata surrogate")
        if isinstance(item, dict):
            for key, child in item.items():
                strings(key)
                strings(child)
        elif isinstance(item, list):
            for child in item:
                strings(child)

    strings(value)
    if type(value) is not dict:
        raise ValueError("Expected metadata object")
    return value


def _same(left, right):
    return json.dumps(left, sort_keys=True, allow_nan=False) == json.dumps(
        right, sort_keys=True, allow_nan=False
    )


def _snapshot(name, digest):
    body = (SOURCE / name).read_bytes()
    if _sha(body) != digest:
        raise ValueError("Inconsistent native metadata snapshot")
    return _strict(body)


def _roots():
    module = Path(__file__).resolve().parent
    package = module.parent
    bundled = module / "bundle"
    if bundled.is_symlink():
        raise ValueError("Own OA bundle must not borrow a symlink target")
    if bundled.exists():
        return bundled, package / "data/openfdd/oa-1/card.yaml"
    for parent in module.parents:
        development = parent / "packages/python/src/open_building_analytics/minimum_oa"
        if module == development and (parent / "spec/VERSION").is_file():
            return parent, parent / "rules/openfdd/oa-1/card.yaml"
    raise ValueError("Missing shipped metadata closure")


def _resource(root, path, *, historical=False):
    relative = Path(path)
    if (
        relative.is_absolute()
        or ".." in relative.parts
        or not (root / relative).resolve().is_relative_to(root.resolve())
    ):
        raise ValueError("Invalid native resource path")
    if historical:
        target = root.resolve()
        for part in relative.parts:
            target = target / part
            if target.is_symlink():
                raise ValueError("Historical OA witness must not borrow a symlink target")
    return (root / relative).read_bytes()


def ensure_available() -> None:
    """Inspect only fixed shipped metadata; caller selector/payload are not arguments."""
    try:
        root, card_path = _roots()
        physical = card_path.read_bytes()
        card = _strict(physical)
        target = card.get("implementations", {}).get("python", {})
        profiles = target.get("profiles") if type(target) is dict else None
        if type(profiles) is not dict:
            raise ValueError("Missing exact named profile map")
        record = profiles.get(PROFILE)
        if (
            type(record) is not dict
            or type(record.get("status")) is not str
            or record["status"] not in ("implemented", "verified")
        ):
            raise ValueError("Unavailable profile capability")
        contract = _snapshot("contract.json", CONTRACT_SHA)
        definition = _snapshot("definition.json", contract["definitionSha256"])
        if not all(_same(card.get(key), value) for key, value in definition.items()):
            raise ValueError("Physical card semantic binding differs")
        for language in LANGUAGES:
            global_record = card["implementations"][language]
            if (
                "path" not in global_record
                or global_record.get("status") != "not_implemented"
                or global_record.get("path") is not None
            ):
                raise ValueError("Global aggregate capability must remain unavailable")
        reference = {
            "path": contract["manifestPath"],
            "sha256": contract["qualifiedManifestSha256"],
        }
        expected = {
            "schemaVersion": "oba-profile-capability-v2",
            "profileId": PROFILE,
            "outputContractId": contract["outputContractId"],
            "conformanceLevel": 1,
            "status": record["status"],
            "path": IMPLEMENTATION,
            "authorityId": contract["authorityId"],
            "membershipManifest": reference,
        }
        if (
            not _same(record, expected)
            or type(record.get("conformanceLevel")) is not int
            or set(profiles) != {PROFILE}
        ):
            raise ValueError("Profile/card key or exact capability differs")
        registry = _strict(_resource(root, "spec/evaluation-profiles/registry.json"))
        if registry.get("schemaVersion") != "oba-profile-registry-v1" or not _same(
            registry.get("profiles", {}).get(PROFILE), reference
        ):
            raise ValueError("Named registry reference differs")
        actual_manifest = _resource(root, reference["path"])
        if _sha(actual_manifest) != reference["sha256"]:
            raise ValueError("Qualified membership bytes differ")
        manifest = _strict(actual_manifest)
        if manifest.get("availability") != "qualified" or manifest.get("profileId") != PROFILE:
            raise ValueError("Membership is metadata-only or cross-bound")
        if _resource(root, "rules/openfdd/oa-1/card.yaml") != physical:
            raise ValueError("Physical catalog and own bundle card differ")
        index = _snapshot("authority-index.json", contract["authorityIndexSha256"])
        historical = {ref["path"] for ref in contract["historicalAuthoringRefs"]}
        historical.update(ref["path"] for ref in contract["historicalTestRefs"])
        for ref in index["files"]:
            if (
                _sha(_resource(root, ref["path"], historical=ref["path"] in historical))
                != ref["sha256"]
            ):
                raise ValueError("Stale or missing authority resource")
    except (ValueError, TypeError, KeyError, AttributeError, OSError, UnicodeError):
        raise unavailable() from None
