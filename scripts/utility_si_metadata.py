"""Closed utility aggregate metadata; no evaluator or source implementation imports."""

import json

PROFILE = "oba-utility-si-pg17.12-v1"
IDS = {"openfdd.util-interval": "UTIL-INTERVAL", "openfdd.util-monthly": "UTIL-MONTHLY"}
KINDS = {"healthy", "fault", "boundary", "missing", "gap", "gate_off", "irregular"}


def validate_card(path, root):
    errors = []
    card = json.loads(path.read_bytes())
    identity = card.get("id")
    if identity not in IDS:
        return ["Unknown utility identity"]
    pipeline = card.get("pipeline", {}).get("utilitySIAggregate", {})
    if pipeline.get("profileId") != PROFILE or pipeline.get("sourceRuleId") != IDS[identity]:
        errors.append("Utility profile/source identity differs")
    if (
        pipeline.get("nativeSQLPath")
        != "packages/sql/utility_si/rules/" + identity.split(".")[-1] + ".sql"
    ):
        errors.append("Utility native SQL path differs")
    if card["roles"]["required"] != []:
        errors.append("Original utility roles are both optional")
    if {x["name"]: x["unit"] for x in card["roles"]["optional"]} != {
        "utility_si_provided_energy": "J",
        "utility_si_forward_power": "W",
    }:
        errors.append("Utility local SI/temporal role mapping differs")
    registry = json.loads((root / "spec/evaluation-profiles/registry.json").read_bytes())
    reference = registry["profiles"][PROFILE]
    for language, implementation in card["implementations"].items():
        if implementation["status"] != "not_implemented" or implementation["path"] is not None:
            errors.append("No global canonical state/native Python arithmetic admission")
        child = implementation["profiles"][PROFILE]
        if (
            child["schemaVersion"] != "oba-profile-capability-v2"
            or child["profileId"] != PROFILE
            or child["outputContractId"] != "oba-utility-si-aggregate-v1"
            or child["authorityId"] != "oba-utility-si-independent-hand-20261218"
        ):
            errors.append("Utility child semantic binding differs")
        if child["membershipManifest"] != reference or child["conformanceLevel"] != 1:
            errors.append("Utility membership/Level1 differs")
        expected = "packages/sql/utility_si/rules/" + identity.split(".")[-1] + ".sql"
        if child["status"] == "not_implemented":
            if child["path"] is not None:
                errors.append("NIP profile path must beNULL")
        elif language != "sql" or child["path"] != expected:
            errors.append("Only exact SQL child may be admitted")
    kinds = set()
    for folder in sorted((path.parent / "vectors").iterdir()):
        if not folder.is_dir():
            continue
        case = json.loads((folder / "case.json").read_bytes())
        request = json.loads((folder / "request.json").read_bytes())
        expected = json.loads((folder / "expected.json").read_bytes())
        kinds.add(case["kind"])
        if (
            case["ruleId"] != identity
            or request["ruleId"] != IDS[identity]
            or expected["ruleId"] != IDS[identity]
        ):
            errors.append("Cross-bound utility vector")
        if expected["profileId"] != PROFILE or expected["resultKind"] != "retrospective-aggregate":
            errors.append("Utility expected contract differs")
        if any(
            expected[x] is not None
            for x in (
                "measuredFaultDurationSeconds",
                "coveredDurationSeconds",
                "faultPercentage",
                "severity",
            )
        ):
            errors.append("Invented duration/coverage/severity")
        if case["basis"]["kind"] != "hand" or case["tolerance"] != {"absolute": 0, "relative": 0}:
            errors.append("Utility independent exact hand coverage differs")
    if kinds != KINDS:
        errors.append("Utility seven-kind coverage missing")
    return errors
