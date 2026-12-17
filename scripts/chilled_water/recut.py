"""Draft exact two-member CHW metadata recut; no scientific evaluator or canonical writes."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

from scripts.chilled_water.validate import validate

EVIDENCE = Path("docs/evidence/joint-r17-apar-schema-chw-recut-20261217/_generated")
OLD_CONTRACT = "cc8382881f8f270c70946750e8664050e45a3321518cf370a1b59003586807f3"
OLD_AUTHORITY = "d216c41bcf164af4676aa23f8000c00359ddc88ba86c8393ed75778d95621ed4"
MEMBERS = {
    "spec/rule-card.schema.json": (
        "rule-card-before.json",
        "rule-card-proposed.json",
        "defbe0c8a5580782f86aaab792b3b5d1ceca36ecb27de2fbee8e780ea9c3ce0f",
        "d419186d959312bcdbd6c86923f5c6adf7cbdd6de46f8c050825265f8f85196d",
    ),
    "rules/openfdd/chw-1/notes.md": (
        "chw-notes/chw-notes-before.md",
        "chw-notes/chw-notes-proposed.md",
        "0881a1d82b9caa88658f49cb789416a6c912b37aadc30d0006037781b520eeae",
        "ec494244f02e05a94c0002ed50732e3e161a642aa0d5b36d471702a71d12659d",
    ),
}
NATIVE = (
    Path("packages/python/src/open_building_analytics/chilled_water"),
    Path("packages/rust/crates/oba-rules/src/chilled_water"),
)
QUALIFIED = Path("docs/evidence/chw1-registered-sdk-recut-20261217/_generated/qualified-postimages")
REGISTRY_SHA = "dace71821ce0734c74f4a8f74ca9db41e52ce4d9415a6aadb15bd0f5d7fcfaa3"


def sha(body):
    return hashlib.sha256(body).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


def pinned(root, name, expected):
    body = (Path(root) / EVIDENCE / name).read_bytes()
    if sha(body) != expected:
        raise ValueError("Frozen recut witness differs: " + name)
    return body


def snapshots(root):
    """Construct proposed snapshots in memory from old pins and exact reviewed overlays."""
    old_contract = pinned(root, "registered-v1/contract.json", OLD_CONTRACT)
    old_index = pinned(root, "registered-v1/authority-index.json", OLD_AUTHORITY)
    contract, index = json.loads(old_contract), json.loads(old_index)
    names = [row["path"] for row in index["files"]]
    if len(names) != 933 or len(set(names)) != 933:
        raise ValueError("Frozen old933 membership differs")
    if not set(MEMBERS) <= set(names):
        raise ValueError("Reviewed metadata members absent from authority")
    proposed = deepcopy(index)
    for row in proposed["files"]:
        if row["path"] in MEMBERS:
            before, after, old_sha, new_sha = MEMBERS[row["path"]]
            if row["sha256"] != old_sha:
                raise ValueError("Old authority member pin differs")
            pinned(root, "witnesses/" + before, old_sha)
            pinned(root, "witnesses/" + after, new_sha)
            row["sha256"] = new_sha
    index_body = encoded(proposed)
    contract["authorityIndexSha256"] = sha(index_body)
    contract["authorityContractVersion"] = "oba-chw1-registered-authority-v2"
    return encoded(contract), index_body


def resources(root, *, require_postimage=False):
    """Verify all933 actual bytes; retain old copies separately for the later archive."""
    root = Path(root)
    old = json.loads(pinned(root, "registered-v1/authority-index.json", OLD_AUTHORITY))
    before, after = {}, {}
    for row in old["files"]:
        name = row["path"]
        body = (root / name).read_bytes()
        if name in MEMBERS:
            old_name, new_name, old_sha, new_sha = MEMBERS[name]
            permitted = {new_sha} if require_postimage else {old_sha, new_sha}
            if sha(body) not in permitted:
                raise ValueError("Unreviewed recut member bytes: " + name)
            before[name] = pinned(root, "witnesses/" + old_name, old_sha)
            after[name] = pinned(root, "witnesses/" + new_name, new_sha)
        else:
            if sha(body) != row["sha256"]:
                raise ValueError("Unrelated immutable CHW authority changed: " + name)
            before[name] = after[name] = body
    if set(before) != set(after) or len(before) != 933:
        raise ValueError("CHW recut altered933 membership")
    return before, after


def prepared(root):
    """Compatibility for future installed v2 snapshots; historical writer stays blocked."""
    root = Path(root)
    availability = validate(root)["availability"]
    contract_body, authority_body = snapshots(root)
    for directory in NATIVE:
        source = root / directory / "source/_generated"
        if (source / "contract.json").read_bytes() != contract_body or (
            source / "authority-index.json"
        ).read_bytes() != authority_body:
            raise ValueError("Recut snapshots are not the exact reviewed v2 pair")
    _, current = resources(root, require_postimage=True)
    contract = json.loads(contract_body)
    qualified = {}
    for name in contract["mutableQualificationFiles"]:
        body = (root / QUALIFIED / name).read_bytes()
        expected = {
            contract["cardPath"]: contract["qualifiedCardSha256"],
            contract["manifestPath"]: contract["qualifiedManifestSha256"],
            "spec/evaluation-profiles/registry.json": REGISTRY_SHA,
        }[name]
        if sha(body) != expected:
            raise ValueError("Original qualification metadata blueprint differs")
        qualified[name] = body
    return (
        current,
        contract_body,
        authority_body,
        qualified,
        {
            "namespace": EVIDENCE.as_posix(),
            "registeredContractSha256": sha(contract_body),
            "immutableAuthorityFiles": 933,
            "expectedCaseIdsUnchanged": True,
            "allLiveCapabilitiesNIM": availability == "metadata_only",
            "liveProfileAvailability": availability,
            "noEvaluatorExecution": True,
            "originalLedgerPreserved": True,
        },
    )
