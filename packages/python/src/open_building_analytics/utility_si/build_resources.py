"""Pure build-time data assembly; no SDK import, SQL generation or arithmetic."""

import hashlib
import json
from pathlib import Path


def checked(root, name, expected):
    relative = Path(name)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Unsafe utility resource path")
    path = root
    for part in relative.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("Utility resource cannot borrow an alias")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Utility resource differs: " + name)
    return data


def assemble(package, repository, source_layout):
    module = package / "src/open_building_analytics/utility_si"
    contract = json.loads((module / "source/contract.json").read_bytes())
    if contract["availability"] not in {"metadata_only", "qualified"}:
        raise ValueError("Unknown utility contract availability")
    registered = contract["availability"] == "qualified"
    root = repository if source_layout else module / "bundle"
    output = {}
    members = {}
    refs = dict(contract["localContracts"])
    refs[contract["membershipManifest"]["path"]] = contract["membershipManifest"]["sha256"]
    refs.update(contract["nativeIndex"]["files"])
    refs.update({v["path"]: v["sha256"] for v in contract["cards"].values()})
    membership = json.loads(
        checked(
            root, contract["membershipManifest"]["path"], contract["membershipManifest"]["sha256"]
        )
    )
    if membership["schemaVersion"] != "oba-utility-si-profile-membership-v1":
        raise ValueError("Utility typed-SQL membership contract differs")
    for case in membership["cases"]:
        for field in ("case", "request", "expected", "expectedSQL"):
            reference = case[field]
            previous = refs.setdefault(reference["path"], reference["sha256"])
            if previous != reference["sha256"]:
                raise ValueError("Conflicting utility membership reference")
    for name, digest in sorted(refs.items()):
        data = checked(root, name, digest)
        output["bundle/" + name] = data
        members[name] = {"sha256": digest, "bytes": len(data), "location": "bundle"}
    for source, reference in contract["cards"].items():
        card = json.loads(output["bundle/" + reference["path"]])
        entry = card["implementations"]["sql"]["profiles"][contract["profileId"]]
        expected_path = (
            "packages/sql/utility_si/rules/" + card["id"].split(".")[-1] + ".sql"
            if registered
            else None
        )
        if (
            entry["status"] != ("implemented" if registered else "not_implemented")
            or entry["path"] != expected_path
        ):
            raise ValueError("Utility capability does not match the reviewed contract mode")
        if card["pipeline"]["utilitySIAggregate"]["sourceRuleId"] != source:
            raise ValueError("Cross-bound utility rule")
    for path in sorted(module.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
            continue
        name = str(path.relative_to(module))
        if name.startswith("bundle/") or name in {"artifact.json", "_identity.py"}:
            continue
        data = path.read_bytes()
        members[name] = {
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
            "location": "code",
        }
    meta = {
        "schemaVersion": "oba-utility-si-card-bound-artifact-v1",
        "profileId": contract["profileId"],
        "registered": registered,
        "contractSha256": hashlib.sha256(
            (module / "source/contract.json").read_bytes()
        ).hexdigest(),
        "cards": contract["cards"],
        "membershipManifest": contract["membershipManifest"],
        "members": members,
    }
    raw = (json.dumps(meta, indent=2) + "\n").encode()
    output["artifact.json"] = raw
    output["_identity.py"] = (
        'METADATA_SHA256 = "' + hashlib.sha256(raw).hexdigest() + '"\n'
    ).encode()
    return output
