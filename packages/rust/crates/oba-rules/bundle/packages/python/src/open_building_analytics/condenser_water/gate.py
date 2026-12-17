"""Fixed physical profile/authority gate before selector or payload access."""

import hashlib
from pathlib import Path

from .errors import PROFILE, RULES, CondenserWaterError, unavailable
from .strict_json import parse

SOURCE = Path(__file__).parent / "source/_generated"
ENTRYPOINT = "packages/python/src/open_building_analytics/condenser_water/__init__.py"


def _sha(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def _object(body: bytes) -> dict:
    value = parse(body)
    if type(value) is not dict:
        raise ValueError("Metadata object required")
    return value


def _roots() -> Path:
    module = Path(__file__).resolve().parent
    bundle = module / "bundle"
    if bundle.is_symlink():
        raise ValueError("Own bundle cannot borrow a symlink target")
    if bundle.exists():
        return bundle
    for parent in module.parents:
        if module == parent / "packages/python/src/open_building_analytics/condenser_water":
            if (parent / "spec/VERSION").is_file():
                return parent
    raise ValueError("Missing own installed resource closure")


def _resource(root: Path, relative: str) -> bytes:
    path = Path(relative)
    if (
        path.is_absolute()
        or ".." in path.parts
        or not (root / path).resolve().is_relative_to(root.resolve())
    ):
        raise ValueError("Unsafe authority path")
    return (root / path).read_bytes()


def ensure_available() -> None:
    try:
        # Metadata constants are emitted only from the reviewed physical source.
        from ._compiled import CONTRACT_SHA

        contract_raw = (SOURCE / "contract.json").read_bytes()
        if _sha(contract_raw) != CONTRACT_SHA:
            raise ValueError("Compiled native contract changed")
        contract = _object(contract_raw)
        if contract["profileId"] != PROFILE or contract["ruleIds"] != list(RULES):
            raise ValueError("Compiled named identity differs")
        root = _roots()
        if len(contract["qualifiedCards"]) != len(RULES):
            raise ValueError("Closed rule membership differs")
        for expected_rule, item in zip(RULES, contract["qualifiedCards"], strict=True):
            body = _resource(root, item["path"])
            card = _object(body)
            if (
                card["id"] != expected_rule
                or card["pipeline"]["condenserWaterPrimary"]["profileId"] != PROFILE
            ):
                raise ValueError("Physical selected identity differs")
            cap = card["implementations"]["python"]["profiles"][PROFILE]
            if (
                cap["status"] != "implemented"
                or cap["path"] != ENTRYPOINT
                or cap["profileId"] != PROFILE
                or cap["conformanceLevel"] != 2
                or cap["seriesSemantics"] != "source-screening-booleans"
                or card["implementations"]["python"]["status"] != "not_implemented"
            ):
                raise ValueError("Selected profile unavailable; global capabilities stay separate")
            if _sha(body) != item["sha256"]:
                raise ValueError("Physical selected card changed")
        manifest_ref = contract["qualifiedMembership"]
        manifest_body = _resource(root, manifest_ref["path"])
        if _sha(manifest_body) != manifest_ref["sha256"]:
            raise ValueError("Physical profile membership unavailable/changed")
        manifest = _object(manifest_body)
        if manifest["profileId"] != PROFILE or manifest["availability"] != "qualified":
            raise ValueError("Physical named membership unavailable")
        registry = _object(_resource(root, "spec/evaluation-profiles/registry.json"))
        if (
            registry["schemaVersion"] != "oba-profile-registry-v1"
            or registry["profiles"][PROFILE] != manifest_ref
        ):
            raise ValueError("Named registry entry differs")
        authority_body = (SOURCE / "authority-index.json").read_bytes()
        if _sha(authority_body) != contract["authorityIndexSha256"]:
            raise ValueError("Native authority index changed")
        authority = _object(authority_body)
        seen = set()
        for item in authority["files"]:
            relative = item["path"]
            if relative in seen or _sha(_resource(root, relative)) != item["sha256"]:
                raise ValueError("Duplicate/missing/stale closed authority member")
            seen.add(relative)
        if len(seen) != contract["authorityCount"]:
            raise ValueError("Closed authority count differs")
    except (OSError, ValueError, KeyError, TypeError, ImportError, CondenserWaterError) as error:
        raise unavailable() from error
