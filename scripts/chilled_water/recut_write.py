"""Reviewable recut plan and explicitly guarded future snapshot writer; never applies schema."""

import argparse
import io
import json
from pathlib import Path
import tarfile
from typing import Any

from scripts.chilled_water.recut import (
    EVIDENCE,
    MEMBERS,
    NATIVE,
    OLD_AUTHORITY,
    OLD_CONTRACT,
    encoded,
    resources,
    sha,
    snapshots,
)

PIN_FILES = (
    "packages/python/src/open_building_analytics/chilled_water/gate.py",
    "packages/rust/crates/oba-rules/src/chilled_water/gate.rs",
    "packages/rust/crates/oba-rules/build.rs",
    "packages/python/hatch_build.py",
    "scripts/sync_rust_package.py",
    "conformance/chilled_water.py",
)


def proposal(root):
    """Read all actual old933 bytes, returning explicit planned postimages in memory."""
    root = Path(root)
    before, after = resources(root)
    contract, authority = snapshots(root)
    outputs = {}
    for directory in NATIVE:
        source = root / directory / "source/_generated"
        if sha((source / "contract.json").read_bytes()) != OLD_CONTRACT or (
            sha((source / "authority-index.json").read_bytes()) != OLD_AUTHORITY
        ):
            raise ValueError("Preserve/review unexpected existing native snapshots")
        for name, body in [("contract.json", contract), ("authority-index.json", authority)]:
            outputs[(directory / "source/_generated" / name).as_posix()] = body
    for name in PIN_FILES:
        body = (root / name).read_bytes()
        if body.count(OLD_CONTRACT.encode()) != 1:
            raise ValueError("Contract pin replacement is not unique: " + name)
        outputs[name] = body.replace(OLD_CONTRACT.encode(), sha(contract).encode(), 1)
    ledger: dict[str, Any] = {
        "scope": "DRAFT metadata-only; canonical schema/notes must be separately approved/applied",
        "oldContractSha256": OLD_CONTRACT,
        "newContractSha256": sha(contract),
        "newAuthoritySha256": sha(authority),
        "authorityMembers": 933,
        "changedAuthority": [
            {"path": name, "before": sha(before[name]), "after": sha(after[name])}
            for name in before
            if before[name] != after[name]
        ],
        "postimages": {
            name: {"before": sha((root / name).read_bytes()), "after": sha(body)}
            for name, body in outputs.items()
        },
        "allOriginalCaseIdsInputsExpectedNativeCalculationsUnchanged": True,
        "writesCanonicalMetadata": False,
    }
    if {row["path"] for row in ledger["changedAuthority"]} != set(MEMBERS):
        raise ValueError("Recut must change exactly schema and CHW notes")
    return before, outputs, ledger


def write_reviewed(root, *, plan_sha, contract_sha, authority_sha):
    """Future explicit operation; no overwrite of original history or unknown postimages."""
    root = Path(root)
    before, outputs, ledger = proposal(root)
    if (sha(encoded(ledger)), ledger["newContractSha256"], ledger["newAuthoritySha256"]) != (
        plan_sha,
        contract_sha,
        authority_sha,
    ):
        raise ValueError("Recut does not match explicitly reviewed plan/contract/authority")
    resources(root, require_postimage=True)  # canonical two files already separately applied
    destination = root / EVIDENCE / "applied-v2"
    if destination.exists():
        raise ValueError("Preserve previous recut invocation and its first outcome")
    # Materialize and verify the complete old933 before replacing any native snapshot.
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for name, body in sorted(before.items()):
            info = tarfile.TarInfo(name)
            info.size = len(body)
            info.mode = 0o644
            archive.addfile(info, io.BytesIO(body))
    with tarfile.open(fileobj=io.BytesIO(buffer.getvalue()), mode="r:gz") as archive:
        members = archive.getmembers()
        if len(members) != 933 or {member.name for member in members} != set(before):
            raise ValueError("Preserved old933 archive membership differs")
        for member in members:
            source = archive.extractfile(member)
            if source is None or source.read() != before[member.name]:
                raise ValueError("Preserved old933 archive bytes differ")
    destination.mkdir()
    (destination / "registered-v1-resources.tar.gz").write_bytes(buffer.getvalue())
    (destination / "reviewed-plan.json").write_bytes(encoded(ledger))
    (destination / "registered-v1-resource-index.json").write_bytes(
        encoded({name: {"sha256": sha(body), "bytes": len(body)} for name, body in before.items()})
    )
    (destination / "registered-v1-archive-sha256.txt").write_text(sha(buffer.getvalue()) + "\n")
    for name, body in outputs.items():
        (root / name).write_bytes(body)
    # Original namespace, v1 snapshots copied there, and all scientific bodies stay intact.
    return ledger


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--write-reviewed", action="store_true")
    parser.add_argument("--plan-sha")
    parser.add_argument("--contract-sha")
    parser.add_argument("--authority-sha")
    args = parser.parse_args()
    if args.write_reviewed:
        result = write_reviewed(
            args.root,
            plan_sha=args.plan_sha,
            contract_sha=args.contract_sha,
            authority_sha=args.authority_sha,
        )
    else:
        _, _, result = proposal(args.root)
    print(json.dumps(result, indent=2))
