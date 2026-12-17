"""One cfg(test) historical witness move; portable-source guard is not runtime input."""

import json
from pathlib import Path

from scripts.chilled_water import authority_v3 as v3

EVIDENCE = Path("docs/evidence/chw1-authority-v4-portable-tests-20261217/_generated")
CONTRACT_SHA = "fb1445802114ab3f1cf3f0d1442c117baf65b242133db90dd097b66789862e72"
INDEX_SHA = "6f1d6a6a9385ac91f03366f84a354f1f347d5f2d4b0e6774fb872228c27d72aa"
TEST_SOURCE = "packages/rust/crates/oba-rules/src/chw1_candidate/tests.rs"
TEST_WITNESS = (EVIDENCE / "historical/chw1-candidate-tests.rs.witness").as_posix()
OLD_TEST_SHA = "ec2a61322237beb2db70c450cae6c72e0b907961511409582c6a0a28a2ad7238"
NEW_TEST_SHA = "615960378b3ece70b7aa46be1b9a7a11862e47e556f0f4a8439e9447c6483e44"
VERSION = "oba-chw1-registered-authority-v4"


def resource(root, name, *, source_tooling=False):
    if name == TEST_WITNESS or source_tooling:
        target = Path(root).resolve()
        for part in Path(name).parts:
            target = target / part
            if target.is_symlink():
                raise ValueError("CHW historical test/tooling must not borrow a symlink")
    return v3.resource(root, name)


def snapshots(root):
    def frozen(name, expected):
        body = resource(root, (EVIDENCE / "v3" / name).as_posix())
        if v3.sha(body) != expected:
            raise ValueError("Frozen authority-v3 preimage differs")
        return json.loads(body)

    contract = frozen("contract.json", v3.V3_CONTRACT)
    index = frozen("authority-index.json", v3.V3_INDEX)
    found = [row for row in index["files"] if row["path"] == TEST_SOURCE]
    if found != [{"path": TEST_SOURCE, "sha256": OLD_TEST_SHA}]:
        raise ValueError("Expected exactly the old cfg(test) source witness")
    found[0]["path"] = TEST_WITNESS
    index["files"].sort(key=lambda row: row["path"])
    index_body = v3.encoded(index)
    contract["authorityIndexSha256"] = v3.sha(index_body)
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
    body = v3.encoded(contract)
    if v3.sha(body) != CONTRACT_SHA or v3.sha(index_body) != INDEX_SHA:
        raise ValueError("Unreviewed authority-v4 output")
    return body, index_body


def pair(root):
    contract = None
    for directory in v3.NATIVE:
        source = Path(root) / directory / "source/_generated"
        body = (source / "contract.json").read_bytes()
        index = (source / "authority-index.json").read_bytes()
        if v3.sha(body) != CONTRACT_SHA or v3.sha(index) != INDEX_SHA:
            raise ValueError("Native snapshots are not the exact reviewed authority-v4 pair")
        contract = json.loads(body)
    return contract


def source_tooling(root):
    pair(root)
    old = resource(root, TEST_WITNESS)
    new = resource(root, TEST_SOURCE, source_tooling=True)
    if v3.sha(old) != OLD_TEST_SHA or v3.sha(new) != NEW_TEST_SHA:
        raise ValueError("Portable CHW source-tooling hash differs")
    if old.count(b'.join("../../../..")') != 1 or new != old.replace(
        b'.join("../../../..")', b'.join("_generated/test-fixtures")'
    ):
        raise ValueError("CHW portable source changed beyond its one fixture-root literal")


def resources(root):
    pair(root)
    source = Path(root) / v3.NATIVE[0] / "source/_generated/authority-index.json"
    result = {}
    for row in json.loads(source.read_bytes())["files"]:
        body = resource(root, row["path"])
        if row["path"] in result or v3.sha(body) != row["sha256"]:
            raise ValueError("Immutable CHW authority changed: " + row["path"])
        result[row["path"]] = body
    if len(result) != 933:
        raise ValueError("CHW authority must retain all933 byte witnesses")
    return result


def prepared(root):
    from scripts.chilled_water.recut import QUALIFIED, REGISTRY_SHA
    from scripts.chilled_water.validate import validate

    root = Path(root)
    availability = validate(root)["availability"]
    source_tooling(root)
    body, index = snapshots(root)
    current = resources(root)
    contract = json.loads(body)
    expected = {
        contract["cardPath"]: contract["qualifiedCardSha256"],
        contract["manifestPath"]: contract["qualifiedManifestSha256"],
        "spec/evaluation-profiles/registry.json": REGISTRY_SHA,
    }
    qualified = {}
    for name in contract["mutableQualificationFiles"]:
        value = resource(root, (QUALIFIED / name).as_posix())
        if v3.sha(value) != expected[name]:
            raise ValueError("Original qualification metadata blueprint differs")
        qualified[name] = value
    return (
        current,
        body,
        index,
        qualified,
        {
            "authorityContractVersion": VERSION,
            "namespace": EVIDENCE.as_posix(),
            "registeredContractSha256": CONTRACT_SHA,
            "immutableAuthorityFiles": 933,
            "expectedCaseIdsUnchanged": True,
            "liveProfileAvailability": availability,
            "allLiveCapabilitiesNIM": availability == "metadata_only",
            "noEvaluatorExecution": True,
            "originalV1V2ProofPreserved": True,
            "originalV3ProofPreserved": True,
            "historicalSchemaWitnessOnly": v3.SCHEMA_WITNESS,
            "historicalTestWitnessOnly": TEST_WITNESS,
            "portableSourceToolingNotRuntimeResource": TEST_SOURCE,
        },
    )
