"""Create metadata-only 101 membership from frozen 75 bound +26 source controls; no math."""

import hashlib
import json
from pathlib import Path

from scripts.minimum_oa.constants import (
    AUTHORITY,
    MANIFEST,
    OUTPUT,
    PRESERVATION_SHA,
    PROFILE,
    RULE,
    SOURCE_ERROR,
    TRANSPORT,
)

ROOT = Path(__file__).resolve().parents[2]
DRAFT = ROOT / "docs/evidence/oa1-canonical-contract-draft-20261216"
CARD = ROOT / "rules/openfdd/oa-1"
EVIDENCE = ROOT / "docs/evidence/oa1-public-contract-phase1-20261216/_generated"


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


def reference(path):
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def append(records, slug, source_request, expected, kind, hand_path, locator, source_evidence):
    folder = CARD / "native-vectors" / slug
    folder.mkdir(exist_ok=False)
    if isinstance(source_request, bytes):
        (folder / "request.json").write_bytes(source_request)
    else:
        write(folder / "request.json", source_request)
    write(folder / "expected.json", expected)
    case_id = "oa1:" + slug
    case = {
        "id": case_id,
        "ruleId": RULE,
        "profileId": PROFILE,
        "kind": kind,
        "basis": {
            "kind": "oba-original-diagnostic" if "error" in expected else "hand-and-source-oracle",
            "source": "openfdd-5.1.0",
            "locator": locator,
            "originalHand": reference(hand_path),
            "sourceEvidence": reference(ROOT / source_evidence),
        },
        "level": 1,
        "resultKind": "diagnostic" if "error" in expected else "aggregate",
    }
    write(folder / "case.json", case)
    records.append(
        {
            "ruleId": RULE,
            "caseId": case_id,
            "kind": kind,
            **{key: reference(folder / (key + ".json")) for key in ["case", "request", "expected"]},
        }
    )


def main():
    from scripts.minimum_oa.authority_v2 import V1_CONTRACT, checked_contract, encoded, sha

    if sha(encoded(checked_contract(ROOT))) != V1_CONTRACT:
        raise ValueError("Historical OA corpus writer cannot overwrite registered authority-v2")

    records = []
    hand_root = ROOT / "docs/evidence/oa1-hand-authority-20261216/_generated"
    for record in json.loads((DRAFT / "_generated/all-bound-index.json").read_bytes())["cases"]:
        folder = DRAFT / "_generated/all-bound" / record["id"]
        append(
            records,
            "source-" + record["id"],
            (folder / "request.json").read_bytes(),
            json.loads((folder / "expected.json").read_bytes()),
            record["kind"],
            hand_root / record["sourceCaseId"] / "arithmetic.json",
            "Original source case "
            + record["sourceCaseId"]
            + "; explicit singular equipment binding, no new arithmetic.",
            "docs/evidence/oa1-postgresql-oracle-20261216/_generated/first-probe.tar.gz",
        )
    for packet in ["branch-controls", "null-threshold-controls"]:
        hand_path = DRAFT / packet / "_generated/hand.json"
        for case in json.loads(hand_path.read_bytes())["cases"]:
            source = case["request"]
            request = json.loads(
                (DRAFT / "_generated/initial-seven/healthy/request.json").read_bytes()
            )
            request["timestampUtc"] = [r["timestamp_utc"] for r in source["rows"]]
            request["columns"] = {
                role: [r[role] for r in source["rows"]] for role in request["columns"]
            }
            request["parameterization"] = {
                "adapter": "source-tuner-v1",
                "pollSeconds": source["pollSeconds"],
                "overrides": source["params"],
            }
            expected = {
                "profileId": PROFILE,
                "equipmentId": "OA-HAND",
                "aggregate": case["expected"],
            }
            if "sqlState" in case["expected"]:
                expected = {
                    "profileId": PROFILE,
                    "ruleId": RULE,
                    "error": {
                        "code": "source_execution_error",
                        "path": "",
                        "message": SOURCE_ERROR,
                        "sourceSqlState": case["expected"]["sqlState"],
                    },
                }
            append(
                records,
                packet + "-" + case["id"],
                request,
                expected,
                "boundary",
                hand_path,
                packet
                + "/"
                + case["id"]
                + ": "
                + case["handArithmetic"]
                + " Public error text is separately declared OBA contract; original SQLSTATE retained.",
                "docs/evidence/oa1-private-candidate-20261216/"
                + (
                    "v2/_generated/first-source11/branches-receipt.json"
                    if packet == "null-threshold-controls"
                    else "_generated/first-new15-source/branches-receipt.json"
                ),
            )
    assert len(records) == len({r["caseId"] for r in records}) == 101
    paths = [
        ROOT / "docs/evidence/oa1-postgresql-oracle-20261216/_generated/first-probe.tar.gz",
        ROOT / "docs/evidence/oa1-hand-authority-20261216/_generated/hand-freeze.json",
        DRAFT / "_generated/corpus-index.json",
        DRAFT / "_generated/all-bound-index.json",
        DRAFT / "_generated/equipment-split-proof.json",
        EVIDENCE / "independent-agent-rust-review.json",
        ROOT / "spec/evaluation-profiles/szvav-derived-v1.json",
    ]
    paths += sorted((ROOT / "rules/g36.szvav").glob("*/card.yaml"))
    paths += [
        ROOT / "rules/openfdd" / name / "card.yaml"
        for name in ["ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1"]
    ]
    for folder in [
        ROOT / "docs/evidence/oa1-private-candidate-20261216/_generated/first-new15-source",
        ROOT / "docs/evidence/oa1-private-candidate-20261216/v2/_generated/first-source11",
    ]:
        paths += sorted(p for p in folder.rglob("*") if p.is_file())
    for name in ["all-bound", "source-decimal-oracles"]:
        paths += sorted((DRAFT / "_generated" / name).rglob("*.json"))
        if name == "source-decimal-oracles":
            paths += sorted((DRAFT / "_generated" / name).rglob("*.csv"))
    paths += sorted(
        (ROOT / "packages/python/src/open_building_analytics/_oa1_candidate").glob("*.py")
    )
    paths += sorted((ROOT / "packages/rust/crates/oba-rules/src/oa1_candidate").rglob("*.rs"))
    paths += [
        ROOT / "docs/evidence/oa1-private-rust-verification-20261216/_generated/first-proof.tar.gz"
    ]
    write(
        EVIDENCE / "preservation.json",
        {
            "schemaVersion": "oba-oa1-source-preservation-v1",
            "files": [reference(p) for p in paths],
            "newProfileChangesOtherScopes": False,
        },
    )
    if reference(EVIDENCE / "preservation.json")["sha256"] != PRESERVATION_SHA:
        raise ValueError("Pinned independent preservation closure changed; do not auto-refresh")
    write(
        ROOT / MANIFEST,
        {
            "schemaVersion": "oba-profile-membership-v2",
            "profileId": PROFILE,
            "transportId": TRANSPORT,
            "authorityId": AUTHORITY,
            "outputContractId": OUTPUT,
            "conformanceLevel": 1,
            "availability": "metadata_only",
            "family": "openfdd",
            "sourcePreservation": reference(EVIDENCE / "preservation.json"),
            "cases": records,
        },
    )
    registry = ROOT / "spec/evaluation-profiles/registry.json"
    value = json.loads(registry.read_bytes())
    value["profiles"][PROFILE] = reference(ROOT / MANIFEST)
    write(registry, value)


if __name__ == "__main__":
    main()
