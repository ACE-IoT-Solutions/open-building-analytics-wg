"""Fixed named physical/resource admission before any caller selector or raw payload."""

import hashlib
import json
from pathlib import Path

from .errors import PROFILE, unavailable

CONTRACT_SHA = "04a8b9d7969782424d673d2d24dff0c1fda03907663648be5ba2e70779a7d625"
SOURCE = Path(__file__).parent / "source/_generated"


def _sha(body):
    return hashlib.sha256(body).hexdigest()


def _strict(body):
    text = body.decode("utf8", errors="strict")
    quoted = escaped = False
    depth = 0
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
                raise ValueError("Duplicate decoded metadata key")
            result[key] = value
        return result

    def bad(_):
        raise ValueError("Nonstandard metadata constant")

    def strings(value):
        if isinstance(value, str) and any(0xD800 <= ord(char) <= 0xDFFF for char in value):
            raise ValueError("Unpaired metadata surrogate")
        if isinstance(value, dict):
            for key, item in value.items():
                strings(key)
                strings(item)
        elif isinstance(value, list):
            for item in value:
                strings(item)

    value = json.loads(text, object_pairs_hook=pairs, parse_constant=bad)
    strings(value)
    if type(value) is not dict:
        raise ValueError("Metadata must be an object")
    return value


def _roots():
    module = Path(__file__).resolve().parent
    bundle = module / "bundle"
    # An existing incomplete bundle is authoritative; never borrow a development checkout.
    if bundle.is_symlink():
        raise ValueError("Own bundled closure must not borrow a symlink target")
    if bundle.exists():
        return bundle
    for parent in module.parents:
        if module == parent / "packages/python/src/open_building_analytics/chilled_water":
            if (parent / "spec/VERSION").is_file():
                return parent
    raise ValueError("Missing own shipped CHW metadata closure")


def _resource(root, relative, *, no_symlinks=False):
    path = Path(relative)
    if (
        path.is_absolute()
        or ".." in path.parts
        or not (root / path).resolve().is_relative_to(root.resolve())
    ):
        raise ValueError("Unsafe resource reference")
    if no_symlinks:
        target = root.resolve()
        for part in path.parts:
            target = target / part
            if target.is_symlink():
                raise ValueError("Historical schema witness must not borrow a symlink target")
    return (root / path).read_bytes()


def _ensure_at_root(root):
    """Private physical fixture reader; not a public root/descriptor override."""
    try:
        body = (SOURCE / "contract.json").read_bytes()
        if _sha(body) != CONTRACT_SHA:
            raise ValueError("Native contract drift")
        contract = _strict(body)
        authority_body = (SOURCE / "authority-index.json").read_bytes()
        if _sha(authority_body) != contract["authorityIndexSha256"]:
            raise ValueError("Native authority index drift")
        authority = _strict(authority_body)
        mapping = contract["canonicalRoleMappingRef"]
        if not any(
            item["path"] == mapping["path"] and item["sha256"] == mapping["sha256"]
            for item in authority["files"]
        ):
            raise ValueError("Canonical role mapping is not in the closed authority index")
        card_body = _resource(root, contract["cardPath"])
        if _sha(card_body) != contract["qualifiedCardSha256"]:
            raise ValueError("Physical card unavailable or changed")
        card = _strict(card_body)
        capability = card["implementations"]["python"]["profiles"][PROFILE]
        if (
            capability["status"] != "implemented"
            or capability["path"] != contract["implementationPaths"]["python"]
        ):
            raise ValueError("Unavailable selected profile")
        registry = _strict(_resource(root, "spec/evaluation-profiles/registry.json"))
        if set(registry) != {"schemaVersion", "profiles"} or type(registry["profiles"]) is not dict:
            raise ValueError("Malformed versioned profile registry")
        reference = {
            "path": contract["manifestPath"],
            "sha256": contract["qualifiedManifestSha256"],
        }
        if (
            registry["schemaVersion"] != "oba-profile-registry-v1"
            or registry["profiles"][PROFILE] != reference
        ):
            raise ValueError("Named profile registry differs")
        manifest_body = _resource(root, reference["path"])
        if _sha(manifest_body) != reference["sha256"]:
            raise ValueError("Membership bytes differ")
        manifest = _strict(manifest_body)
        if manifest["availability"] != "qualified" or manifest["profileId"] != PROFILE:
            raise ValueError("Membership is unavailable or cross-profile")
        if [case["caseId"] for case in manifest["cases"]] != contract["caseIds"]:
            raise ValueError("Membership identity differs")
        seen = set()
        package = Path(__file__).resolve().parent.parent
        runtime_prefix = "packages/python/src/open_building_analytics/"
        historical = {contract["historicalAuthoringSchemaRef"]["path"]}
        historical.update(ref["path"] for ref in contract["historicalTestRefs"])
        for item in authority["files"]:
            path = item["path"]
            witness = path in historical
            if path in seen or _sha(_resource(root, path, no_symlinks=witness)) != item["sha256"]:
                raise ValueError("Duplicate/stale/missing authority resource")
            seen.add(path)
            # Resource copies alone cannot stand in for importable runtime helper modules.
            if path.startswith(runtime_prefix):
                runtime = _resource(package, path.removeprefix(runtime_prefix))
                if _sha(runtime) != item["sha256"]:
                    raise ValueError("Importable native helper differs from pinned source")
    except (ValueError, TypeError, KeyError, OSError, UnicodeError, AttributeError):
        raise unavailable() from None


def ensure_available():
    """Default actual metadata only; the public API has no fixture/root argument."""
    try:
        root = _roots()
    except (ValueError, OSError):
        raise unavailable() from None
    _ensure_at_root(root)
