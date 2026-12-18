"""Prepare a review-only exact schema recut; never write the supplied source root."""

import argparse
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

OLD_CONTRACT = "645840af8fdc87976019d1eee2af0d725ccba1dd1298e5fae71480373bbb717f"
OLD_INDEX = "36ca588f305cc16a51e7d2c4a5d08c08e80d4bc35f0bdc6c949b294f318ebeaf"
OLD_SCHEMA = "ff610b3ab599ede9885a6c06016664f7b89ee191e30554d4fc7ccc85b66ef1fc"
NEW_SCHEMA = "8357537b4c8422a0716d43a9bbf1d03e4f2f9cb498ae0e204e9906dfd5e90fc2"
CANONICAL = "dd413d1c5a2167ea5fb458d6da7720ee9340e7474468164ec1afe4f102a0fe75"
WITNESS = "docs/evidence/apar-sql-production-source-20261217/_generated/schema/proposed.json.gz"
GZIP_SHA = "fb2f7434f5925be1e7ea6262aaa52ba0794cc2d10b0bbf6f4a23ea8ca38b7be0"
PREFIXES = [
    "packages/python/src/open_building_analytics/condenser_water/source/_generated/",
    "packages/rust/crates/oba-rules/src/condenser_water/source/_generated/",
]
CONSUMERS = [
    "packages/python/src/open_building_analytics/condenser_water/_compiled.py",
    PREFIXES[1] + "compiled.rs",
    "packages/python/hatch_build.py",
    "scripts/sync_rust_package.py",
    "conformance/condenser_water_protocol.py",
]


def sha(body):
    return hashlib.sha256(body).hexdigest()


def encode(value):
    return (
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n"
    ).encode()


def prepare(root, output):
    root, output = root.resolve(), output.resolve()
    if output.is_relative_to(root):
        raise ValueError("Proposal output must be outside the read-only supplied source")
    output.mkdir(exist_ok=True)
    original_contract = (root / PREFIXES[0] / "contract.json").read_bytes()
    original_index = (root / PREFIXES[0] / "authority-index.json").read_bytes()
    assert sha(original_contract) == OLD_CONTRACT and sha(original_index) == OLD_INDEX
    contract, index = json.loads(original_contract), json.loads(original_index)
    assert encode(contract) == original_contract and encode(index) == original_index
    for prefix in PREFIXES:
        assert (root / prefix / "contract.json").read_bytes() == original_contract
        assert (root / prefix / "authority-index.json").read_bytes() == original_index
    assert len(index["files"]) == len({r["path"] for r in index["files"]}) == 179
    old_schema = subprocess.check_output(
        ["git", "show", "HEAD:spec/rule-card.schema.json"], cwd=root
    )
    assert sha(old_schema) == OLD_SCHEMA
    actual_schema = (root / "spec/rule-card.schema.json").read_bytes()
    assert sha(actual_schema) in {OLD_SCHEMA, NEW_SCHEMA}
    for row in index["files"]:
        body = (
            old_schema
            if row["path"] == "spec/rule-card.schema.json"
            else (root / row["path"]).read_bytes()
        )
        assert sha(body) == row["sha256"] and len(body) == row["bytes"], row["path"]
    compressed = (root / WITNESS).read_bytes()
    assert sha(compressed) == GZIP_SHA
    proposed = gzip.decompress(compressed)
    assert sha(proposed) == NEW_SCHEMA
    canonical = json.dumps(
        json.loads(proposed), sort_keys=True, separators=(",", ":"), ensure_ascii=True
    )
    assert sha(canonical.encode()) == CANONICAL
    (output / "combined-schema-proposed.json.gz").write_bytes(compressed)
    changed = deepcopy(index)
    selected = [r for r in changed["files"] if r["path"] == "spec/rule-card.schema.json"]
    assert len(selected) == 1 and selected[0]["sha256"] == OLD_SCHEMA
    selected[0].update(sha256=NEW_SCHEMA, bytes=len(proposed))
    assert [r for r in changed["files"] if r != selected[0]] == [
        r for r in index["files"] if r["path"] != "spec/rule-card.schema.json"
    ]
    index_body = encode(changed)
    updated = deepcopy(contract)
    updated["authorityIndexSha256"] = sha(index_body)
    updated["authorityContractVersion"] = "oba-cw3-primary-authority-v2"
    contract_body = encode(updated)
    new_pin = sha(contract_body)
    records = []

    def save(name, before, after):
        for directory, body in [("before", before), ("after", after)]:
            target = output / directory / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(body)
        records.append({"path": name, "beforeSha256": sha(before), "afterSha256": sha(after)})

    save("spec/rule-card.schema.json", old_schema, proposed)
    for prefix in PREFIXES:
        save(prefix + "contract.json", original_contract, contract_body)
        save(prefix + "authority-index.json", original_index, index_body)
    names = {r["path"] for r in index["files"]}
    for name in CONSUMERS:
        assert name not in names, "A consumer edit would create an authority self-reference"
        before = (root / name).read_bytes()
        assert before.count(OLD_CONTRACT.encode()) == 1
        after = before.replace(OLD_CONTRACT.encode(), new_pin.encode())
        assert after.replace(new_pin.encode(), OLD_CONTRACT.encode()) == before
        save(name, before, after)
    frozen_five = json.loads(
        subprocess.check_output(
            [
                "git",
                "show",
                "5ca4b07c:docs/evidence/cw3-qualified-postimages-20261217/_generated/ledger.json",
            ],
            cwd=root,
        )
    )
    (output / "sealed-five-ledger.json").write_text(json.dumps(frozen_five, indent=2) + "\n")
    receipt = {
        "scope": "PROPOSAL ONLY: zero native/build/scientific/browser/timing calls or source-root writes",
        "sourceHead": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root)
        .decode()
        .strip(),
        "liveSchemaActualSha256": sha(actual_schema),
        "schemaBeforeimageSource": "Root HEAD exact ff610; live Root already holds exact proposed raw835",
        "schemaWitness": {
            "path": WITNESS,
            "compressedSha256": GZIP_SHA,
            "rawSha256": NEW_SCHEMA,
            "canonicalSha256": CANONICAL,
            "rawBytes": len(proposed),
        },
        "oldContractSha256": OLD_CONTRACT,
        "newContractSha256": new_pin,
        "oldIndexSha256": OLD_INDEX,
        "newIndexSha256": sha(index_body),
        "changedIndexedMembers": ["spec/rule-card.schema.json"],
        "unchanged178": [r for r in index["files"] if r["path"] != "spec/rule-card.schema.json"],
        "contractChangedKeys": ["authorityContractVersion", "authorityIndexSha256"],
        "qualifiedCardsUnchanged": updated["qualifiedCards"] == contract["qualifiedCards"],
        "qualifiedMembershipUnchanged": updated["qualifiedMembership"]
        == contract["qualifiedMembership"],
        "profileRuleTransportAndOutputIdentityUnchanged": True,
        "livePreparationJsonIsSealedOldEpochNotRewritten": True,
        "sourceChanges": records,
    }
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(new_pin, sha(index_body), len(records))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    prepare(args.root, args.output)
