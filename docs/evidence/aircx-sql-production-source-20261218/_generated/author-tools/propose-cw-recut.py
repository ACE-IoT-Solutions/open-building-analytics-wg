"""Data-only proposed CW179 metadata recut; no authority source or canonical writes."""

import gzip
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd()
BASE = "969616d0e653c89a64c30f99d02b20e2b64ca479"
OUT = ROOT / "docs/evidence/aircx-sql-production-source-20261218/_generated/cw-recut"


def raw(path):
    return subprocess.check_output(["git", "show", BASE + ":" + path])


def sha(body):
    return hashlib.sha256(body).hexdigest()


def encoded(value):
    return (
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n"
    ).encode()


def save(lane, path, body):
    p = OUT / lane / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(body)


r = "packages/rust/crates/oba-rules/src/condenser_water/source/_generated/"
p = "packages/python/src/open_building_analytics/condenser_water/source/_generated/"
contract_raw = raw(r + "contract.json")
index_raw = raw(r + "authority-index.json")
assert raw(p + "contract.json") == contract_raw and raw(p + "authority-index.json") == index_raw
contract = json.loads(contract_raw)
index = json.loads(index_raw)
assert len(index["files"]) == 179 and len({x["path"] for x in index["files"]}) == 179
for item in index["files"]:
    assert sha(raw(item["path"])) == item["sha256"]
schema = gzip.decompress(
    (
        ROOT
        / "docs/evidence/aircx-sql-production-source-20261218/_generated/schema/proposed.json.gz"
    ).read_bytes()
)
changed = []
for item in index["files"]:
    if item["path"] == "spec/rule-card.schema.json":
        item["sha256"] = sha(schema)
        if "bytes" in item:
            item["bytes"] = len(schema)
        changed.append(item["path"])
assert changed == ["spec/rule-card.schema.json"]
index_new = encoded(index)
contract["authorityContractVersion"] = "oba-cw3-primary-authority-v4"
contract["authorityIndexSha256"] = sha(index_new)
contract_new = encoded(contract)
assert contract["qualifiedMembership"] == json.loads(contract_raw)["qualifiedMembership"]
assert contract["qualifiedCards"] == json.loads(contract_raw)["qualifiedCards"]
changes = {
    r + "authority-index.json": index_new,
    p + "authority-index.json": index_new,
    r + "contract.json": contract_new,
    p + "contract.json": contract_new,
}
sites = [
    "conformance/condenser_water_protocol.py",
    "packages/python/hatch_build.py",
    "packages/python/src/open_building_analytics/condenser_water/_compiled.py",
    r + "compiled.rs",
    "scripts/sync_rust_package.py",
]
for path in sites:
    before = raw(path)
    assert before.count(sha(contract_raw).encode()) == 1
    changes[path] = before.replace(sha(contract_raw).encode(), sha(contract_new).encode())
rows = []
for path, after in changes.items():
    before = raw(path)
    save("before", path, before)
    save("proposed", path, after)
    rows.append(
        dict(
            path=path,
            before=sha(before),
            proposed=sha(after),
            bytesBefore=len(before),
            bytesProposed=len(after),
        )
    )
for item in contract["qualifiedCards"] + [contract["qualifiedMembership"]]:
    assert sha(raw(item["path"])) == item["sha256"]
registry_path = "spec/evaluation-profiles/registry.json"
qualified = [
    *contract["qualifiedCards"],
    contract["qualifiedMembership"],
    dict(path=registry_path, sha256=sha(raw(registry_path))),
]
receipt = dict(
    status="PROPOSAL ONLY; Root-owned application and actual installed qualification required",
    baseline=BASE,
    authorityCount=179,
    changedAuthorityPaths=changed,
    unchangedAuthorityMembers=178,
    oldContractSha256=sha(contract_raw),
    proposedContractSha256=sha(contract_new),
    oldIndexSha256=sha(index_raw),
    proposedIndexSha256=sha(index_new),
    proposedSchemaRawSha256=sha(schema),
    qualifiedFiveUnchanged=qualified,
    postimages=rows,
    scientificCalls=0,
)
(OUT / "receipt.json").write_bytes((json.dumps(receipt, indent=2) + "\n").encode())
print(sha(contract_new), sha(index_new), len(rows))
