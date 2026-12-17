"""Independent metadata/protocol negatives; synthetic reports prove mechanics, not science."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
from typing import Any

import jsonschema
import pytest

from conformance import minimum_oa as oa, profiles
from conformance.build_matrix import build_matrix, load_reports
from conformance.profile_runner import run
from scripts.minimum_oa.constants import PROFILE, QUALIFIED_SHA, RULE
from scripts.minimum_oa.identity import capability_identity, qualification

ROOT = Path(__file__).resolve().parents[2]
REPORT_REFUSALS: tuple[type[Exception], ...] = (ValueError, jsonschema.ValidationError)
INPUT_REFUSALS: tuple[type[Exception], ...] = (*REPORT_REFUSALS, OSError)
PROPOSALS = ROOT / "docs/evidence/oa1-production-profile-plan-20261216/_generated"


def read(path):
    return json.loads(path.read_bytes())


@pytest.fixture
def qualified_context(tmp_path):
    return build_qualified_context(tmp_path)


def build_qualified_context(tmp_path):
    # Owned literal metadata fixture; no native evaluator is imported or made available.
    from conformance.tests.test_evaluation_profiles import build_context

    context = build_context(tmp_path)
    index = read(ROOT / oa.NATIVE_SOURCE / "authority-index.json")
    paths = {row["path"] for row in index["files"]}
    contract = read(ROOT / oa.NATIVE_SOURCE / "contract.json")
    paths.update(row["originalPath"] for row in contract.get("historicalAuthoringRefs", []))
    paths.update(
        [
            "conformance/minimum_oa.py",
            "docs/evidence/oa1-canonical-contract-draft-20261216/_generated/initial-seven/healthy/request.json",
            "docs/evidence/oa1-canonical-contract-draft-20261216/branch-controls/_generated/hand.json",
            "docs/evidence/oa1-canonical-contract-draft-20261216/null-threshold-controls/_generated/hand.json",
            "rules/openfdd/oa-1/notes.md",
            "rules/openfdd/oa-1/figures/source-flow.json",
            "packages/rust/crates/oba-cli/src/main.rs",
            "packages/rust/crates/oba-cli/src/minimum_oa.rs",
            "scripts/minimum_oa/constants.py",
            "scripts/minimum_oa/identity.py",
            "scripts/minimum_oa/validate.py",
            "scripts/minimum_oa/authority_v2.py",
            "scripts/minimum_oa/authority_v3.py",
            "packages/rust/crates/oba-rules/src/oa1_candidate/tests.rs",
            "scripts/minimum_oa/card_checks.py",
            "scripts/minimum_oa/case_checks.py",
        ]
    )
    for folder in [
        oa.NATIVE_SOURCE,
        "packages/python/src/open_building_analytics/minimum_oa",
        "packages/rust/crates/oba-rules/src/minimum_oa",
    ]:
        paths.update(
            p.relative_to(ROOT).as_posix()
            for p in (ROOT / folder).rglob("*")
            if p.is_file() and p.suffix in {".py", ".rs", ".json"}
        )
    for name in paths:
        destination = context / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, destination)
    for name, proposal in [
        (oa.CARD, "card-proposed.json"),
        (oa.MANIFEST, "membership-qualified.json"),
        (profiles.REGISTRY, "registry-proposed.json"),
    ]:
        shutil.copy2(PROPOSALS / proposal, context / name)
    return context


def mechanics_report(context) -> dict[str, Any]:
    manifest, reference = oa.membership(context)
    return dict(
        schemaVersion="oba-profile-report-v1",
        evaluationProfile=PROFILE,
        membershipManifest=reference,
        language="python",
        corpusDigest=oa.profile_digest(context, "python"),
        results=[
            dict(
                ruleId=RULE,
                caseId=row["caseId"],
                level=1,
                **{"pass": True},
                differences=[],
                implementationVersion="mechanics-fixture-not-science",
                runtimeVersion="mechanics-only",
            )
            for row in manifest["cases"]
        ],
    )


def test_literal_qualified_metadata_has_only_two_available_profile_targets():
    card = read(PROPOSALS / "card-proposed.json")
    reference = {"path": oa.MANIFEST, "sha256": QUALIFIED_SHA}
    assert qualification(reference) == "qualified"
    for language, global_record in card["implementations"].items():
        assert global_record["status"] == "not_implemented" and global_record["path"] is None
        capability_identity(global_record["profiles"][PROFILE], reference, language)
        assert (global_record["profiles"][PROFILE]["status"] == "implemented") == (
            language in {"python", "rust"}
        )


@pytest.mark.parametrize(
    "change",
    [
        "missing",
        "duplicate",
        "cross-rule",
        "cross-case",
        "wrong-level",
        "wrong-manifest",
        "wrong-profile",
        "wrong-language",
        "false-pass",
    ],
)
def test_profile_report_rejects_independent_membership_and_kind_negatives(
    qualified_context, change
):
    report = mechanics_report(qualified_context)
    if change == "missing":
        report["results"].pop()
    elif change == "duplicate":
        report["results"][1] = deepcopy(report["results"][0])
    elif change == "cross-rule":
        report["results"][0]["ruleId"] = "g36.szvav.fc02"
    elif change == "cross-case":
        report["results"][0]["caseId"] = "native:other"
    elif change == "wrong-level":
        report["results"][0]["level"] = 2
    elif change == "wrong-manifest":
        report["membershipManifest"]["sha256"] = "0" * 64
    elif change == "wrong-profile":
        report["evaluationProfile"] = profiles.SZVAV
    elif change == "wrong-language":
        report["language"] = "sql"
    else:
        report["results"][0]["differences"] = ["deliberate contradiction"]
    with pytest.raises(REPORT_REFUSALS):
        profiles.validate_report(report, qualified_context)


def test_stale_profile_digest_cannot_verify(qualified_context):
    report = mechanics_report(qualified_context)
    report["corpusDigest"] = "0" * 64
    assert profiles.validate_report(report, qualified_context) is False
    cells = oa.profile_cells(qualified_context, read(qualified_context / oa.CARD), [report])
    assert cells[PROFILE]["languages"]["python"]["status"] == "failing"


@pytest.mark.parametrize(
    "actual,expected",
    [
        ("0.10", "0.1"),
        ("1", 1),
        (None, "null"),
        ({}, []),
        (True, 1),
        ({"a": "1", "extra": None}, {"a": "1"}),
    ],
)
def test_complete_comparison_does_not_coerce_scale_or_json_kind(actual, expected):
    assert oa.compare(actual, expected)


def test_exact_decimal_and_complete_public_error_are_preserved():
    expected: dict[str, Any] = {
        "profileId": PROFILE,
        "ruleId": RULE,
        "error": {
            "code": "source_execution_error",
            "path": "",
            "message": "Source float8 arithmetic is not representable.",
            "sourceSqlState": "22003",
        },
    }
    assert oa.compare(deepcopy(expected), expected) == []
    changed = deepcopy(expected)
    changed["error"]["sourceSqlState"] = None
    assert oa.compare(changed, expected)


@pytest.mark.parametrize("body", [b'{"x":1,"x":2}', b'{"x":NaN}', b"\xff{}"])
def test_native_response_decoder_rejects_lossy_or_ambiguous_wire(body):
    with pytest.raises((ValueError, UnicodeError)):
        oa.strict_response(body)


def test_oa_evaluator_injection_is_not_a_production_route():
    def poison(*_):
        raise AssertionError("unexpected synthetic evaluator")

    with pytest.raises(ValueError, match="actual native public API"):
        run(ROOT, PROFILE, "python", evaluator=poison)


def test_owned_metadata_only_fixture_remains_unavailable_to_the_normal_runner(qualified_context):
    from scripts.minimum_oa.constants import METADATA_SHA

    reference = {"path": oa.MANIFEST, "sha256": METADATA_SHA}
    template = qualified_context / oa.NATIVE_SOURCE / "membership-template.json"
    shutil.copy2(template, qualified_context / oa.MANIFEST)
    registry = read(qualified_context / profiles.REGISTRY)
    registry["profiles"][PROFILE] = reference
    (qualified_context / profiles.REGISTRY).write_text(json.dumps(registry))
    card = read(qualified_context / oa.CARD)
    for target in card["implementations"].values():
        target["profiles"][PROFILE].update(
            status="not_implemented", path=None, membershipManifest=reference
        )
    (qualified_context / oa.CARD).write_text(json.dumps(card))
    manifest, _ = oa.membership(qualified_context)
    assert manifest["availability"] == "metadata_only"
    with pytest.raises(ValueError, match="metadata-only"):
        oa.run(qualified_context, "python")


def test_unsupported_languages_cannot_gain_profile_cells_from_reports(qualified_context):
    report = mechanics_report(qualified_context)
    report["language"] = "sql"
    card = read(qualified_context / oa.CARD)
    cells = oa.profile_cells(qualified_context, card, [report])[PROFILE]
    assert cells["conformanceLevel"] == 1 and "stateScope" not in cells
    for language in ["sql", "r", "axon", "cdl"]:
        assert cells["languages"][language]["status"] == "not implemented"
        assert cells["languages"][language]["casesPassed"] == 0


def test_empty_subset_cannot_establish_zero_of_zero(qualified_context):
    manifest = read(qualified_context / oa.MANIFEST)
    manifest["cases"] = []
    (qualified_context / oa.MANIFEST).write_text(json.dumps(manifest))
    with pytest.raises(REPORT_REFUSALS):
        oa.membership(qualified_context)


def test_source_authority_inputs_remain_exact():
    index = read(ROOT / oa.NATIVE_SOURCE / "authority-index.json")
    assert len(index["files"]) == 1251
    for record in index["files"]:
        assert hashlib.sha256((ROOT / record["path"]).read_bytes()).hexdigest() == record["sha256"]


def test_stripped_aggregate_rows_cannot_enter_global_namespace(tmp_path):
    foreign = dict(
        language="python",
        corpusDigest="0" * 64,
        results=[
            dict(
                ruleId=RULE,
                caseId="oa1:source-healthy-fraction20",
                level=1,
                **{"pass": True},
                differences=[],
                implementationVersion="mechanics-only",
                runtimeVersion="mechanics-only",
            )
        ],
    )
    path = tmp_path / "foreign.json"
    path.write_text(json.dumps(foreign))
    with pytest.raises(ValueError, match="profile rows"):
        load_reports([path], ROOT)
    before = next(row for row in build_matrix([], ROOT)["rules"] if row["id"] == RULE)
    after = next(row for row in build_matrix([foreign], ROOT)["rules"] if row["id"] == RULE)
    assert before["languages"] == after["languages"]


@pytest.mark.parametrize(
    "change", ["level-bool", "wrong-output", "wrong-path", "unsupported-target"]
)
def test_profile_capability_rejects_cross_contract_and_kind_changes(change):
    card = read(PROPOSALS / "card-proposed.json")
    language = "sql" if change == "unsupported-target" else "python"
    record = deepcopy(card["implementations"][language]["profiles"][PROFILE])
    if change == "level-bool":
        record["conformanceLevel"] = True
    elif change == "wrong-output":
        record["outputContractId"] = "oba-unitary-szvav-json-v1"
    elif change == "wrong-path":
        record["path"] = "other.py"
    else:
        record.update(status="implemented", path=oa.PROFILE_PATHS["python"])
    with pytest.raises(ValueError):
        capability_identity(record, {"path": oa.MANIFEST, "sha256": QUALIFIED_SHA}, language)


@pytest.mark.parametrize("change", ["missing-request", "stale-request", "stale-authority"])
def test_owned_missing_or_stale_input_cannot_acquire_current_membership(qualified_context, change):
    if change == "stale-authority":
        index = read(qualified_context / oa.NATIVE_SOURCE / "authority-index.json")
        selected = next(row for row in index["files"] if row["path"].endswith(".py"))
        path = qualified_context / selected["path"]
        path.write_bytes(path.read_bytes() + b"\n# owned stale-copy probe\n")
    else:
        manifest = read(qualified_context / oa.MANIFEST)
        path = qualified_context / manifest["cases"][0]["request"]["path"]
        if change == "missing-request":
            path.unlink()
        else:
            path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(INPUT_REFUSALS):
        oa.membership(qualified_context)


def test_open_v1_profile_id_shape_still_requires_known_semantic_identity(qualified_context):
    report = mechanics_report(qualified_context)
    report["evaluationProfile"] = "unregistered-profile-v1"
    schema = read(qualified_context / "conformance/profile-results.schema.json")
    jsonschema.validate(report, schema)
    with pytest.raises(ValueError, match="Unknown evaluation profile"):
        profiles.validate_report(report, qualified_context)


@pytest.mark.parametrize("level", [0, 2, True, 1.5])
def test_oa_schema_level_branch_refuses_other_levels(qualified_context, level):
    report = mechanics_report(qualified_context)
    report["results"][0]["level"] = level
    with pytest.raises(jsonschema.ValidationError):
        profiles.validate_report(report, qualified_context)


def test_complete_but_nonpassing_mechanics_report_cannot_verify(qualified_context):
    report = mechanics_report(qualified_context)
    report["results"][0].update({"pass": False, "differences": ["declared mechanics failure"]})
    assert profiles.validate_report(report, qualified_context)
    cells = oa.profile_cells(qualified_context, read(qualified_context / oa.CARD), [report])
    assert cells[PROFILE]["languages"]["python"]["status"] == "failing"
    assert cells[PROFILE]["languages"]["python"]["casesPassed"] == 0


def test_full_comparison_retains_nested_fields_array_order_and_decimal_text():
    expected = {"aggregate": {"fault_hours": "0.00", "covered_hours": "1.00"}, "a": [1, 2]}
    assert not oa.compare(deepcopy(expected), expected)
    for actual in [
        {"aggregate": {"fault_hours": "0.00"}, "a": [1, 2]},
        {"aggregate": expected["aggregate"], "a": [2, 1]},
        {"aggregate": {"fault_hours": "0", "covered_hours": "1.00"}, "a": [1, 2]},
    ]:
        assert oa.compare(actual, expected)
