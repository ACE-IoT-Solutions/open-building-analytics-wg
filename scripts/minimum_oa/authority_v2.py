"""Exact21 historical catalog witnesses; no OA science, expectation or live metadata writer."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path, PurePosixPath

EVIDENCE = Path("docs/evidence/oa1-authority-v2-20261217/_generated")
V1_CONTRACT = "b27ed9cd538549b8ea0bd919a7dcf8b11e02327e159467fd884494b06ec3982a"
V1_INDEX = "057989c84008bafd01b9fd7cdcc31e875208d869a9e16268c47ed6c1017e5c46"
V2_CONTRACT = "8c6ffb4badedf4a23f16b42ac7ece8b8b705c20c4d1a7193f35b380728d7d652"
V2_INDEX = "52d0eba2cc0988b81d9a190e8ef1cd50fe68d1fa2339dc1bd833ce52d1801343"
REFS_SHA = "e80e6573eb8a4be516f746af09a4dfabc306901fbcf15f5e009361be29400290"
NATIVE = (
    Path("packages/python/src/open_building_analytics/minimum_oa/source/_generated"),
    Path("packages/rust/crates/oba-rules/src/minimum_oa/source/_generated"),
)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


def resource(root, name, *, historical=False):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name:
        raise ValueError("Unsafe OA authority reference")
    root = Path(root).resolve()
    target = root
    for part in path.parts:
        target = target / part
        if historical and target.is_symlink():
            raise ValueError("Historical OA witness must not borrow a symlink target")
    if not target.resolve().is_relative_to(root):
        raise ValueError("OA authority escapes its own root")
    return target.read_bytes()


def frozen(root, name, expected):
    body = resource(root, (EVIDENCE / name).as_posix())
    if sha(body) != expected:
        raise ValueError("Frozen OA migration preimage changed")
    return body


def snapshots(root):
    contract = json.loads(frozen(root, "v1/contract.json", V1_CONTRACT))
    index = json.loads(frozen(root, "v1/authority-index.json", V1_INDEX))
    refs = json.loads(frozen(root, "historical-refs.json", REFS_SHA))
    mapping = {row["originalPath"]: row for row in refs}
    names = {row["path"] for row in index["files"]}
    if (
        len(refs) != 21
        or len(mapping) != 21
        or len(names) != len(index["files"])
        or len(names) != 1251
    ):
        raise ValueError("OA historical migration membership differs")
    proposed = deepcopy(index)
    for row in proposed["files"]:
        if row["path"] in mapping:
            ref = mapping[row["path"]]
            if row["sha256"] != ref["sha256"] or ref["path"] in names:
                raise ValueError("OA historical path/hash collision")
            row["path"] = ref["path"]
    proposed["files"].sort(key=lambda row: row["path"])
    index_body = encoded(proposed)
    contract["authorityIndexSha256"] = sha(index_body)
    contract["authorityContractVersion"] = "oba-oa1-registered-authority-v2"
    contract["historicalAuthoringRefs"] = refs
    body = encoded(contract)
    if sha(body) != V2_CONTRACT or sha(index_body) != V2_INDEX:
        raise ValueError("Unreviewed OA authority-v2 output")
    return body, index_body


def checked_contract(root):
    """Exactly recognized physical native pairs; unknown or split epochs cannot project."""
    body = resource(root, (NATIVE[0] / "contract.json").as_posix())
    version = sha(body)
    from scripts.minimum_oa.authority_v3 import CONTRACT_SHA, INDEX_SHA

    expected_index = {V1_CONTRACT: V1_INDEX, V2_CONTRACT: V2_INDEX, CONTRACT_SHA: INDEX_SHA}.get(
        version
    )
    if expected_index is None:
        raise ValueError("Unknown OA authority contract")
    contract = json.loads(body)
    for source in NATIVE:
        if resource(root, (source / "contract.json").as_posix()) != body:
            raise ValueError("Split OA native authority contracts")
        index = resource(root, (source / "authority-index.json").as_posix())
        if sha(index) != expected_index or contract["authorityIndexSha256"] != expected_index:
            raise ValueError("Unknown OA authority index")
    return contract


def preservation_refs(root, preserved):
    """Preservation manifest stays exact; only declared original members change read location."""
    contract = checked_contract(root)
    authoring = contract.get("historicalAuthoringRefs", [])
    tests = contract.get("historicalTestRefs", [])
    refs = authoring + tests
    mapping = {row["originalPath"]: row for row in refs}
    if (
        (authoring and len(authoring) != 21)
        or (tests and len(tests) != 1)
        or len(mapping) != len(refs)
    ):
        raise ValueError("Historical OA refs differ")
    seen = set()
    output = []
    for item in preserved["files"]:
        ref = mapping.get(item["path"])
        if ref is None:
            output.append(item)
        else:
            if item["sha256"] != ref["sha256"] or item["path"] in seen:
                raise ValueError("Historical OA preservation binding differs")
            seen.add(item["path"])
            body = resource(root, ref["path"], historical=True)
            if sha(body) != ref["sha256"]:
                raise ValueError("Historical OA witness differs")
            output.append({"path": ref["path"], "sha256": ref["sha256"]})
    if seen != mapping.keys():
        raise ValueError("Historical OA refs lack exact preservation membership")
    return output


def resources(root):
    contract = checked_contract(root)
    source = NATIVE[0]
    index = json.loads(resource(root, (source / "authority-index.json").as_posix()))
    historical = {row["path"] for row in contract.get("historicalAuthoringRefs", [])}
    historical.update(row["path"] for row in contract.get("historicalTestRefs", []))
    result = {}
    for item in index["files"]:
        name = item["path"]
        body = resource(root, name, historical=name in historical)
        if name in result or sha(body) != item["sha256"]:
            raise ValueError("Immutable OA authority changed: " + name)
        result[name] = body
    if len(result) != 1251:
        raise ValueError("OA authority must retain all1251 members")
    return result
