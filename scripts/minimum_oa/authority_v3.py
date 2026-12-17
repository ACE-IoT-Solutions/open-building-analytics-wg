"""One historical OA cfg(test) witness; current portable source is build tooling only."""

import json
from pathlib import Path

from scripts.minimum_oa import authority_v2 as v2

EVIDENCE = Path("docs/evidence/oa1-authority-v3-portable-tests-20261217/_generated")
CONTRACT_SHA = "51e1f8acd143cd7ab28ca70c1865225ce89be05a57493dbc15328691077a752e"
INDEX_SHA = "186a6c8b24c6568b89113e9c88631f1315e84e9f8129c6a257a9d7bebfbc0290"
TEST_SOURCE = "packages/rust/crates/oba-rules/src/oa1_candidate/tests.rs"
TEST_WITNESS = (EVIDENCE / "historical/oa1-candidate-tests.rs.witness").as_posix()
OLD_TEST_SHA = "336f994a28e363998f7238ae6372c8154730a67c10fd9f39281d515ba1595310"
NEW_TEST_SHA = "07e298ddb2ca5326d15cac92ab8be1858b0aac8923e06911c92eef7d3d5348cc"
VERSION = "oba-oa1-registered-authority-v3"


def snapshots(root):
    def frozen(name, expected):
        body = v2.resource(root, (EVIDENCE / "v2" / name).as_posix())
        if v2.sha(body) != expected:
            raise ValueError("Frozen OA authority-v2 preimage differs")
        return json.loads(body)

    contract = frozen("contract.json", v2.V2_CONTRACT)
    index = frozen("authority-index.json", v2.V2_INDEX)
    found = [row for row in index["files"] if row["path"] == TEST_SOURCE]
    if found != [{"path": TEST_SOURCE, "sha256": OLD_TEST_SHA}]:
        raise ValueError("Expected exactly the old OA cfg(test) source witness")
    found[0]["path"] = TEST_WITNESS
    index["files"].sort(key=lambda row: row["path"])
    authority = v2.encoded(index)
    contract["authorityIndexSha256"] = v2.sha(authority)
    contract["authorityContractVersion"] = VERSION
    contract["historicalTestRefs"] = [
        {
            "originalPath": TEST_SOURCE,
            "path": TEST_WITNESS,
            "sha256": OLD_TEST_SHA,
            "scope": "Historical cfg(test) assertion/source witness; portable fixture-root adaptation is source tooling only.",
        }
    ]
    contract["currentSourceToolingRefs"] = [
        {
            "path": TEST_SOURCE,
            "sha256": NEW_TEST_SHA,
            "scope": "Source authoring/report guard only; not an installed runtime resource.",
        }
    ]
    body = v2.encoded(contract)
    if v2.sha(body) != CONTRACT_SHA or v2.sha(authority) != INDEX_SHA:
        raise ValueError("Unreviewed OA authority-v3 output")
    return body, authority


def source_tooling(root):
    contract = v2.checked_contract(root)
    if contract.get("authorityContractVersion") != VERSION:
        raise ValueError("Portable OA source requires exact authority-v3")
    old = v2.resource(root, TEST_WITNESS, historical=True)
    new = v2.resource(root, TEST_SOURCE, historical=True)
    if v2.sha(old) != OLD_TEST_SHA or v2.sha(new) != NEW_TEST_SHA:
        raise ValueError("Portable OA source-tooling hash differs")
    if old.count(b'.join("../../../..")') != 1 or new != old.replace(
        b'.join("../../../..")', b'.join("_generated/test-fixtures")'
    ):
        raise ValueError("OA portable source changed beyond one fixture-root literal")
