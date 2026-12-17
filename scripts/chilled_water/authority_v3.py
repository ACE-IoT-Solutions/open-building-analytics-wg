"""Move one historical authoring witness; never rerender CHW science or expectations."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path, PurePosixPath

EVIDENCE = Path("docs/evidence/chw1-authority-v3-20261217/_generated")
V2_CONTRACT = "73103ee110446cf3bad8d1e0a884b9b32adc477484e3936827e33adb6a1db448"
V2_INDEX = "61da248dff929434f12358fc6d4e712482214c24079bdbd2087ef8a332b2195a"
V3_CONTRACT = "6eb3d0996c5a070e9ca827eaf7897676ae481882baa6173b62b0bd126880a41b"
V3_INDEX = "84ff775512bf7c96cd0955f70cf23f3c1bc797a19bddd3f2a74c0fbb3c11b2f2"
LIVE_SCHEMA = "spec/rule-card.schema.json"
SCHEMA_WITNESS = (
    "docs/evidence/joint-r17-apar-schema-chw-recut-20261217/"
    "_generated/witnesses/rule-card-proposed.json"
)
SCHEMA_SHA = "d419186d959312bcdbd6c86923f5c6adf7cbdd6de46f8c050825265f8f85196d"
VERSION = "oba-chw1-registered-authority-v3"
NATIVE = (
    Path("packages/python/src/open_building_analytics/chilled_water"),
    Path("packages/rust/crates/oba-rules/src/chilled_water"),
)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


def resource(root, name):
    """Read actual bytes; the newly classified witness cannot borrow a symlink."""
    relative = PurePosixPath(name)
    if relative.is_absolute() or ".." in relative.parts or "\\" in name:
        raise ValueError("Unsafe CHW authority path")
    target = Path(root).resolve()
    for part in relative.parts:
        target = target / part
        if name == SCHEMA_WITNESS and target.is_symlink():
            raise ValueError("CHW authority must not borrow a symlink target")
    if not target.is_file():
        raise ValueError("Missing CHW authority file: " + name)
    return target.read_bytes()


def v2(root):
    bodies = {}
    for name, expected in (("contract.json", V2_CONTRACT), ("authority-index.json", V2_INDEX)):
        body = resource(root, (EVIDENCE / "v2" / name).as_posix())
        if sha(body) != expected:
            raise ValueError("Frozen authority-v2 preimage differs")
        bodies[name] = body
    contract = json.loads(bodies["contract.json"])
    index = json.loads(bodies["authority-index.json"])
    if contract["authorityIndexSha256"] != V2_INDEX:
        raise ValueError("Authority-v2 contract/index pair differs")
    names = [row["path"] for row in index["files"]]
    if len(names) != 933 or len(set(names)) != 933 or SCHEMA_WITNESS in names:
        raise ValueError("Frozen933 member identities differ")
    if [row for row in index["files"] if row["path"] == LIVE_SCHEMA] != [
        {"path": LIVE_SCHEMA, "sha256": SCHEMA_SHA}
    ]:
        raise ValueError("Expected exactly the historical global-schema member")
    return contract, index


def snapshots(root):
    """Pure exact preimage transformation: one path rename, no member byte changes."""
    contract, index = v2(root)
    proposed = deepcopy(index)
    for row in proposed["files"]:
        if row["path"] == LIVE_SCHEMA:
            row["path"] = SCHEMA_WITNESS
    proposed["files"].sort(key=lambda row: row["path"])
    authority = encoded(proposed)
    contract["authorityIndexSha256"] = sha(authority)
    contract["authorityContractVersion"] = VERSION
    contract["historicalAuthoringSchemaRef"] = {
        "path": SCHEMA_WITNESS,
        "sha256": SCHEMA_SHA,
        "originalPath": LIVE_SCHEMA,
        "scope": "Historical authoring witness; current catalog validation remains live.",
    }
    body = encoded(contract)
    if sha(body) != V3_CONTRACT or sha(authority) != V3_INDEX:
        raise ValueError("Unreviewed authority-v3 output")
    return body, authority


def resources(root):
    """Read and hash all933 physical current resources, including the exact witness."""
    _, index_body = snapshots(root)
    result = {}
    for row in json.loads(index_body)["files"]:
        body = resource(root, row["path"])
        if sha(body) != row["sha256"]:
            raise ValueError("Immutable CHW authority changed: " + row["path"])
        result[row["path"]] = body
    return result


def prepared(root):
    """Current live authoring validation plus exact v3 resource assembly, no evaluator."""
    from scripts.chilled_water.recut import QUALIFIED, REGISTRY_SHA
    from scripts.chilled_water.validate import validate

    root = Path(root)
    availability = validate(root)["availability"]
    contract_body, index_body = snapshots(root)
    for directory in NATIVE:
        source = root / directory / "source/_generated"
        if (source / "contract.json").read_bytes() != contract_body or (
            source / "authority-index.json"
        ).read_bytes() != index_body:
            raise ValueError("Native snapshots are not the exact reviewed authority-v3 pair")
    current = resources(root)
    contract = json.loads(contract_body)
    qualified = {}
    expected = {
        contract["cardPath"]: contract["qualifiedCardSha256"],
        contract["manifestPath"]: contract["qualifiedManifestSha256"],
        "spec/evaluation-profiles/registry.json": REGISTRY_SHA,
    }
    for name in contract["mutableQualificationFiles"]:
        body = resource(root, (QUALIFIED / name).as_posix())
        if sha(body) != expected[name]:
            raise ValueError("Original qualification metadata blueprint differs")
        qualified[name] = body
    return (
        current,
        contract_body,
        index_body,
        qualified,
        {
            "authorityContractVersion": VERSION,
            "namespace": EVIDENCE.as_posix(),
            "registeredContractSha256": sha(contract_body),
            "immutableAuthorityFiles": 933,
            "expectedCaseIdsUnchanged": True,
            "liveProfileAvailability": availability,
            "allLiveCapabilitiesNIM": availability == "metadata_only",
            "noEvaluatorExecution": True,
            "originalV1V2ProofPreserved": True,
            "historicalSchemaWitnessOnly": SCHEMA_WITNESS,
        },
    )
