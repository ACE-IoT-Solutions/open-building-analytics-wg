"""Static admission of a bounded, genuinely re-executed installed metadata refresh."""

import gzip
import hashlib
import json
from pathlib import Path

REFRESH = (
    "docs/evidence/zone-comfort-native-20261218/_generated/metadata-refresh-20261219/refresh.json"
)
REFRESH_SHA = "dff5d34d9b7b1e335872b87a0810373f44c528724fb9ffbef9d8015419fd2159"
MODULE_EDITS = {
    "_compiled.py",
    "source/_generated/assembly.json",
    "source/_generated/authority-index.json",
    "source/_generated/contract.json",
}
RESOURCE_EDITS = {
    "spec/evaluation-profiles/registry.json",
    "spec/roles/oba-roles.json",
    "spec/rule-card.schema.json",
}


def decoded(root, reference):
    from conformance.zone_comfort_evidence import body

    raw = gzip.decompress(body(root, reference))
    if (
        len(raw) != reference["decodedBytes"]
        or hashlib.sha256(raw).hexdigest() != reference["decodedSHA256"]
    ):
        raise ValueError("Metadata-refresh decoded capture differs")
    return raw


def effective_identity(root, historical):
    from conformance.zone_comfort_evidence import body, literal, MODULE

    refresh = json.loads(body(root, {"path": REFRESH, "sha256": REFRESH_SHA}))
    baseline = json.loads(body(root, refresh["baseIndex"]))
    if (
        refresh["schemaVersion"] != "oba-zone-metadata-refresh-v1"
        or literal(baseline) != literal(historical)
        or refresh["unchangedModuleCount"] != 68
    ):
        raise ValueError("Metadata refresh belongs to a different historical qualification")
    old, new = baseline["sourceIdentity"], refresh["sourceIdentity"]
    for key in old.keys() - {"moduleFiles", "resources", "contractSHA256"}:
        if literal(old[key]) != literal(new[key]):
            raise ValueError("Metadata refresh changed a non-metadata source identity")
    changes = {}
    for collection in ("moduleFiles", "resources"):
        previous = {r["path"]: r for r in old[collection]}
        current = {r["path"]: r for r in new[collection]}
        if (
            len(previous) != len(old[collection])
            or len(current) != len(new[collection])
            or previous.keys() != current.keys()
        ):
            raise ValueError("Metadata refresh changed closed source membership")
        for path, row in current.items():
            prior = previous[path]
            if literal(prior) == literal(row):
                continue
            allowed = (
                str(Path(path).relative_to(MODULE)) in MODULE_EDITS
                if collection == "moduleFiles"
                else path in RESOURCE_EDITS
            )
            if (
                not allowed
                or row.keys() != prior.keys()
                or any(
                    literal(row[k]) != literal(prior[k]) for k in row.keys() - {"sha256", "bytes"}
                )
            ):
                raise ValueError("Metadata refresh changed scientific module/source bytes")
            changes[path] = dict(path=path, beforeSHA256=prior["sha256"], afterSHA256=row["sha256"])
    if (
        len(changes) != 7
        or len(refresh["changes"]) != 7
        or {r["path"]: r for r in refresh["changes"]} != changes
    ):
        raise ValueError("Metadata refresh is not the exact four-module/three-resource delta")
    body(root, refresh["captureSource"])
    body(root, refresh["comparisonSource"])
    routes = refresh["routes"]
    if set(routes) != {"direct", "sdist"}:
        raise ValueError("Metadata refresh lacks both installed artifact routes")
    required = {(r["ruleId"], r["caseId"]) for r in baseline["approvedReportRows"]}
    expected_files = {"receipt.json", "installed-files.json"}
    for _, case_id in required:
        expected_files.update(
            case_id + suffix
            for suffix in (
                ".request.json",
                ".actual.pickle",
                ".actual.json",
                ".input-before.pickle",
                ".input-after.pickle",
            )
        )
    receipts = {}
    for route, record in routes.items():
        captures = record["captures"]
        if set(captures) != expected_files:
            raise ValueError("Metadata refresh capture membership differs")
        # All opaque/raw captures are audited as bytes; never unpickle consumer data.
        for reference in captures.values():
            decoded(root, reference)
        receipt = json.loads(decoded(root, captures["receipt.json"]))
        if (
            literal(receipt["results"]) != literal(baseline["approvedReportRows"])
            or receipt["captureSourceSHA256"] != refresh["captureSource"]["sha256"]
            or receipt["comparisonSourceSHA256"] != refresh["comparisonSource"]["sha256"]
        ):
            raise ValueError("Metadata refresh results or executed comparison source differs")
        outcomes = {(r["ruleId"], r["caseId"]): r for r in receipt["outcomes"]}
        if len(receipt["outcomes"]) != 27 or outcomes.keys() != required:
            raise ValueError("Metadata refresh canonical case membership differs")
        for (_, case_id), result in outcomes.items():
            if (
                type(result["complete19Fields"]) is not int
                or result["complete19Fields"] != 19
                or result["inputUnchanged"] is not True
                or result["warnings"] != []
                or result["actualSHA256"] != captures[case_id + ".actual.json"]["decodedSHA256"]
            ):
                raise ValueError("Metadata refresh full19 comparison or input invariance failed")
        inventory = json.loads(decoded(root, captures["installed-files.json"]))
        for row in new["moduleFiles"]:
            installed = "open_building_analytics/zone_comfort/" + str(
                Path(row["path"]).relative_to(MODULE)
            )
            if inventory.get(installed) != row["sha256"]:
                raise ValueError("Actual installed Zone module differs from current identity")
        for row in new["resources"]:
            if (
                inventory.get("open_building_analytics/zone_comfort/bundle/" + row["path"])
                != row["sha256"]
            ):
                raise ValueError("Actual installed Zone resource differs from current identity")
        if inventory.get("open_building_analytics/__init__.py") != new["globalSDKEntry"]["sha256"]:
            raise ValueError("Actual installed SDK entry differs")
        receipts[route] = receipt
    for _, case_id in required:
        name = case_id + ".actual.json"
        if (
            routes["direct"]["captures"][name]["decodedSHA256"]
            != routes["sdist"]["captures"][name]["decodedSHA256"]
        ):
            raise ValueError("Actual installed artifact routes disagree")
    return new
