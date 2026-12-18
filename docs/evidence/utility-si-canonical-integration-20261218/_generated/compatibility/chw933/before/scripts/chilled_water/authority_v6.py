"""Exact reviewed CHW v6 source assembly; no scientific execution or snapshot writer."""

import json
from pathlib import Path

from scripts.chilled_water import authority_v4 as v4

CONTRACT_SHA = "aa13ed16f30428876a5c1e34401244f9c4e0080191f5cddcd3a47436f743bc85"
INDEX_SHA = "7aa21d84e7f9f7681717253bb25f613c8a3059d92daae098189998544c757723"
VERSION = "oba-chw1-registered-authority-v6"
PUBLIC_TEST = "packages/rust/crates/oba-rules/src/chilled_water/tests.rs"
PUBLIC_TEST_SHA = "f17a2f904e46128a082a07cea2b05b669a048af16f331ac4a5a699b87a9addca"
HISTORY = Path("docs/evidence/chw-v6-normal-tooling-20261217/_generated/v4-metadata")
METADATA = {"spec/VERSION", "spec/roles/oba-roles.json", "spec/compatibility.json"}


def pair(root):
    """Both native mirrors must own the one exact reviewed pair, without aliases."""
    result = None
    for directory in v4.v3.NATIVE:
        prefix = directory / "source/_generated"
        body = v4.resource(root, (prefix / "contract.json").as_posix(), source_tooling=True)
        index = v4.resource(root, (prefix / "authority-index.json").as_posix(), source_tooling=True)
        if v4.v3.sha(body) != CONTRACT_SHA or v4.v3.sha(index) != INDEX_SHA:
            raise ValueError("Native snapshots are not the exact reviewed authority-v6 pair")
        result = json.loads(body), json.loads(index)
    assert result is not None
    return result


def source_tooling(root):
    contract, _ = pair(root)
    for ref in contract["currentSourceToolingRefs"]:
        body = v4.resource(root, ref["path"], source_tooling=True)
        if v4.v3.sha(body) != ref["sha256"]:
            raise ValueError("CHW v6 source-tooling hash differs: " + ref["path"])
    old = v4.resource(root, v4.TEST_WITNESS, source_tooling=True)
    current = v4.resource(root, v4.TEST_SOURCE, source_tooling=True)
    if v4.v3.sha(old) != v4.OLD_TEST_SHA or current != old.replace(
        b'.join("../../../..")', b'.join("_generated/test-fixtures")'
    ):
        raise ValueError("CHW historical test changed beyond reviewed fixture-root literal")


def resources(root):
    _, index = pair(root)
    result = {}
    for row in index["files"]:
        body = v4.resource(root, row["path"], source_tooling=True)
        if row["path"] in result or v4.v3.sha(body) != row["sha256"]:
            raise ValueError("Immutable CHW authority changed: " + row["path"])
        result[row["path"]] = body
    if len(result) != 933:
        raise ValueError("CHW authority must retain all933 byte witnesses")
    return result


def qualified_metadata(root):
    """Qualify only the exact own CHW reference; retain foreign registry entries."""
    contract, _ = pair(root)
    expected = {"path": contract["manifestPath"], "sha256": contract["qualifiedManifestSha256"]}
    from scripts.chilled_water.recut import QUALIFIED

    result = {}
    for name, digest in (
        (contract["cardPath"], contract["qualifiedCardSha256"]),
        (contract["manifestPath"], contract["qualifiedManifestSha256"]),
    ):
        body = v4.resource(root, (QUALIFIED / name).as_posix(), source_tooling=True)
        if v4.v3.sha(body) != digest:
            raise ValueError("Original CHW qualification blueprint differs")
        result[name] = body
    registry_path = "spec/evaluation-profiles/registry.json"
    registry = json.loads(v4.resource(root, registry_path, source_tooling=True))
    # validate() already checked the actual own metadata-only/qualified reference.
    registry["profiles"][contract["profileId"]] = expected
    result[registry_path] = v4.v3.encoded(registry)
    return result


def prepared(root):
    from scripts.chilled_water.validate import validate

    root = Path(root)
    availability = validate(root)["availability"]
    source_tooling(root)
    current = resources(root)
    prefix = v4.v3.NATIVE[0] / "source/_generated"
    return (
        current,
        (root / prefix / "contract.json").read_bytes(),
        (root / prefix / "authority-index.json").read_bytes(),
        qualified_metadata(root),
        {
            "authorityContractVersion": VERSION,
            "registeredContractSha256": CONTRACT_SHA,
            "immutableAuthorityFiles": 933,
            "expectedCaseIdsUnchanged": True,
            "liveProfileAvailability": availability,
            "allLiveCapabilitiesNIM": availability == "metadata_only",
            "noEvaluatorExecution": True,
            "originalV4ProofPreserved": True,
            "foreignProfileQualificationInferred": False,
        },
    )
