"""Mutate metadata contracts/attribution; never import or run a detector."""

from copy import deepcopy
import json
import hashlib
from pathlib import Path

import pytest

from scripts.minimum_oa.case_checks import case_identity
from scripts.minimum_oa.constants import MANIFEST, PROFILE
from scripts.minimum_oa.identity import (
    capability_identity,
    card_contract,
    manifest_identity,
    membership_identity,
)
from scripts.minimum_oa.validate import checked, expected_sources, loads, validate, validator

ROOT = Path(__file__).resolve().parents[2]


def load(path):
    return json.loads((ROOT / path).read_bytes())


@pytest.fixture(scope="module")
def metadata():
    return load("rules/openfdd/oa-1/card.yaml"), load(MANIFEST), expected_sources(ROOT)


def test_complete_default_qualified_metadata():
    result = validate(ROOT)
    assert (result["cases"], result["aggregateCases"], result["sourceRefusals"]) == (101, 89, 12)
    assert result["availability"] == "qualified" and result["evaluatorsExecuted"] is False
    assert set(result["kinds"]) == {
        "healthy",
        "fault",
        "boundary",
        "missing",
        "gap",
        "gate_off",
        "irregular",
    }


def test_v1_branches_preserved():
    folder = "docs/evidence/oa1-public-contract-phase1-20261216/_generated/"
    for name in ["profile-capability", "profile-membership"]:
        old = load(folder + name + "-v1-before.json")
        assert load("spec/" + name + ".schema.json")["oneOf"][0] == {
            k: v for k, v in old.items() if k not in ("$schema", "$id")
        }
    old = load(folder + "rule-card-schema-before.json")
    from scripts.vpacc_r_custody import before_vpacc_r

    from scripts.chilled_water.custody import before_chilled_water

    new = before_vpacc_r(before_chilled_water(load("spec/rule-card.schema.json")))
    for lang in old["properties"]["implementations"]["properties"]:
        old_cap = old["properties"]["implementations"]["properties"][lang]["properties"][
            "profiles"
        ]["additionalProperties"]
        assert (
            new["properties"]["implementations"]["properties"][lang]["properties"]["profiles"][
                "additionalProperties"
            ]["oneOf"][0]
            == old_cap
        )
    assert new["allOf"][0]["else"] == old["allOf"][0]
    assert new["properties"]["pipeline"]["oneOf"][:-1] == old["properties"]["pipeline"]["oneOf"]
    assert new["properties"]["outputs"]["oneOf"][:-1] == old["properties"]["outputs"]["oneOf"]


@pytest.mark.parametrize(
    "mutation", ["duplicate", "missing", "foreign-rule", "foreign-case", "empty", "nonstring"]
)
def test_closed_membership_identity(metadata, mutation):
    manifest = deepcopy(metadata[1])
    if mutation == "duplicate":
        manifest["cases"][1]["caseId"] = manifest["cases"][0]["caseId"]
    elif mutation == "missing":
        manifest["cases"].pop()
    elif mutation == "foreign-rule":
        manifest["cases"][0]["ruleId"] = "g36.szvav.fc02"
    elif mutation == "foreign-case":
        manifest["cases"][0]["caseId"] = "oa1:unreviewed"
    elif mutation == "empty":
        manifest["cases"] = []
    else:
        manifest["cases"][0]["caseId"] = {"number": 1}
    if mutation == "duplicate":
        assert validator("profile-membership.schema.json", ROOT).is_valid(manifest)
    with pytest.raises(ValueError):
        membership_identity(manifest, metadata[2])


@pytest.mark.parametrize(
    "key,value",
    [
        ("profileId", "foreign"),
        ("outputContractId", "foreign"),
        ("transportId", "foreign"),
        ("authorityId", "foreign"),
        ("availability", "qualified"),
        ("conformanceLevel", True),
    ],
)
def test_manifest_contract_binding(metadata, key, value):
    manifest = deepcopy(metadata[1])
    reference = {
        "path": MANIFEST,
        "sha256": hashlib.sha256((ROOT / MANIFEST).read_bytes()).hexdigest(),
    }
    manifest_identity(manifest, reference)
    manifest[key] = "metadata_only" if key == "availability" else value
    with pytest.raises(ValueError):
        manifest_identity(manifest, reference)


@pytest.mark.parametrize(
    "key,value",
    [
        ("profileId", "foreign"),
        ("outputContractId", "foreign"),
        ("authorityId", "foreign"),
        ("status", "verified"),
        ("path", "private.py"),
        ("conformanceLevel", True),
        ("stateScope", "derived-only-v1"),
        ("classifierId", "invented"),
    ],
)
def test_capability_unavailable_and_not_classifier_contract(metadata, key, value):
    record = deepcopy(metadata[0]["implementations"]["python"]["profiles"][PROFILE])
    reference = record["membershipManifest"]
    capability_identity(record, reference, "python")
    record[key] = value
    with pytest.raises(ValueError):
        capability_identity(record, reference, "python")
    if key in ("classifierId", "stateScope"):
        assert not validator("profile-capability.schema.json", ROOT).is_valid(record)


@pytest.mark.parametrize(
    "legacy", ["rules/openfdd/ahu-ducthi/card.yaml", "rules/g36.mzvav/fc01/card.yaml"]
)
def test_oa_id_requires_aggregate_pipeline_both_directions(metadata, legacy):
    old = load(legacy)
    schema = validator("rule-card.schema.json", ROOT)
    assert schema.is_valid(old)
    card = deepcopy(metadata[0])
    card["pipeline"] = old["pipeline"]
    card["outputs"] = old["outputs"]
    assert not schema.is_valid(card)
    with pytest.raises(ValueError):
        card_contract(card)
    card = deepcopy(metadata[0])
    card["id"] = old["id"]
    assert not schema.is_valid(card)


@pytest.mark.parametrize(
    "field",
    [
        "profileId",
        "outputContractId",
        "requestSchema",
        "responseSchema",
        "diagnosticSchema",
        "conformanceLevel",
    ],
)
def test_exact_pipeline_refs(metadata, field):
    card = deepcopy(metadata[0])
    card["pipeline"]["minimumOutdoorAir"][field] = "foreign"
    assert not validator("rule-card.schema.json", ROOT).is_valid(card)
    with pytest.raises(ValueError):
        card_contract(card)


@pytest.mark.parametrize(
    "mutation", ["resultKind", "basisKind", "originalHand", "sourceEvidence", "locator", "level"]
)
def test_case_attribution_and_result_kind_not_just_hash_valid(metadata, mutation):
    _, manifest, known = metadata
    item = next(r for r in manifest["cases"] if "branch-controls" in r["caseId"])
    case = checked(ROOT, item["case"])
    slug = item["caseId"].removeprefix("oa1:")
    _, expected, kind, basis = known[slug]
    if mutation == "resultKind":
        case["resultKind"] = "aggregate" if "error" in expected else "diagnostic"
    elif mutation == "basisKind":
        case["basis"]["kind"] = (
            "hand-and-source-oracle" if "error" in expected else "oba-original-diagnostic"
        )
    elif mutation == "originalHand":
        other = next(r for r in manifest["cases"] if r["caseId"].startswith("oa1:source-"))
        case["basis"][mutation] = checked(ROOT, other["case"])["basis"][mutation]
        checked(ROOT, case["basis"][mutation])
    elif mutation == "sourceEvidence":
        other = next(r for r in manifest["cases"] if "null-threshold-controls" in r["caseId"])
        case["basis"][mutation] = checked(ROOT, other["case"])["basis"][mutation]
        checked(ROOT, case["basis"][mutation], False)
    elif mutation == "locator":
        case["basis"][mutation] = "Another valid source locator"
    else:
        case["level"] = 1.0
    with pytest.raises(ValueError):
        case_identity(case, item["caseId"], kind, basis, expected)


def test_actual_reference_stale_missing_and_unsafe(metadata):
    ref = deepcopy(
        metadata[0]["implementations"]["python"]["profiles"][PROFILE]["membershipManifest"]
    )
    ref["sha256"] = "0" * 64
    with pytest.raises(ValueError):
        checked(ROOT, ref)
    for path in ["../outside.json", "/tmp/outside.json"]:
        with pytest.raises(ValueError):
            checked(ROOT, {"path": path, "sha256": "0" * 64})
    with pytest.raises(OSError):
        checked(ROOT, {"path": "spec/missing-oa-fixture.json", "sha256": "0" * 64})


def test_public_only_equipment_NUL_and_unicode_controls():
    folder = ROOT / "spec/minimum-oa/v1/contract-controls/_generated"
    hand = load("spec/minimum-oa/v1/contract-controls/_generated/hand.json")
    request_schema = validator("minimum-oa/v1/request.schema.json", ROOT)
    success_schema = validator("minimum-oa/v1/response.schema.json", ROOT)
    error_schema = validator("minimum-oa/v1/diagnostic.schema.json", ROOT)
    for case in hand["cases"]:
        raw = (folder / (case["id"] + ".request.txt")).read_bytes()
        expected = json.loads((folder / (case["id"] + ".expected.json")).read_bytes())
        assert (error_schema if "error" in expected else success_schema).is_valid(expected)
        if not case["rawIsStrictJson"]:
            with pytest.raises(ValueError):
                loads(raw)
            assert expected["error"]["code"] == "strict_json"
        else:
            request = loads(raw)
            assert request_schema.is_valid(request) is (case["id"] != "escaped-NUL-equipment")
            if case["id"] == "valid-Unicode-equipment":
                assert (
                    expected["equipmentId"]
                    == expected["aggregate"]["equipment_id"]
                    == request["binding"]["equipmentId"]
                )


def test_reserved_oa_capability_key_cannot_attach_to_other_card(metadata):
    other = load("rules/openfdd/ahu-ducthi/card.yaml")
    other["implementations"]["python"].setdefault("profiles", {})[PROFILE] = deepcopy(
        metadata[0]["implementations"]["python"]["profiles"][PROFILE]
    )
    assert not validator("rule-card.schema.json", ROOT).is_valid(other)


def test_exact_custody_projection_and_unknown_mutations_fail_closed():
    from scripts.minimum_oa.custody import before_minimum_oa

    current = load("spec/rule-card.schema.json")
    old = load(
        "docs/evidence/oa1-public-contract-phase1-20261216/_generated/rule-card-schema-before.json"
    )
    assert before_minimum_oa(current) == old
    changed = deepcopy(current)
    changed["properties"]["title"]["minLength"] = 2
    assert before_minimum_oa(changed) == changed
    from scripts.firstsix_sql_custody import SCHEMA_SQL, before_sql, canonical_sha

    assert canonical_sha(before_sql(changed)) != SCHEMA_SQL


@pytest.mark.parametrize(
    "operand",
    [
        "stage",
        "sourceOperand",
        "aparOperand",
        "vpaccOperand",
        "unitaryOperand",
        "aircxOperand",
        "economizerOperand",
    ],
)
def test_aggregate_card_rejects_other_procedural_namespaces(metadata, operand):
    card = deepcopy(metadata[0])
    card["math"]["symbols"][0][operand] = (
        "current"
        if operand == "stage"
        else "row-predicate"
        if operand == "economizerOperand"
        else "S"
    )
    assert not validator("rule-card.schema.json", ROOT).is_valid(card)


def test_oa_addition_cannot_hide_changed_card_from_historical_proof(tmp_path):
    from conformance.tests.schedule_runtime_admission_support import preceding_cards

    path = tmp_path / "rules/openfdd/oa-1/card.yaml"
    path.parent.mkdir(parents=True)
    card = load("rules/openfdd/oa-1/card.yaml")
    card["title"] += " unreviewed"
    path.write_text(json.dumps(card))
    with pytest.raises(AssertionError):
        preceding_cards(tmp_path, [path])


def test_oa_operand_guard_mutation_is_not_peeled():
    from scripts.minimum_oa.custody import before_minimum_oa

    changed = load("spec/rule-card.schema.json")
    changed["allOf"][7]["then"]["properties"]["math"] = {}
    assert before_minimum_oa(changed) == changed
