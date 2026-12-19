"""Fixed one-card/profile physical gate, independent of selector/configuration/frame."""

from pathlib import Path
from .errors import PROFILE, RULE, ENTRYPOINT, OUTPUT, unavailable
from .metadata import owned, resource, parse, sha, compiled_hash, file_members


def ensure_available():
    try:
        module = owned(Path(__file__).absolute(), directory=False).parent
        contract_sha = compiled_hash(module)
        if type(contract_sha) is not str:
            raise ValueError("No activated physical Source contract")
        body = resource(module, "source/_generated/contract.json")
        if sha(body) != contract_sha:
            raise ValueError("Compiled contract differs")
        contract = parse(body)
        if (
            contract["schemaVersion"] != "oba-terminal-setback-physical-v1"
            or contract["profileId"] != PROFILE
            or contract["ruleIds"] != [RULE]
            or contract["outputContractId"] != OUTPUT
        ):
            raise ValueError("Fixed physical profile identity differs")
        bundle = owned(module / "bundle", directory=True)
        item = contract["physicalCard"]
        if item["path"] != "rules/openfdd/vav-2/card.yaml":
            raise ValueError("Fixed physical card differs")
        card_body = resource(bundle, item["path"])
        if sha(card_body) != item["sha256"]:
            raise ValueError("Owned card bytes differ")
        physical = resource(module.parent / "data", "openfdd/vav-2/card.yaml")
        if physical != card_body:
            raise ValueError("Global installed card differs from own card")
        card = parse(card_body)
        implementation = card["implementations"]["python"]
        cap = implementation["profiles"][PROFILE]
        if (
            card["id"] != RULE
            or implementation["status"] != "not_implemented"
            or implementation["path"] is not None
            or cap["schemaVersion"] != "oba-profile-capability-v3"
            or cap["profileId"] != PROFILE
            or cap["path"] != ENTRYPOINT
            or cap["outputContractId"] != OUTPUT
            or cap["conformanceLevel"] != 2
            or cap["authorityId"] != contract["authorityId"]
            or cap["membershipManifest"] != contract["membershipManifest"]
            or cap["seriesSemantics"] != "source-screening-booleans"
        ):
            raise ValueError("Named/default capability pairing differs")
        reference = contract["membershipManifest"]
        manifest_body = resource(bundle, reference["path"])
        if sha(manifest_body) != reference["sha256"]:
            raise ValueError("Owned membership bytes differ")
        manifest = parse(manifest_body)
        if manifest["profileId"] != PROFILE or manifest["outputContractId"] != OUTPUT:
            raise ValueError("Membership identity differs")
        state = manifest["availability"]
        if state == "implemented":
            if cap["status"] != "implemented":
                raise ValueError("Implemented/unverified physical pairing differs")
        elif state == "qualified":
            if cap["status"] != "verified":
                raise ValueError("Qualified physical pairing differs")
            witness = contract["qualificationWitness"]
            if sha(resource(bundle, witness["path"])) != witness["sha256"]:
                raise ValueError("Actual qualification witness differs")
        else:
            raise ValueError("Named physical profile is unavailable")
        registry = parse(resource(bundle, "spec/evaluation-profiles/registry.json"))
        if (
            registry["schemaVersion"] != "oba-profile-registry-v1"
            or registry["profiles"][PROFILE] != reference
        ):
            raise ValueError("Owned registry differs")
        seen = set()
        for row in contract["resources"]:
            if row["path"] in seen or sha(resource(bundle, row["path"])) != row["sha256"]:
                raise ValueError("Closed resource bytes/membership differ")
            seen.add(row["path"])
        native_names = set()
        for row in contract["moduleFiles"]:
            if row["path"] in native_names or sha(resource(module, row["path"])) != row["sha256"]:
                raise ValueError("Owned native module differs")
            native_names.add(row["path"])
        members = contract["moduleMembership"]
        if (
            len(members) != len(set(members))
            or set(members) - native_names != {"_compiled.py", "source/_generated/contract.json"}
            or not native_names.issubset(members)
        ):
            raise ValueError("Unhashed or duplicate native membership")
        declared = set(members) | {"bundle/" + name for name in seen}
        actual = file_members(module)
        if actual != declared:
            raise ValueError("Closed installed module/resource membership differs")
    except (OSError, ValueError, KeyError, TypeError, ImportError, RecursionError) as error:
        raise unavailable() from error
