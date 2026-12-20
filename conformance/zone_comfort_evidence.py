"""Owned saved qualification admission; metadata only, no SDK/scientific imports."""

import gzip
import hashlib
import json
from pathlib import Path
import struct

PROFILE = "oba-zone-comfort-si-pandas-v1"
INDEX = "docs/evidence/zone-comfort-native-20261218/_generated/installed-positive/qualification-index.json"
INDEX_SHA = "e40f43d29424c5101162a13485339a7099184c831f5d27a96e7e8ee89e633759"
MODULE = "packages/python/src/open_building_analytics/zone_comfort"
RULES = ("openfdd.zone-co2-hi", "openfdd.zone-rh", "openfdd.zone-temp-sp")


def owned(root, relative):
    """Inspect owned relative nodes; trusted checkout ancestry may use platform aliases."""
    relative = Path(relative)
    if relative.is_absolute() or ".." in relative.parts or not relative.parts:
        raise ValueError("Unsafe owned qualification reference")
    path = root
    for part in relative.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("Owned qualification aliases are unavailable")
    if not path.is_file():
        raise ValueError("Missing owned qualification file")
    return path


def body(root, reference):
    value = owned(root, reference["path"]).read_bytes()
    if "bytes" in reference and (
        type(reference["bytes"]) is not int or len(value) != reference["bytes"]
    ):
        raise ValueError("Owned qualification byte count differs")
    if hashlib.sha256(value).hexdigest() != reference["sha256"]:
        raise ValueError("Owned qualification bytes differ")
    return value


def literal(value):
    """Type/binary64 identity for report output objects; mapping order is immaterial."""
    if type(value) is float:
        return ("binary64", struct.pack(">d", value).hex())
    if type(value) is dict:
        return ("mapping", [(k, literal(value[k])) for k in sorted(value)])
    if type(value) is list:
        return ("list", [literal(v) for v in value])
    if type(value) in (type(None), bool, int, str):
        return (type(value).__name__, value)
    raise ValueError("Unexpected nonliteral qualification value")


def load_index(root):
    return json.loads(body(root, {"path": INDEX, "sha256": INDEX_SHA}))


def declared(root, index, manifest, reference):
    if (
        index["schemaVersion"] != "oba-zone-installed-qualification-index-v1"
        or index["profileId"] != PROFILE
        or manifest["profileId"] != PROFILE
        or manifest["availability"] not in ("implemented", "qualified")
        or index["sourceIdentity"]["membershipManifest"] != reference
    ):
        raise ValueError("Saved qualification declaration differs")
    from conformance.zone_comfort_refresh import MODULE_EDITS, effective_identity

    # Check unchanged execution owners before consulting metadata amendments.
    for row in index["sourceIdentity"]["moduleFiles"]:
        if str(Path(row["path"]).relative_to(MODULE)) not in MODULE_EDITS:
            body(root, row)
    identity = effective_identity(root, index)
    if (
        identity["module"] != MODULE
        or identity["moduleFileCount"] != 72
        or identity["nativeModuleCount"] != 68
        or identity["resourceCount"] != 331
        or len(identity["moduleFiles"]) != 72
        or len(identity["resources"]) != 331
    ):
        raise ValueError("Saved source ownership counts differ")
    for row in identity["moduleFiles"]:
        body(root, row)
    body(root, identity["globalSDKEntry"])
    contract = json.loads(
        body(
            root,
            {
                "path": MODULE + "/source/_generated/contract.json",
                "sha256": identity["contractSHA256"],
            },
        )
    )
    if (
        contract["profileId"] != PROFILE
        or contract["membershipManifest"] != reference
        or len(contract["nativeModules"]) != 68
        or contract["authorityCount"] != 331
    ):
        raise ValueError("Current source contract differs from evaluated artifact")
    module = root / MODULE
    actual = {
        str(p.relative_to(module))
        for p in module.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and p.suffix not in (".pyc", ".pyo")
    }
    expected = {r["path"][len(MODULE) + 1 :] for r in identity["moduleFiles"]}
    expected.update("bundle/" + r["path"] for r in identity["resources"])
    if actual != expected:
        raise ValueError("Closed evaluated source/resource file membership differs")
    for row in identity["resources"]:
        body(root, row)
        body(root, {"path": row["bundlePath"], "sha256": row["sha256"]})
    for rule in RULES:
        card = json.loads(
            owned(root, "rules/openfdd/" + rule.split(".", 1)[1] + "/card.yaml").read_bytes()
        )
        implementation = card["implementations"]["python"]
        cap = implementation["profiles"][PROFILE]
        if (
            implementation["status"] != "not_implemented"
            or implementation["path"] is not None
            or cap["schemaVersion"] != "oba-profile-capability-v3"
            or cap["profileId"] != PROFILE
            or cap["status"] not in ("implemented", "verified")
            or (manifest["availability"] == "implemented" and cap["status"] != "implemented")
            or cap["membershipManifest"] != reference
            or cap["path"] != MODULE + "/__init__.py"
            or cap["conformanceLevel"] != 2
            or cap["outputContractId"] != contract["outputContractId"]
            or cap["authorityId"] != contract["authorityId"]
            or cap["seriesSemantics"] != "source-screening-booleans"
        ):
            raise ValueError("Saved named/default capability pairing differs")


def provenance(root, index):
    copy_index = json.loads(body(root, index["proofCopyIndex"]))
    rows = copy_index["logicalFiles"]
    by_name = {r["logicalPath"]: r for r in rows}
    if len(by_name) != len(rows) or len(rows) != copy_index["logicalFileCount"]:
        raise ValueError("Duplicate/missing qualification archive membership")
    objects = {}
    for row in rows:
        stored = row["stored"]
        if stored["decodedSHA256"] != row["sha256"] or stored["decodedBytes"] != row["bytes"]:
            raise ValueError("Qualification decoded ownership differs")
        if stored["path"] in objects and stored != objects[stored["path"]]:
            raise ValueError("Conflicting qualification object ownership")
        objects[stored["path"]] = stored
    if len(objects) != copy_index["objectCount"]:
        raise ValueError("Qualification archive object membership differs")
    # Full compressed and decoded stream audit; never extracts or unpickles campaign data.
    for row in objects.values():
        path = owned(root, row["path"])
        if path.stat().st_size != row["storedBytes"]:
            raise ValueError("Qualification stored byte count differs")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)
        if digest.hexdigest() != row["storedSHA256"]:
            raise ValueError("Qualification compressed bytes differ")
        decoded, size = hashlib.sha256(), 0
        with gzip.open(path, "rb") as stream:
            while chunk := stream.read(1024 * 1024):
                decoded.update(chunk)
                size += len(chunk)
        if decoded.hexdigest() != row["decodedSHA256"] or size != row["decodedBytes"]:
            raise ValueError("Qualification decoded bytes differ")
    refs = list(index["reviews"].values())
    refs.extend(index["reportFieldProvenance"]["runtimeVersion"]["contexts"])
    refs.append(index["reportFieldProvenance"]["runtimeVersion"]["distributionDescriptors"])
    if set(index["reviews"]) != {
        "wholeAuthor",
        "wholeIndependent",
        "stageAuthor",
        "stageIndependent",
        "physicalIndependent",
        "metadataIndependent",
        "manufactureIndependent",
        "installIndependent",
    }:
        raise ValueError("Missing independent qualification review")
    for outcome in index["outcomes"]:
        if (
            set(outcome["rawLineage"]) != {"direct-wheel", "sdist-wheel"}
            or outcome["bothRoutesExactlyAgree"] is not True
        ):
            raise ValueError("Missing accepted artifact route")
        if len(outcome["actualNormalizedOutcome"]["complete19"]["items"]) != 19:
            raise ValueError("Incomplete accepted actual result")
        for route in outcome["rawLineage"].values():
            if set(route) != {"opaque", "primitive", "comparison", "inputBefore", "inputAfter"}:
                raise ValueError("Incomplete actual qualification lineage")
            refs.extend(route.values())
    for ref in refs:
        row = by_name[ref["logicalPath"]]
        if (
            row["sha256"] != ref["sourceSHA256"]
            or row["bytes"] != ref["sourceBytes"]
            or row["stored"] != ref["stored"]
        ):
            raise ValueError("Actual/review archive reference differs")


def validate_saved_report(root, report):
    """Static report admission; live producer/API capability remains a separate physical check."""
    from conformance.zone_comfort import membership

    index = load_index(root)
    manifest, reference = membership(root)
    if (
        report["evaluationProfile"] != PROFILE
        or report["language"] != "python"
        or report["membershipManifest"] != reference
    ):
        raise ValueError("Saved Zone report identity differs")
    approved = {(r["ruleId"], r["caseId"]): r for r in index["approvedReportRows"]}
    actual = {(r["ruleId"], r["caseId"]): r for r in report["results"]}
    required = {(r["ruleId"], r["caseId"]) for r in manifest["cases"]}
    outcomes = {(r["ruleId"], r["caseId"]): r for r in index["outcomes"]}
    if (
        len(approved) != 27
        or len(index["approvedReportRows"]) != 27
        or len(outcomes) != 27
        or len(index["outcomes"]) != 27
        or len(actual) != len(report["results"])
        or set(approved) != required
        or set(actual) != required
        or set(outcomes) != required
    ):
        raise ValueError("Saved qualification/result membership differs")
    for key in required:
        if literal(actual[key]) != literal(approved[key]) or literal(
            outcomes[key]["approvedReportRow"]
        ) != literal(approved[key]):
            raise ValueError("Report fields/types/bits differ from accepted actual outcome")
    declared(root, index, manifest, reference)
    provenance(root, index)
