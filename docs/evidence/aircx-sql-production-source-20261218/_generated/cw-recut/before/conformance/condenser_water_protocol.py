"""Closed independent primary-CW source samples; metadata/data validation only."""

import hashlib
import struct
from pathlib import Path
from typing import Any

import jsonschema
from conformance.unitary_fcu import loads
from scripts.minimum_oa.validate import checked, validator

PROFILE = "openfdd-condenser-water-pandas-16b34032-v1"
TRANSPORT = "oba-cw3-primary-json-v1"
OUTPUT = "oba-cw3-primary-source-samples-v1"
AUTHORITY = "oba-cw3-primary-independent-hand-source-20261217"
SERIES = "source-screening-booleans"
RULES = tuple("openfdd." + slug for slug in ("cw-apr-1", "cw-fan-1", "cw-opt-1"))
KINDS = {"fault", "healthy", "boundary", "missing", "gate_off", "gap", "irregular"}
MANIFEST = "spec/evaluation-profiles/_generated/cw3-primary-v1.json"
REGISTRY = "spec/evaluation-profiles/registry.json"
SOURCE = "packages/rust/crates/oba-rules/src/condenser_water/source/_generated/"
CONTRACT_SHA = "8707d1b332c9666d8ace4e56dcac0db3ff8a3f63693e586c99473585ba78b57d"
UNAVAILABLE_MANIFEST = "5f430533eab2a0febe9dbbb890e27a7b3f1171a853e6136d196ac45de70f5e5b"
UNAVAILABLE_CARDS = dict(
    zip(
        RULES,
        (
            "519cfaeb6aceb4ccb01375eaf0960147c93c248d5701a0145a6014643a0ae1f8",
            "c083fa6d07760bc51aa7e9a694248d0d79702dc3bbfbe73f03cb04176655054a",
            "8edd3cacc7c1dae07cea171fc21b8f2f7baa14b813d9eb40345f349c296d8a24",
        ),
        strict=True,
    )
)
PATHS = {
    "python": "packages/python/src/open_building_analytics/condenser_water/__init__.py",
    "rust": "packages/rust/crates/oba-rules/src/condenser_water/mod.rs",
}
LANGUAGES = ("python", "rust", "sql", "r", "axon", "cdl")


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def contract(root: Path) -> dict[str, Any]:
    raw = (root / SOURCE / "contract.json").read_bytes()
    if sha(raw) != CONTRACT_SHA:
        raise ValueError("CW primary native contract drift")
    other = root / "packages/python/src/open_building_analytics/condenser_water/source/_generated"
    if (other / "contract.json").read_bytes() != raw:
        raise ValueError("CW primary native contract mirrors differ")
    value = loads(raw)
    index_raw = (root / SOURCE / "authority-index.json").read_bytes()
    if (other / "authority-index.json").read_bytes() != index_raw:
        raise ValueError("CW primary authority mirrors differ")
    if sha(index_raw) != value["authorityIndexSha256"]:
        raise ValueError("CW primary authority index drift")
    index = loads(index_raw)
    files = index["files"]
    if (
        value["profileId"] != PROFILE
        or value["ruleIds"] != list(RULES)
        or value["authorityId"] != AUTHORITY
        or value["authorityCount"] != 179
        or index["profileId"] != PROFILE
        or index["authorityId"] != AUTHORITY
        or len(files) != 179
        or len({item["path"] for item in files}) != 179
    ):
        raise ValueError("CW primary closed authority identity differs")
    for item in files:
        checked(root, {"path": item["path"], "sha256": item["sha256"]}, False)
    return value


def membership(root: Path):
    """Accept exact unavailable or qualified metadata; neither implies execution."""
    native = contract(root)
    registry = loads((root / REGISTRY).read_bytes())
    jsonschema.validate(registry, loads((root / "spec/profile-registry.schema.json").read_bytes()))
    reference = registry["profiles"].get(PROFILE)
    if not isinstance(reference, dict) or reference.get("path") != MANIFEST:
        raise ValueError("CW primary named registry reference differs")
    raw = checked(root, reference, False)
    if sha(raw) not in {UNAVAILABLE_MANIFEST, native["qualifiedMembership"]["sha256"]}:
        raise ValueError("CW primary exact closed manifest drift")
    manifest = loads(raw)
    jsonschema.validate(
        manifest, loads((root / "spec/profile-membership-v3.schema.json").read_bytes())
    )
    expected = {
        (rule, rule.removeprefix("openfdd.") + "--" + kind) for rule in RULES for kind in KINDS
    }
    keys = [(item["ruleId"], item["caseId"]) for item in manifest["cases"]]
    if (
        manifest["profileId"] != PROFILE
        or manifest["transportId"] != TRANSPORT
        or manifest["authorityId"] != AUTHORITY
        or manifest["outputContractId"] != OUTPUT
        or manifest["conformanceLevel"] != 2
        or manifest["seriesSemantics"] != SERIES
        or manifest["family"] != "openfdd"
        or len(keys) != 21
        or set(keys) != expected
    ):
        raise ValueError("CW primary missing/duplicate/cross-profile membership")
    for item in manifest["cases"]:
        if item["caseId"] != item["ruleId"].removeprefix("openfdd.") + "--" + item["kind"]:
            raise ValueError("CW primary case kind differs")
        for name in ("case", "request", "expected"):
            checked(root, item[name], False)
    for rule, qualified in zip(RULES, native["qualifiedCards"], strict=True):
        raw = (root / qualified["path"]).read_bytes()
        if sha(raw) not in {UNAVAILABLE_CARDS[rule], qualified["sha256"]}:
            raise ValueError("CW primary physical card differs from reviewed states")
    return manifest, reference


def capability(root: Path, card: dict, language: str, reference: dict) -> dict:
    if language not in PATHS or card.get("id") not in RULES:
        raise ValueError("Unsupported CW primary language/card")
    native = contract(root)
    manifest, actual_ref = membership(root)
    if (
        reference != actual_ref
        or actual_ref != native["qualifiedMembership"]
        or manifest["availability"] != "qualified"
    ):
        raise ValueError("CW primary profile is metadata-only or unavailable")
    for rule, expected in zip(RULES, native["qualifiedCards"], strict=True):
        if sha((root / expected["path"]).read_bytes()) != expected["sha256"]:
            raise ValueError("CW primary requires all three exact qualified cards")
        actual = loads((root / expected["path"]).read_bytes())
        if rule == card["id"] and actual != card:
            raise ValueError("CW primary requires its actual own card")
    record = card["implementations"][language]["profiles"][PROFILE]
    jsonschema.validate(
        record, loads((root / "spec/profile-capability-v3.schema.json").read_bytes())
    )
    if (
        record["status"] != "implemented"
        or record["path"] != PATHS[language]
        or record["membershipManifest"] != reference
        or record["profileId"] != PROFILE
        or record["authorityId"] != AUTHORITY
        or record["outputContractId"] != OUTPUT
        or record["conformanceLevel"] != 2
        or record["seriesSemantics"] != SERIES
        or not (root / PATHS[language]).is_file()
    ):
        raise ValueError("CW primary capability identity differs")
    return record


def compare(actual: Any, expected: Any, path: str = "") -> list[str]:
    """Complete JSON structure and exact binary64 including negative zero."""
    if type(actual) is not type(expected):
        return [path + ": JSON kind differs"]
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():
            return [path + ": object keys differ"]
        return [e for k in expected for e in compare(actual[k], expected[k], path + "/" + k)]
    if isinstance(expected, list):
        if len(actual) != len(expected):
            return [path + ": array length differs"]
        return [
            e for i, value in enumerate(expected) for e in compare(actual[i], value, f"{path}/{i}")
        ]
    if type(expected) is float:
        return (
            []
            if struct.pack(">d", actual) == struct.pack(">d", expected)
            else [path + ": binary64 differs"]
        )
    return [] if actual == expected else [path + ": exact value differs"]


def response_validators(root: Path):
    return {
        kind: validator("cw-primary/v1/" + kind + ".schema.json", root)
        for kind in ("response", "diagnostic")
    }
