"""Named zone profile metadata/report protocol; no evaluation on import."""

import hashlib
import json
from pathlib import Path
from typing import Any

PROFILE = "oba-zone-comfort-si-pandas-v1"
MANIFEST = "spec/evaluation-profiles/_generated/zone-comfort-v1.json"
MODULE = "packages/python/src/open_building_analytics/zone_comfort"
RULES = ("openfdd.zone-co2-hi", "openfdd.zone-rh", "openfdd.zone-temp-sp")


def checked(root, reference):
    relative = Path(reference["path"])
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Unsafe zone reference")
    raw = (root / relative).read_bytes()
    if hashlib.sha256(raw).hexdigest() != reference["sha256"]:
        raise ValueError("Zone reference drift")
    return json.loads(raw)


def membership(root):
    registry = json.loads((root / "spec/evaluation-profiles/registry.json").read_bytes())
    reference = registry["profiles"][PROFILE]
    if reference["path"] != MANIFEST:
        raise ValueError("Wrong zone membership path")
    manifest = checked(root, reference)
    expected = json.loads((root / MODULE / "source/_generated/contract.json").read_bytes())
    if reference != expected["membershipManifest"] or manifest["profileId"] != PROFILE:
        raise ValueError("Zone membership identity differs")
    keys = [(c["ruleId"], c["caseId"]) for c in manifest["cases"]]
    if len(keys) != 27 or len(set(keys)) != 27:
        raise ValueError("Zone membership incomplete/duplicate")
    minimum = {"healthy", "fault", "boundary", "missing", "gate_off", "gap", "irregular"}
    for rule in RULES:
        if {c["kind"] for c in manifest["cases"] if c["ruleId"] == rule} != minimum:
            raise ValueError("Zone minimum seven kinds missing")
    for row in manifest["cases"]:
        for key in ("case", "request", "expected"):
            checked(root, row[key])
    return manifest, reference


def capability(root, card, language, reference):
    manifest, actual = membership(root)
    if language != "python" or card["id"] not in RULES or reference != actual:
        raise ValueError("Unsupported zone capability")
    cap = card["implementations"]["python"]["profiles"][PROFILE]
    if (
        manifest["availability"] not in ("implemented", "qualified")
        or cap["status"] not in ("implemented", "verified")
        or (manifest["availability"] == "implemented" and cap["status"] != "implemented")
    ):
        raise ValueError("Zone named profile is metadata-only/unavailable")
    if cap["membershipManifest"] != reference or cap["path"] != MODULE + "/__init__.py":
        raise ValueError("Zone named capability drift")
    from open_building_analytics.zone_comfort import preflight

    preflight(card["id"])
    return cap


def profile_digest(root, language):
    manifest, reference = membership(root)
    digest = hashlib.sha256(b"oba-zone-comfort-profile-v1\0" + language.encode() + b"\0")
    paths = {
        reference["path"],
        "spec/evaluation-profiles/registry.json",
        "spec/rule-card.schema.json",
        "spec/roles/oba-roles.json",
        "conformance/profiles.py",
        "conformance/profile_runner.py",
        "conformance/profile_matrix.py",
        "conformance/profile-results.schema.json",
        "conformance/zone_comfort.py",
        "packages/python/src/open_building_analytics/__init__.py",
        "packages/python/pyproject.toml",
        "uv.lock",
        "conformance/zone_comfort_runtime.py",
        "conformance/zone_comfort_compare.py",
        "conformance/zone_comfort_evidence.py",
        "conformance/zone_comfort_refresh.py",
        "docs/evidence/zone-comfort-native-20261218/_generated/metadata-refresh-20261219/refresh.json",
    }
    assembly = json.loads((root / MODULE / "source/_generated/assembly.json").read_bytes())
    source_members = set(assembly["moduleMembership"])
    bundle_members = {"bundle/" + r["path"] for r in assembly["resources"]}

    def cache(path):
        return "__pycache__" in path.parts or path.suffix in (".pyc", ".pyo")

    actual_members = {
        str(p.relative_to(root / MODULE))
        for p in (root / MODULE).rglob("*")
        if p.is_file() and not cache(p)
    }
    if actual_members != source_members | bundle_members:
        raise ValueError("Closed zone source/resource membership drift")
    paths.update(MODULE + "/" + name for name in source_members | bundle_members)
    for row in manifest["cases"]:
        paths.update(row[k]["path"] for k in ("case", "request", "expected"))
        paths.add("rules/openfdd/" + row["ruleId"].split(".", 1)[1] + "/card.yaml")
    for name in sorted(paths):
        digest.update(name.encode() + b"\0" + (root / name).read_bytes() + b"\0")
    return digest.hexdigest()


def run(root, language, *, raw_out):
    if language != "python" or raw_out is None:
        raise ValueError("Zone profile requires actual Python API and fresh raw_out")
    from conformance.zone_comfort_runtime import execute

    manifest, reference = membership(root)
    results, diagnostics = execute(root, manifest, Path(raw_out))
    return dict(
        schemaVersion="oba-profile-report-v1",
        evaluationProfile=PROFILE,
        membershipManifest=reference,
        language=language,
        corpusDigest=profile_digest(root, language),
        results=results,
    ), diagnostics


def profile_cells(root, card, reports):
    manifest, reference = membership(root)
    required = {r["caseId"] for r in manifest["cases"] if r["ruleId"] == card["id"]}
    cell: dict[str, Any] = dict(
        status="not implemented",
        casesRequired=len(required),
        casesPassed=0,
        reason="Named actual-DataFrame profile is unavailable until distinct installed qualification/admission.",
        reports=[],
    )
    record = card["implementations"]["python"].get("profiles", {}).get(PROFILE, {})
    if record.get("status") in ("implemented", "verified"):
        cell["status"] = "unverified"
        cell["reason"] = (
            "Named native implementation has no current installed qualification report."
        )
        matched_report = False
        for report in reports:
            if report.get("evaluationProfile") != PROFILE or report.get("language") != "python":
                continue
            matched_report = True
            from conformance.profiles import validate_report

            literal = {k: v for k, v in report.items() if not k.startswith("_")}
            if not validate_report(literal, root):
                cell.update(status="stale", reason="Stale installed qualification report.")
                continue
            rows = [r for r in report["results"] if r["ruleId"] == card["id"]]
            if {r["caseId"] for r in rows} != required:
                cell.update(
                    status="failing", reason="Qualification report case membership differs."
                )
                continue
            cell["casesPassed"] = sum(r["pass"] for r in rows)
            cell["status"] = "passing" if all(r["pass"] for r in rows) else "failing"
            cell["reports"].append(report.get("_path", ""))
            cell["reason"] = (
                "Accepted saved installed full19/typed-DataFrame qualification; global default remains unavailable."
            )
        if not matched_report:
            cell["reason"] = (
                "Named native implementation has no current installed qualification report."
            )
    return {PROFILE: dict(python=cell)}
