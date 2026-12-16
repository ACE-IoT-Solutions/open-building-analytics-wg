"""Exact metadata-only projections; original schemas, cards and vectors stay pinned."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

SCHEMA_BEFORE = "4e856e60d856796e9b96e40e6ce3af1c99f12a0d70e072391285dcc2466509d7"
SCHEMA_REVIEWED = "13611945f5b0df0da701a771d82a5df5f2b7b85afd1764fb790091ddb06bade4"
PROFILE = "oba-unitary-szvav-json-v1"
PREIMAGES = Path("docs/evidence/szvav-profile-admission-20261216/_generated/preimages")
PATHS = {
    "python": "packages/python/src/open_building_analytics/unitary_szvav/public.py",
    "rust": "packages/rust/crates/oba-rules/src/unitary_szvav/mod.rs",
}


def canonical_sha(document):
    return hashlib.sha256(
        json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def before_profiles(document):
    """Peel the reviewed optional fields only; existing guards handle all other inputs."""
    result = deepcopy(document)
    if canonical_sha(document) != SCHEMA_REVIEWED:
        return result
    languages = result["properties"]["implementations"]["properties"]
    assert set(languages) == {"python", "rust", "sql", "r", "axon", "cdl"}
    for language in languages.values():
        del language["properties"]["profiles"]
    assert canonical_sha(result) == SCHEMA_BEFORE, "Profiles changed older schema branches"
    return result


def profile_record(language):
    """Fixed reviewed derived-state contract; never infer a new profile from card data."""
    return dict(
        schemaVersion="oba-profile-capability-v1",
        status="implemented",
        path=PATHS[language],
        policyId="oba-g36-fcu-sz-60s-v1",
        classifierId="oba-g36-sz-common-oa-state-v1",
        stateScope="derived-only-v1",
        authorityId="oba-szvav-native-hand-20261216-v2",
        membershipManifest=dict(
            path="spec/evaluation-profiles/szvav-derived-v1.json",
            sha256="0324b0ee5ed0e727e6a7ce7113796bb7adcf18c6aebde3f5a05a6a4886ebf8a5",
        ),
    )


def profile_card_bytes(document):
    """Keep generated capability records compact without changing authored fields."""
    rendered = deepcopy(document)
    replacements = {}
    for language in PATHS:
        record = rendered["implementations"][language]["profiles"][PROFILE]
        marker = f"__OBA_PROFILE_{language}__"
        replacements[json.dumps(marker)] = json.dumps(
            record, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        )
        rendered["implementations"][language]["profiles"][PROFILE] = marker
    body = json.dumps(rendered, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    for marker, record in replacements.items():
        if body.count(marker) != 1:
            raise ValueError("Profile formatter marker collision")
        body = body.replace(marker, record)
    return body.encode()


def preserves_global_card(root: Path, relative: str, original_sha: str) -> bool:
    """Admit exactly fourteen revision/profile additions, preserving every old byte."""
    names = {f"rules/g36.szvav/fc{n:02}/card.yaml" for n in range(2, 16)}
    if relative not in names:
        return False
    original = root / PREIMAGES / relative
    current = root / relative
    if not original.is_file() or not current.is_file():
        return False
    body = original.read_bytes()
    if hashlib.sha256(body).hexdigest() != original_sha:
        return False
    expected = json.loads(body)
    for language in PATHS:
        implementation = expected["implementations"][language]
        if (
            implementation["status"] != "not_implemented"
            or implementation["path"] is not None
            or "profiles" in implementation
        ):
            return False
        implementation["profiles"] = {PROFILE: profile_record(language)}
    expected["revision"] += 1
    return current.read_bytes() == profile_card_bytes(expected)
