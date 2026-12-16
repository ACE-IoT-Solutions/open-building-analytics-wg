"""Closed profile identities and semantic uniqueness, independent of evaluator code."""

from scripts.minimum_oa.constants import (
    AUTHORITY,
    OUTPUT,
    PROFILE,
    RULE,
    TRANSPORT,
    MANIFEST,
    METADATA_SHA,
    QUALIFIED_SHA,
    PROFILE_PATHS,
)

PIPELINE = {
    "minimumOutdoorAir": {
        "profileId": PROFILE,
        "outputContractId": OUTPUT,
        "requestSchema": "minimum-oa/v1/request.schema.json",
        "responseSchema": "minimum-oa/v1/response.schema.json",
        "diagnosticSchema": "minimum-oa/v1/diagnostic.schema.json",
        "conformanceLevel": 1,
    }
}
OUTPUTS = {
    "kind": "exact-source-aggregate",
    "schema": "minimum-oa/v1/response.schema.json",
    "conformanceLevel": 1,
    "fields": ["profileId", "equipmentId", "aggregate"],
}


def card_contract(card):
    if card.get("pipeline") != PIPELINE or card.get("outputs") != OUTPUTS:
        raise ValueError("OA identity requires exact aggregate pipeline/output contract")
    if (
        type(card["pipeline"]["minimumOutdoorAir"]["conformanceLevel"]) is not int
        or type(card["outputs"]["conformanceLevel"]) is not int
    ):
        raise ValueError("OA pipeline/output level must be the integer1")


def qualification(reference):
    """Only a checked exact manifest reference can select the qualified metadata state."""
    if reference == {"path": MANIFEST, "sha256": METADATA_SHA}:
        return "metadata_only"
    if reference == {"path": MANIFEST, "sha256": QUALIFIED_SHA}:
        return "qualified"
    raise ValueError("Unknown OA qualification reference")


def manifest_identity(manifest, reference=None):
    expected = {
        "schemaVersion": "oba-profile-membership-v2",
        "profileId": PROFILE,
        "transportId": TRANSPORT,
        "authorityId": AUTHORITY,
        "outputContractId": OUTPUT,
        "conformanceLevel": 1,
        "availability": "metadata_only" if reference is None else qualification(reference),
        "family": "openfdd",
    }
    if not isinstance(manifest, dict) or any(
        manifest.get(k) != v or type(manifest.get(k)) is not type(v) for k, v in expected.items()
    ):
        raise ValueError("Cross-contract or inconsistent OA manifest")


def capability_identity(record, reference, language: str | None = None):
    path = PROFILE_PATHS.get(language) if language is not None else None
    admitted = qualification(reference) == "qualified" and path is not None
    expected = {
        "schemaVersion": "oba-profile-capability-v2",
        "profileId": PROFILE,
        "outputContractId": OUTPUT,
        "conformanceLevel": 1,
        "status": "implemented" if admitted else "not_implemented",
        "path": path if admitted else None,
        "authorityId": AUTHORITY,
        "membershipManifest": reference,
    }
    if (
        not isinstance(record, dict)
        or record != expected
        or any(type(record.get(k)) is not type(v) for k, v in expected.items())
    ):
        raise ValueError("OA profile capability is inconsistent or cross-bound")


def membership_identity(manifest, slugs):
    cases = manifest.get("cases")
    if not isinstance(cases, list) or any(
        type(row) is not dict
        or type(row.get("ruleId")) is not str
        or type(row.get("caseId")) is not str
        for row in cases
    ):
        raise ValueError("Invalid membership identity kinds")
    identities = [(row["ruleId"], row["caseId"]) for row in cases]
    expected = {(RULE, "oa1:" + slug) for slug in slugs}
    if len(identities) != 101 or len(set(identities)) != 101 or set(identities) != expected:
        raise ValueError("Missing/duplicate/foreign OA membership identity")
