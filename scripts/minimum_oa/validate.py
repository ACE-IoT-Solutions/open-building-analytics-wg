"""Validate unavailable OA-1 metadata/closed authority without importing an evaluator."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
from typing import Any, cast

import jsonschema
from referencing import Registry, Resource

from scripts.minimum_oa.card_checks import validate_content
from scripts.minimum_oa.case_checks import case_identity
from scripts.minimum_oa.identity import (
    card_contract,
    capability_identity,
    manifest_identity,
    membership_identity,
)
from scripts.minimum_oa.constants import (
    KINDS,
    LANGUAGES,
    MANIFEST,
    PRESERVATION_SHA,
    PROFILE,
    RULE,
    SOURCE_ERROR,
)

ROOT = Path(__file__).resolve().parents[2]
DRAFT = "docs/evidence/oa1-canonical-contract-draft-20261216"


def _pairs(items):
    value = {}
    for key, item in items:
        if key in value:
            raise ValueError("Duplicate decoded metadata key")
        value[key] = item
    return value


def loads(body):
    def bad(_):
        raise ValueError("Nonstandard metadata constant")

    return json.loads(body, object_pairs_hook=_pairs, parse_constant=bad)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def checked(root, ref, json_value=True):
    if not isinstance(ref, dict) or set(ref) != {"path", "sha256"}:
        raise ValueError("Invalid reference fields")
    path = Path(ref["path"])
    if (
        path.is_absolute()
        or ".." in path.parts
        or not (root / path).resolve().is_relative_to(root.resolve())
    ):
        raise ValueError("Unsafe metadata path")
    body = (root / path).read_bytes()
    if sha(body) != ref["sha256"]:
        raise ValueError("Stale metadata reference: " + str(path))
    return loads(body) if json_value else body


def validator(name, root=ROOT):
    registry = Registry()
    documents = {}
    for path in (root / "spec").rglob("*.schema.json"):
        value = loads(path.read_bytes())
        resource = Resource.from_contents(value)
        relative = path.relative_to(root / "spec").as_posix()
        for key in [relative, path.as_uri(), value.get("$id", path.as_uri())]:
            registry = registry.with_resource(key, resource)
        documents[relative] = value
    schema = documents[name]
    jsonschema.Draft202012Validator.check_schema(schema)
    factory = cast(Any, jsonschema.Draft202012Validator)
    return factory(schema, registry=registry, format_checker=jsonschema.FormatChecker())


def expected_sources(root):
    """Only structural projection; decimals and hand controls are independent frozen data."""
    draft = root / DRAFT
    sources = {}

    def reference(path):
        return {"path": path.relative_to(root).as_posix(), "sha256": sha(path.read_bytes())}

    archive_ref = reference(
        root / "docs/evidence/oa1-postgresql-oracle-20261216/_generated/first-probe.tar.gz"
    )
    for row in loads((draft / "_generated/all-bound-index.json").read_bytes())["cases"]:
        path = draft / "_generated/all-bound" / row["id"]
        basis = {
            "kind": "hand-and-source-oracle",
            "source": "openfdd-5.1.0",
            "locator": "Original source case "
            + row["sourceCaseId"]
            + "; explicit singular equipment binding, no new arithmetic.",
            "originalHand": reference(
                root
                / "docs/evidence/oa1-hand-authority-20261216/_generated"
                / row["sourceCaseId"]
                / "arithmetic.json"
            ),
            "sourceEvidence": archive_ref,
        }
        sources["source-" + row["id"]] = (
            (path / "request.json").read_bytes(),
            loads((path / "expected.json").read_bytes()),
            row["kind"],
            basis,
        )
    for packet in ["branch-controls", "null-threshold-controls"]:
        for case in loads((draft / packet / "_generated/hand.json").read_bytes())["cases"]:
            source = case["request"]
            request = deepcopy(
                loads((draft / "_generated/initial-seven/healthy/request.json").read_bytes())
            )
            request["timestampUtc"] = [row["timestamp_utc"] for row in source["rows"]]
            request["columns"] = {
                role: [row[role] for row in source["rows"]] for role in request["columns"]
            }
            request["parameterization"] = {
                "adapter": "source-tuner-v1",
                "pollSeconds": source["pollSeconds"],
                "overrides": source["params"],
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
            else:
                expected = {
                    "profileId": PROFILE,
                    "equipmentId": "OA-HAND",
                    "aggregate": case["expected"],
                }
            evidence = "docs/evidence/oa1-private-candidate-20261216/" + (
                "v2/_generated/first-source11/branches-receipt.json"
                if packet == "null-threshold-controls"
                else "_generated/first-new15-source/branches-receipt.json"
            )
            basis = {
                "kind": "oba-original-diagnostic"
                if "error" in expected
                else "hand-and-source-oracle",
                "source": "openfdd-5.1.0",
                "locator": packet
                + "/"
                + case["id"]
                + ": "
                + case["handArithmetic"]
                + " Public error text is separately declared OBA contract; original SQLSTATE retained.",
                "originalHand": reference(draft / packet / "_generated/hand.json"),
                "sourceEvidence": reference(root / evidence),
            }
            sources[packet + "-" + case["id"]] = (
                (json.dumps(request, indent=2) + "\n").encode(),
                expected,
                "boundary",
                basis,
            )
    if len(sources) != 101:
        raise ValueError("Frozen authority must contain exactly101singular inputs")
    return sources


def validate(root=ROOT, card_path=None) -> dict[str, Any]:
    root = Path(root).resolve()
    card_path = root / "rules/openfdd/oa-1/card.yaml" if card_path is None else Path(card_path)
    card = loads(card_path.read_bytes())
    validator("rule-card.schema.json", root).validate(card)
    if (card["id"], card["family"], card["specVersion"], card["status"]) != (
        RULE,
        "openfdd",
        "0.5.0",
        "draft",
    ):
        raise ValueError("OA card identity/version/review status differs")
    card_contract(card)
    validate_content(card, root)
    if not (card_path.parent / "notes.md").read_text().strip():
        raise ValueError("Missing original teaching notes")
    registry = loads((root / "spec/evaluation-profiles/registry.json").read_bytes())
    validator("profile-registry.schema.json", root).validate(registry)
    reference = registry["profiles"].get(PROFILE)
    if reference is None or reference["path"] != MANIFEST:
        raise ValueError("Unknown/misbound OA registry key")
    manifest = checked(root, reference)
    validator("profile-membership.schema.json", root).validate(manifest)
    manifest_identity(manifest, reference)
    if manifest["sourcePreservation"]["sha256"] != PRESERVATION_SHA:
        raise ValueError("Independent preservation authority changed")
    preserved = checked(root, manifest["sourcePreservation"])
    from scripts.minimum_oa.authority_v2 import preservation_refs

    for item in preservation_refs(root, preserved):
        checked(root, item, False)
    from scripts.minimum_oa.authority_v2 import checked_contract
    from scripts.minimum_oa import authority_v3

    if checked_contract(root).get("authorityContractVersion") == authority_v3.VERSION:
        authority_v3.source_tooling(root)
    freeze_path = root / "docs/evidence/oa1-hand-authority-20261216/_generated/hand-freeze.json"
    for pin in loads(freeze_path.read_bytes())["files"]:
        if sha((root / pin["path"]).read_bytes()) != pin["sha256"]:
            raise ValueError("Original independent hand source drift")
    source_pins = loads(
        (
            root / "docs/evidence/oa1-hand-authority-20261216/_generated/source-pins.json"
        ).read_bytes()
    )
    for pin in source_pins["files"]:
        if sha((root / pin["path"]).read_bytes()) != pin["sha256"]:
            raise ValueError("Pinned upstream source drift")
    for language in LANGUAGES:
        global_record = card["implementations"][language]
        if global_record["status"] != "not_implemented" or global_record["path"] is not None:
            raise ValueError("Global OA availability must remain unavailable")
        if set(global_record.get("profiles", {})) != {PROFILE}:
            raise ValueError("OA card profile key differs")
        record = global_record["profiles"][PROFILE]
        validator("profile-capability.schema.json", root).validate(record)
        capability_identity(record, reference, language)
    known = expected_sources(root)
    membership_identity(manifest, known)
    kinds, refusals = set(), 0
    request_validator = validator("minimum-oa/v1/request.schema.json", root)
    case_validator = validator("minimum-oa/v1/case.schema.json", root)
    success_validator = validator("minimum-oa/v1/response.schema.json", root)
    error_validator = validator("minimum-oa/v1/diagnostic.schema.json", root)
    actual_paths = set()
    for row in manifest["cases"]:
        case, request, expected = [
            checked(root, row[key]) for key in ["case", "request", "expected"]
        ]
        case_validator.validate(case)
        request_validator.validate(request)
        (error_validator if "error" in expected else success_validator).validate(expected)
        slug = row["caseId"].removeprefix("oa1:")
        wanted_raw, wanted_expected, kind, basis = known[slug]
        if (
            root / row["request"]["path"]
        ).read_bytes() != wanted_raw or expected != wanted_expected:
            raise ValueError("Request/expected differs from pinned original projection")
        case_identity(case, row["caseId"], kind, basis, wanted_expected)
        if row["kind"] != kind:
            raise ValueError("Manifest kind differs")
        checked(root, case["basis"]["originalHand"])
        checked(root, case["basis"]["sourceEvidence"], False)
        kinds.add(kind)
        refusals += "error" in expected
        for key in ["case", "request", "expected"]:
            expected_path = f"rules/openfdd/oa-1/native-vectors/{slug}/{key}.json"
            if row[key]["path"] != expected_path:
                raise ValueError("Cross-profile asset path")
            actual_paths.add(expected_path)
    if kinds != KINDS or refusals != 12:
        raise ValueError("Seven-kind or twelve source-refusal coverage differs")
    files = {
        p.relative_to(root).as_posix()
        for p in (card_path.parent / "native-vectors").glob("*/*.json")
    }
    if files != actual_paths:
        raise ValueError("Extra/missing native asset membership")
    figure = loads((card_path.parent / "figures/source-flow.json").read_bytes())
    ids = [node["id"] for node in figure["graph"]["nodes"]]
    if (
        len(set(ids)) != len(ids)
        or not figure["alt"]
        or any(e["from"] not in ids or e["to"] not in ids for e in figure["graph"]["edges"])
    ):
        raise ValueError("Invalid original explanatory figure")
    return {
        "profileId": PROFILE,
        "cases": 101,
        "aggregateCases": 89,
        "sourceRefusals": 12,
        "kinds": sorted(kinds),
        "availability": manifest["availability"],
        "evaluatorsExecuted": False,
    }


def validate_card(path, root=ROOT):
    try:
        validate(root, path)
    except (ValueError, KeyError, TypeError, OSError, jsonschema.ValidationError) as error:
        return [str(error)]
    return []


if __name__ == "__main__":
    print(json.dumps(validate(), indent=2))
