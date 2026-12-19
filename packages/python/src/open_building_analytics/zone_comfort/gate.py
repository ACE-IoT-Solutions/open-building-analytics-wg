"""Fixed owned3card/profile gate; receives no caller selector/config/frame arguments."""

from pathlib import Path
from .errors import PROFILE, RULES, ENTRYPOINT, unavailable
from .metadata import parse, resource, sha, owned


def ensure_available() -> None:
    try:
        module = owned(Path(__file__).absolute(), directory=False).parent
        owned(module / "_compiled.py", directory=False)
        from ._compiled import CONTRACT_SHA

        package = module.parent
        if module.is_symlink() or package.is_symlink() or Path(__file__).is_symlink():
            raise ValueError("Owned package/module aliases are unavailable")
        contract_body = resource(module, "source/_generated/contract.json")
        if sha(contract_body) != CONTRACT_SHA:
            raise ValueError("Compiled physical contract changed")
        contract = parse(contract_body)
        if contract["profileId"] != PROFILE or contract["ruleIds"] != list(RULES):
            raise ValueError("Fixed profile identity differs")
        bundle = module / "bundle"
        if bundle.is_symlink() or not bundle.is_dir():
            raise ValueError("Missing own installed bundle")
        if len(contract["physicalCards"]) != 3:
            raise ValueError("Fixed3card membership differs")
        named_statuses = set()
        for rule, item in zip(RULES, contract["physicalCards"], strict=True):
            body = resource(bundle, item["path"])
            if sha(body) != item["sha256"]:
                raise ValueError("Physical card drift")
            card = parse(body)
            # Authenticate actual global packaged card, not a caller-provided metadata copy.
            physical = resource(package / "data", item["path"].removeprefix("rules/"))
            if physical != body or card["id"] != rule:
                raise ValueError("Packaged physical card differs")
            implementation = card["implementations"]["python"]
            cap = implementation["profiles"][PROFILE]
            if implementation["status"] != "not_implemented" or implementation["path"] is not None:
                raise ValueError("Global default capability changed")
            if (
                cap["schemaVersion"] != "oba-profile-capability-v3"
                or cap["profileId"] != PROFILE
                or cap["status"] not in ("implemented", "verified")
                or cap["path"] != ENTRYPOINT
                or cap["conformanceLevel"] != 2
                or cap["outputContractId"] != contract["outputContractId"]
                or cap["authorityId"] != contract["authorityId"]
                or cap["membershipManifest"] != contract["membershipManifest"]
                or cap["seriesSemantics"] != "source-screening-booleans"
            ):
                raise ValueError("Named canonical profile is unavailable")
            named_statuses.add(cap["status"])
        reference = contract["membershipManifest"]
        membership_body = resource(bundle, reference["path"])
        if sha(membership_body) != reference["sha256"]:
            raise ValueError("Named membership drift")
        manifest = parse(membership_body)
        if (
            manifest["profileId"] != PROFILE
            or manifest["availability"] not in ("implemented", "qualified")
            or (manifest["availability"] == "implemented" and named_statuses != {"implemented"})
            or manifest["outputContractId"] != contract["outputContractId"]
        ):
            raise ValueError("Physical profile membership is unavailable")
        registry = parse(resource(bundle, "spec/evaluation-profiles/registry.json"))
        if (
            registry["schemaVersion"] != "oba-profile-registry-v1"
            or registry["profiles"][PROFILE] != reference
        ):
            raise ValueError("Physical registry identity differs")
        authority_body = resource(module, "source/_generated/authority-index.json")
        if sha(authority_body) != contract["authorityIndexSHA256"]:
            raise ValueError("Authority membership differs")
        authority = parse(authority_body)
        seen = set()
        for item in authority["files"]:
            if item["path"] in seen or sha(resource(bundle, item["path"])) != item["sha256"]:
                raise ValueError("Missing/duplicate/stale authority member")
            seen.add(item["path"])
        if len(seen) != contract["authorityCount"]:
            raise ValueError("Authority count differs")
        for item in contract["nativeModules"]:
            if sha(resource(module, item["path"])) != item["sha256"]:
                raise ValueError("Installed native source changed")
    except (OSError, ValueError, KeyError, TypeError, ImportError, RecursionError) as error:
        raise unavailable() from error
