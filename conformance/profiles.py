"""Manifest-bound profile evidence, disjoint from global conformance."""

import hashlib
from pathlib import Path
import jsonschema
from conformance.unitary_fcu import loads

REGISTRY = "spec/evaluation-profiles/registry.json"
SZVAV = "oba-unitary-szvav-json-v1"
CHILLED_WATER = "openfdd-chw-low-dt-postgres-16b34032-v1"
MINIMUM_OA = "openfdd-minimum-oa-postgres-16b34032-v1"
CONDENSER_WATER = "openfdd-condenser-water-pandas-16b34032-v1"
SZVAV_CONDITIONS = {f"g36.szvav.fc{n:02}": n for n in range(2, 16)}


def sha(body):
    return hashlib.sha256(body).hexdigest()


def checked(root, reference):
    path = Path(reference["path"])
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("Profile reference must be repository relative")
    body = (root / path).read_bytes()
    if sha(body) != reference["sha256"]:
        raise ValueError(f"Profile source drift: {path}")
    return loads(body)


def preservation(root, reference):
    """Validate old identities and every old byte, not just the inventory file."""
    inventory = checked(root, reference)
    conditions, operations = inventory["conditionRecords"], inventory["operationalRecords"]
    keys = [(r["ruleId"], r["caseId"]) for r in conditions]
    opkeys = [(r["source"], r["id"]) for r in operations]
    if len(keys) != 363 or len(set(keys)) != 363 or len(opkeys) != 155 or len(set(opkeys)) != 155:
        raise ValueError("Preserved legacy identity inventory differs")
    files = dict(inventory["operationalFilePins"])
    for record in conditions:
        files.update(record["files"])
    for name, digest in files.items():
        if sha((root / name).read_bytes()) != digest:
            raise ValueError(f"Preserved legacy source drift: {name}")
    actual = set()
    for path in (root / "rules/g36.szvav").glob("*/vectors/*/case.json"):
        actual.add(("g36.szvav." + path.parts[-4], loads(path.read_bytes())["id"]))
    if actual != set(keys):
        raise ValueError("Preserved legacy case membership differs")
    return inventory


def membership(root, profile_id):
    if profile_id == "openfdd-vav2-pandas-16b34032-v1":
        from conformance import terminal_setback

        return terminal_setback.membership(root)
    if profile_id == "oba-zone-comfort-si-pandas-v1":
        from conformance.zone_comfort import membership as zone_membership

        return zone_membership(root)
    if profile_id == "oba-utility-si-pg17.12-v1":
        from conformance.utility_si import membership as utility_membership

        return utility_membership(root)
    if profile_id == CONDENSER_WATER:
        from conformance.condenser_water_protocol import membership as cw_membership

        return cw_membership(root)
    if profile_id == CHILLED_WATER:
        from conformance.chilled_water import membership as chw_membership

        return chw_membership(root)
    if profile_id == MINIMUM_OA:
        from conformance.minimum_oa import membership as oa_membership

        return oa_membership(root)
    registry = loads((root / REGISTRY).read_bytes())
    jsonschema.validate(registry, loads((root / "spec/profile-registry.schema.json").read_bytes()))
    reference = registry["profiles"].get(profile_id)
    if reference is None:
        raise ValueError("Unknown evaluation profile")
    manifest = checked(root, reference)
    jsonschema.validate(
        manifest, loads((root / "spec/profile-membership.schema.json").read_bytes())
    )
    keys = [(r["ruleId"], r["caseId"]) for r in manifest["cases"]]
    if manifest["profileId"] != profile_id or len(keys) != len(set(keys)):
        raise ValueError("Profile identity or duplicate membership differs")
    if profile_id == SZVAV:
        from conformance.unitary_szvav import cases

        originals = {(r["ruleId"], "native:" + r["id"]) for r in cases(root)}
        if (
            set(keys) != originals
            or manifest["transportId"] != SZVAV
            or manifest["family"] != "g36.szvav"
            or manifest["stateScope"] != "derived-only-v1"
            or manifest["authorityId"] != "oba-szvav-native-hand-20261216-v2"
        ):
            raise ValueError("Profile cross-scope or missing membership")
        preservation(root, manifest["preservationInventory"])
    else:
        raise ValueError("Profile adapter is not implemented")
    return manifest, reference


def profile_digest(root, language, profile_id):
    if profile_id == "openfdd-vav2-pandas-16b34032-v1":
        from conformance import terminal_setback

        return terminal_setback.profile_digest(root, language)
    if profile_id == "oba-zone-comfort-si-pandas-v1":
        from conformance.zone_comfort import profile_digest as zone_digest

        return zone_digest(root, language)
    if profile_id == "oba-utility-si-pg17.12-v1":
        from conformance.utility_si import profile_digest as utility_digest

        return utility_digest(root, language)
    """Domain-separated profile provenance; a global digest cannot substitute."""
    if profile_id == CONDENSER_WATER:
        from conformance.condenser_water import profile_digest as cw_digest

        return cw_digest(root, language)
    if profile_id == CHILLED_WATER:
        from conformance.chilled_water import profile_digest as chw_profile_digest

        return chw_profile_digest(root, language)
    if profile_id == MINIMUM_OA:
        from conformance.minimum_oa import profile_digest as oa_digest

        return oa_digest(root, language)
    from conformance.provenance import corpus_digest
    from conformance.unitary_szvav import authority_paths

    manifest, reference = membership(root, profile_id)
    digest = hashlib.sha256(b"oba-profile-corpus-v1\0")
    digest.update(profile_id.encode() + b"\0" + language.encode() + b"\0")
    digest.update(corpus_digest(root, language).encode() + b"\0")
    paths = [
        root / REGISTRY,
        root / reference["path"],
        root / manifest["preservationInventory"]["path"],
    ]
    paths += [
        root / name
        for name in (
            "conformance/profiles.py",
            "conformance/profile_runner.py",
            "conformance/profile_matrix.py",
            "conformance/unitary_szvav.py",
            "conformance/unitary_fcu.py",
            "conformance/build_matrix.py",
            "conformance/profile-results.schema.json",
            "spec/profile-capability.schema.json",
            "spec/profile-membership.schema.json",
            "spec/profile-registry.schema.json",
        )
    ]
    paths += authority_paths(root)
    module = {
        "python": "packages/python/src/open_building_analytics/unitary_szvav",
        "rust": "packages/rust/crates/oba-rules/src/unitary_szvav",
    }.get(language)
    if module:
        paths += [p for p in (root / module).rglob("*") if p.suffix in {".py", ".rs", ".json"}]
    for path in sorted(set(paths)):
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()


def capability(card, language, profile_id, reference, root):
    if profile_id == "openfdd-vav2-pandas-16b34032-v1":
        from conformance import terminal_setback

        return terminal_setback.capability(root, card, language, reference)
    if profile_id == "oba-zone-comfort-si-pandas-v1":
        from conformance.zone_comfort import capability as zone_capability

        return zone_capability(root, card, language, reference)
    if profile_id == "oba-utility-si-pg17.12-v1":
        from conformance.utility_si import capability as utility_capability

        return utility_capability(card, language, reference, root)
    if profile_id == CONDENSER_WATER:
        from conformance.condenser_water_protocol import capability as cw_capability

        return cw_capability(root, card, language, reference)
    if profile_id == CHILLED_WATER:
        from conformance.chilled_water import capability as chw_capability

        return chw_capability(root, card, language, reference)
    if profile_id == MINIMUM_OA:
        from conformance.minimum_oa import capability as oa_capability

        return oa_capability(root, card, language, reference)
    selected = card.get("id")
    if type(selected) is not str or selected not in SZVAV_CONDITIONS:
        raise ValueError("Unknown noncanonical profile card identity")
    condition = SZVAV_CONDITIONS[selected]
    record = card.get("implementations", {}).get(language, {}).get("profiles", {}).get(profile_id)
    if record is None:
        raise ValueError("Missing profile capability record")
    jsonschema.validate(record, loads((root / "spec/profile-capability.schema.json").read_bytes()))
    expected_path = {
        "python": "packages/python/src/open_building_analytics/unitary_szvav/public.py",
        "rust": "packages/rust/crates/oba-rules/src/unitary_szvav/mod.rs",
    }.get(language)
    unitary = card.get("pipeline", {}).get("unitary", {})
    if (
        type(unitary.get("condition")) is not int
        or unitary
        != dict(
            policyId="oba-g36-fcu-sz-60s-v1",
            family="szvav",
            condition=condition,
            classifierId="oba-g36-sz-common-oa-state-v1",
        )
        or card.get("family") != "g36.szvav"
        or condition not in range(2, 16)
    ):
        raise ValueError("Inconsistent profile card identity/binding")
    if (
        record["status"] not in {"implemented", "verified"}
        or record["membershipManifest"] != reference
        or record["authorityId"] != "oba-szvav-native-hand-20261216-v2"
        or record["stateScope"] != "derived-only-v1"
        or record["policyId"] != "oba-g36-fcu-sz-60s-v1"
        or record["classifierId"] != "oba-g36-sz-common-oa-state-v1"
        or record["path"] != expected_path
        or expected_path is None
        or not (root / expected_path).is_file()
    ):
        raise ValueError("Unavailable or inconsistent profile capability record")
    return record


def validate_report(report, root):
    jsonschema.validate(
        report, loads((root / "conformance/profile-results.schema.json").read_bytes())
    )
    profile = report["evaluationProfile"]
    if profile == "openfdd-vav2-pandas-16b34032-v1":
        from conformance.terminal_setback import validate_report as terminal_report

        return terminal_report(report, root)
    allowed = {"sql"} if profile == "oba-utility-si-pg17.12-v1" else {"python", "rust"}
    if report["language"] not in allowed:
        raise ValueError("Unsupported profile report language")
    if profile == "oba-utility-si-pg17.12-v1" and report.get("engine") != "PostgreSQL17.12":
        raise ValueError("Utility report requires its named PostgreSQL17.12 engine")
    manifest, reference = membership(root, profile)
    if report["membershipManifest"] != reference:
        raise ValueError("Profile report references a different membership manifest")
    keys = [(r["ruleId"], r["caseId"]) for r in report["results"]]
    required = {(r["ruleId"], r["caseId"]) for r in manifest["cases"]}
    if len(keys) != len(set(keys)) or set(keys) != required:
        raise ValueError("Duplicate, missing, unknown or cross-profile result membership")
    expected_level = 1 if profile in {MINIMUM_OA, CHILLED_WATER, "oba-utility-si-pg17.12-v1"} else 2
    if any(
        type(row["level"]) is not int or row["level"] != expected_level for row in report["results"]
    ):
        raise ValueError("Profile result has a different conformance level")
    if profile == "oba-zone-comfort-si-pandas-v1":
        from conformance.zone_comfort_evidence import validate_saved_report

        if report["language"] != "python":
            raise ValueError("Zone installed profile requires Python")
        if any(row["pass"] and row["differences"] for row in report["results"]):
            raise ValueError("Passing profile result contains differences")
        # Classify historical evidence before requiring its old artifact to own current source.
        if report["corpusDigest"] != profile_digest(root, report["language"], profile):
            return False
        validate_saved_report(root, report)
    if profile == CONDENSER_WATER:
        from conformance.condenser_water_protocol import RULES

        for rule in RULES:
            card = loads(
                (root / "rules/openfdd" / rule.removeprefix("openfdd.") / "card.yaml").read_bytes()
            )
            capability(card, report["language"], profile, reference, root)
    if profile == CHILLED_WATER:
        card = loads((root / "rules/openfdd/chw-1/card.yaml").read_bytes())
        capability(card, report["language"], profile, reference, root)
    if profile == MINIMUM_OA:
        card = loads((root / "rules/openfdd/oa-1/card.yaml").read_bytes())
        capability(card, report["language"], profile, reference, root)
    if profile == "oba-utility-si-pg17.12-v1":
        for identity in ("util-interval", "util-monthly"):
            card = loads((root / ("rules/openfdd/" + identity + "/card.yaml")).read_bytes())
            capability(card, report["language"], profile, reference, root)
    if any(r["pass"] and r["differences"] for r in report["results"]):
        raise ValueError("Passing profile result contains differences")
    return report["corpusDigest"] == profile_digest(root, report["language"], profile)


def load_profile_reports(paths, root):
    reports = []
    for path in paths:
        report = loads(path.read_bytes())
        fresh = validate_report(report, root)
        report["_stale"], report["_path"] = not fresh, path.name
        reports.append(report)
    return reports
