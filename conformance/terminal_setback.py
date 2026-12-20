"""Owned terminal setback candidate metadata. Original observations confer no native credit."""

import hashlib
import json
from pathlib import Path

PROFILE = "openfdd-vav2-pandas-16b34032-v1"
RULE = "openfdd.vav-2"
MODULE = "packages/python/src/open_building_analytics/terminal_setback"
MANIFEST = "spec/evaluation-profiles/_generated/terminal-setback-v1.json"
AUTHORITY = "oba-vav2-observed15-original-16b34032-v1"
OUTPUT = "oba-vav2-source16-typed-indexed-v1"


def checked_bytes(root, reference):
    path = Path(reference["path"])
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("Invalid terminal-setback metadata reference")
    node = root
    for part in path.parts:
        node = node / part
        if node.is_symlink():
            raise ValueError("Aliased terminal-setback metadata reference")
    body = node.read_bytes()
    if hashlib.sha256(body).hexdigest() != reference["sha256"]:
        raise ValueError("Terminal-setback metadata byte drift")
    return body


def checked(root, reference):
    return json.loads(checked_bytes(root, reference))


def membership(root):
    registry = json.loads((root / "spec/evaluation-profiles/registry.json").read_bytes())
    reference = registry["profiles"][PROFILE]
    if reference["path"] != MANIFEST:
        raise ValueError("Wrong terminal-setback membership path")
    manifest = checked(root, reference)
    if (
        manifest["schemaVersion"] != "oba-terminal-setback-membership-v1"
        or manifest["profileId"] != PROFILE
        or manifest["authorityId"] != AUTHORITY
        or manifest["outputContractId"] != OUTPUT
        or manifest["availability"] != "implemented"
        or manifest["nativeQualification"] != "unverified"
        or manifest["conformanceLevel"] != 2
        or manifest["seriesSemantics"] != "source-screening-booleans"
    ):
        raise ValueError("Terminal-setback candidate identity differs")
    keys = [(row["ruleId"], row["caseId"]) for row in manifest["cases"]]
    if len(keys) != 15 or len(set(keys)) != 15 or any(rule != RULE for rule, _ in keys):
        raise ValueError("Terminal-setback Source15 membership differs")
    minimum = [row for row in manifest["cases"] if row["minimum"]]
    if len(minimum) != 7 or {row["kind"] for row in minimum} != {
        "healthy",
        "fault",
        "boundary",
        "missing",
        "gate_off",
        "gap",
        "irregular",
    }:
        raise ValueError("Terminal-setback minimum seven kinds differ")
    for row in manifest["cases"]:
        for name in ("case", "request", "expected"):
            checked(root, row[name])
    return manifest, reference


def profile_digest(root, language):
    manifest, _ = membership(root)
    digest = hashlib.sha256(b"oba-terminal-setback-profile-v1\0" + language.encode() + b"\0")
    contract = json.loads((root / MODULE / "source/_generated/contract.json").read_bytes())
    paths = {
        MANIFEST,
        "spec/evaluation-profiles/registry.json",
        "spec/rule-card.schema.json",
        "spec/roles/oba-roles.json",
        "packages/python/pyproject.toml",
        "uv.lock",
        "packages/python/hatch_build.py",
        "packages/python/terminal_setback_bundle.py",
        "conformance/profiles.py",
        "conformance/profile_matrix.py",
        "conformance/profile_runner.py",
        "conformance/terminal_setback_runtime.py",
        "conformance/terminal_setback_compare.py",
        "conformance/terminal_setback_typed.py",
        "packages/python/src/open_building_analytics/__init__.py",
        "packages/python/src/open_building_analytics/engine.py",
        "packages/python/src/open_building_analytics/cards.py",
        "conformance/terminal_setback.py",
        "conformance/profile-results.schema.json",
    }
    paths.update(MODULE + "/" + name for name in contract["moduleMembership"])
    paths.update(MODULE + "/bundle/" + row["path"] for row in contract["resources"])
    for row in manifest["cases"]:
        paths.update(row[key]["path"] for key in ("case", "request", "expected"))
    for name in sorted(paths):
        digest.update(name.encode() + b"\0" + (root / name).read_bytes() + b"\0")
    return digest.hexdigest()


def capability(root, card, language, reference):
    _, actual = membership(root)
    if language != "python" or card["id"] != RULE or reference != actual:
        raise ValueError("Unsupported terminal-setback capability")
    record = card["implementations"]["python"]["profiles"][PROFILE]
    if (
        record["status"] != "implemented"
        or record["path"] != MODULE + "/__init__.py"
        or record["membershipManifest"] != reference
        or record["authorityId"] != AUTHORITY
        or record["outputContractId"] != OUTPUT
    ):
        raise ValueError("Terminal-setback implemented-unverified pairing differs")
    from open_building_analytics.terminal_setback import preflight

    preflight(RULE)
    return record


def validate_report(report, root):
    """No admission exists yet for native candidate results; never borrow Original proof."""
    membership(root)
    if report["evaluationProfile"] != PROFILE or report["language"] != "python":
        raise ValueError("Unsupported terminal-setback report identity")
    return False


def profile_cells(root, card, reports):
    manifest, _ = membership(root)
    if card["id"] != RULE:
        return {}
    # Metadata inspection never imports SDK or grants credit, including supplied future reports.
    relevant = [
        r
        for r in reports
        if r.get("evaluationProfile") == PROFILE and r.get("language") == "python"
    ]
    return {
        PROFILE: {
            **{
                key: manifest[key]
                for key in (
                    "authorityId",
                    "outputContractId",
                    "conformanceLevel",
                    "seriesSemantics",
                )
            },
            "languages": {
                "python": {
                    "status": "unverified",
                    "casesRequired": len(manifest["cases"]),
                    "casesPassed": 0,
                    "reason": "Implemented/unverified candidate; native saved-evidence admission pending.",
                    "reports": [r.get("_path", "unadmitted profile report") for r in relevant],
                }
            },
        }
    }


def run(root, language, *, raw_out):
    if language != "python" or raw_out is None:
        raise ValueError("Terminal setback requires actual Python API and fresh raw_out")
    manifest, reference = membership(root)
    from conformance.terminal_setback_runtime import execute

    out = Path(raw_out)
    results, diagnostics = execute(root, manifest, out)
    report = {
        "schemaVersion": "oba-profile-report-v1",
        "evaluationProfile": PROFILE,
        "membershipManifest": reference,
        "language": language,
        "corpusDigest": profile_digest(root, language),
        "results": results,
    }
    return report, diagnostics
