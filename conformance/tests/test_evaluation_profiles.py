"""Profile evidence never replaces preserved global obligations or activates a gate."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
from typing import Any, TypedDict, cast

import jsonschema
import pytest

from conformance import profiles as p
from conformance.profile_matrix import profile_cells
from conformance.profile_runner import compact_json, run
from conformance.unitary_szvav import authority_paths

ROOT = Path(__file__).resolve().parents[2]


def build_context(tmp_path: Path) -> Path:
    def copy(path):
        relative = path.relative_to(ROOT)
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)

    for path in (ROOT / "spec").rglob("*"):
        if path.is_file():
            copy(path)
    from conformance.schedule_runtime import copy_context

    copy_context(ROOT, tmp_path)
    for path in authority_paths(ROOT):
        copy(path)
    manifest, _ = p.membership(ROOT, p.SZVAV)
    reference = manifest["preservationInventory"]
    copy(ROOT / reference["path"])
    inventory = p.checked(ROOT, reference)
    names = set(inventory["operationalFilePins"])
    for row in inventory["conditionRecords"]:
        names.update(row["files"])
    for name in names:
        copy(ROOT / name)
    for path in (ROOT / "rules/g36.szvav").rglob("*"):
        if path.is_file() and (path.name == "card.yaml" or "native-vectors" in path.parts):
            copy(path)
    # Missing-capability fixtures stay explicit as production profiles are admitted.
    for path in (tmp_path / "rules/g36.szvav").glob("*/card.yaml"):
        value = json.loads(path.read_bytes())
        for implementation in value["implementations"].values():
            implementation.pop("profiles", None)
        path.write_text(json.dumps(value))
    for name in [
        "profiles.py",
        "profile_runner.py",
        "profile_matrix.py",
        "unitary_szvav.py",
        "build_matrix.py",
        "profile-results.schema.json",
        "results.schema.json",
    ]:
        copy(ROOT / "conformance" / name)
    for module in [
        "packages/python/src/open_building_analytics/unitary_szvav",
        "packages/rust/crates/oba-rules/src/unitary_szvav",
    ]:
        for path in (ROOT / module).rglob("*"):
            if path.is_file() and path.suffix in {".py", ".rs", ".json"}:
                copy(path)
    return tmp_path


@pytest.fixture
def context(tmp_path):
    return build_context(tmp_path)


ProfileResult = TypedDict(
    "ProfileResult",
    {
        "ruleId": str,
        "caseId": str,
        "level": int,
        "pass": bool,
        "differences": list[str],
        "implementationVersion": str,
        "runtimeVersion": str,
    },
)


class ProfileReport(TypedDict):
    schemaVersion: str
    evaluationProfile: str
    membershipManifest: dict[str, str]
    language: str
    corpusDigest: str
    results: list[ProfileResult]


PROFILE_ERRORS: tuple[type[Exception], ...] = (ValueError, jsonschema.ValidationError)


def report(root) -> ProfileReport:
    manifest, reference = p.membership(root, p.SZVAV)
    return {
        "schemaVersion": "oba-profile-report-v1",
        "evaluationProfile": p.SZVAV,
        "membershipManifest": reference,
        "language": "python",
        "corpusDigest": p.profile_digest(root, "python", p.SZVAV),
        "results": [
            {
                "ruleId": row["ruleId"],
                "caseId": row["caseId"],
                "level": 2,
                "pass": True,
                "differences": [],
                "implementationVersion": "test",
                "runtimeVersion": "test",
            }
            for row in manifest["cases"]
        ],
    }


def card(root, slug="fc02", admitted=False):
    result = json.loads((root / f"rules/g36.szvav/{slug}/card.yaml").read_bytes())
    if admitted:
        _, reference = p.membership(root, p.SZVAV)
        result["implementations"]["python"]["profiles"] = {
            p.SZVAV: dict(
                schemaVersion="oba-profile-capability-v1",
                status="implemented",
                path="packages/python/src/open_building_analytics/unitary_szvav/public.py",
                policyId="oba-g36-fcu-sz-60s-v1",
                classifierId="oba-g36-sz-common-oa-state-v1",
                stateScope="derived-only-v1",
                authorityId="oba-szvav-native-hand-20261216-v2",
                membershipManifest=reference,
            )
        }
    return result


def repin_manifest(root, edit):
    registry_path = root / p.REGISTRY
    registry = json.loads(registry_path.read_bytes())
    ref = registry["profiles"][p.SZVAV]
    path = root / ref["path"]
    manifest = json.loads(path.read_bytes())
    edit(manifest)
    path.write_text(json.dumps(manifest))
    ref["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    registry_path.write_text(json.dumps(registry))


def test_exact_membership_and_per_card_scope(context):
    manifest, _ = p.membership(context, p.SZVAV)
    assert len(manifest["cases"]) == 253
    cell = profile_cells(context, card(context), [])[p.SZVAV]["languages"]["python"]
    assert cell["casesRequired"] == sum(r["ruleId"] == "g36.szvav.fc02" for r in manifest["cases"])
    assert cell["casesRequired"] < 253
    assert cell["status"] == "not implemented"


@pytest.mark.parametrize("mutation", ["duplicate", "missing", "unknown", "crossprofile"])
def test_manifest_semantic_membership_rejections(context, mutation):
    def edit(m):
        if mutation == "duplicate":
            m["cases"].append(m["cases"][0])
        elif mutation == "missing":
            m["cases"].pop()
        elif mutation == "unknown":
            m["cases"][0]["caseId"] = "native:unknown"
        else:
            m["cases"][0]["ruleId"] = "g36.fcu.fc01"

    repin_manifest(context, edit)
    with pytest.raises(PROFILE_ERRORS):
        p.membership(context, p.SZVAV)


@pytest.mark.parametrize("mutation", ["duplicate", "missing", "unknown", "crossprofile"])
def test_report_membership_rejections(context, mutation):
    value = report(context)
    if mutation == "duplicate":
        value["results"].append(deepcopy(value["results"][0]))
    elif mutation == "missing":
        value["results"].pop()
    elif mutation == "unknown":
        value["results"][0]["caseId"] = "native:unknown"
    else:
        value["evaluationProfile"] = "oba-unitary-fcu-json-v1"
    with pytest.raises(ValueError):
        p.validate_report(value, context)


def test_stale_missing_and_unavailable_profile_cannot_verify(context):
    value = report(context)
    original = card(context)
    assert (
        profile_cells(context, original, [value])[p.SZVAV]["languages"]["python"]["status"]
        != "verified"
    )
    configured = card(context, admitted=True)
    value["corpusDigest"] = "0" * 64
    assert not p.validate_report(value, context)
    assert (
        profile_cells(context, configured, [value])[p.SZVAV]["languages"]["python"]["status"]
        != "verified"
    )
    configured["implementations"]["python"]["profiles"][p.SZVAV]["membershipManifest"]["sha256"] = (
        "0" * 64
    )
    assert (
        profile_cells(context, configured, [report(context)])[p.SZVAV]["languages"]["python"][
            "status"
        ]
        != "verified"
    )


def test_preserved_legacy_byte_drift_is_rejected(context):
    path = context / "rules/g36.szvav/fc02/vectors/fault/input.csv"
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="Preserved legacy source drift"):
        p.membership(context, p.SZVAV)


def test_preserved_inventory_drift_is_rejected(context):
    manifest, _ = p.membership(context, p.SZVAV)
    path = context / manifest["preservationInventory"]["path"]
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="Profile source drift"):
        p.membership(context, p.SZVAV)


def test_runtime_resource_drift_invalidates_profile_digest(context):
    before = p.profile_digest(context, "python", p.SZVAV)
    path = (
        context
        / "packages/python/src/open_building_analytics/unitary_szvav/source/error-policy.json"
    )
    path.write_bytes(path.read_bytes() + b" ")
    assert p.profile_digest(context, "python", p.SZVAV) != before


def test_namespaces_are_disjoint(context, tmp_path):
    from conformance.build_matrix import load_reports

    value = report(context)
    path = tmp_path / "profile.json"
    path.write_text(json.dumps(value))
    with pytest.raises(ValueError, match="global report namespace"):
        load_reports([path], context)
    del cast(Any, value)["evaluationProfile"]
    path.write_text(json.dumps(value))
    with pytest.raises(PROFILE_ERRORS):
        p.load_profile_reports([path], context)


def test_profile_only_evidence_never_verifies_or_activates_global_contract(context, monkeypatch):
    from conformance.build_matrix import build_matrix

    for path in (context / "rules/g36.szvav").glob("*/card.yaml"):
        path.write_text(json.dumps(card(context, path.parent.name, admitted=True)))
    value = report(context)
    matrix = build_matrix([value], context, profile_reports=[value])
    for row in matrix["rules"]:
        assert row["languages"]["python"]["status"] == "not implemented"
        assert row["profiles"][p.SZVAV]["languages"]["python"]["status"] == "verified"
    assert matrix["policyObligations"]["oba-g36-fcu-sz-60s-v1"]["casesRequired"] == 155
    assert matrix["policyObligations"]["oba-g36-fcu-sz-60s-v1"]["status"] == "open"
    from open_building_analytics import engine

    monkeypatch.setattr(
        engine, "describe", lambda rule_id: card(context, rule_id.rsplit(".", 1)[1])
    )
    with pytest.raises(NotImplementedError, match="not_implemented"):
        engine.run("g36.szvav.fc02", cast(Any, object()))


def test_profile_report_does_not_activate_missing_profile_gate(context, monkeypatch):
    from open_building_analytics.unitary_szvav import public

    assert p.validate_report(report(context), context)
    monkeypatch.setattr(
        public, "describe", lambda rule_id: card(context, rule_id.rsplit(".", 1)[1])
    )
    assert (
        public.evaluate_request("g36.szvav.fc02", cast(Any, object()))["error"]["code"]
        == "not_implemented"
    )


def test_runner_refuses_missing_profile_before_calling_evaluator(context):
    def poison(*_):
        raise AssertionError("Public evaluator must remain untouched")

    with pytest.raises(ValueError, match="Missing profile capability"):
        run(context, p.SZVAV, "python", evaluator=poison)


def test_compaction_preserves_raw_numeric_and_string_tokens():
    raw = r' { "x": -0.0, "y": 1e400, "z": " a \" b " }'
    assert compact_json(raw) == r'{"x":-0.0,"y":1e400,"z":" a \" b "}'


def test_optional_card_schema_is_backward_compatible(context):
    from scripts.validate_cards import validator

    schema = validator("rule-card.schema.json", context)
    schema.validate(card(context))
    schema.validate(card(context, admitted=True))
    bad = card(context, admitted=True)
    bad["implementations"]["python"]["profiles"][p.SZVAV]["status"] = True
    with pytest.raises(jsonschema.ValidationError):
        schema.validate(bad)


def test_stale_profile_record_cannot_change_public_gate(context, monkeypatch):
    from open_building_analytics.unitary_szvav import public

    proposed = card(context, admitted=True)
    proposed["implementations"]["python"]["profiles"][p.SZVAV]["status"] = "not_implemented"
    assert (
        profile_cells(context, proposed, [report(context)])[p.SZVAV]["languages"]["python"][
            "status"
        ]
        != "verified"
    )
    monkeypatch.setattr(public, "describe", lambda _: proposed)
    assert (
        public.evaluate_request(proposed["id"], cast(Any, object()))["error"]["code"]
        == "not_implemented"
    )


def test_runner_full_membership_uses_literal_requests_and_complete_comparison(context):
    from conformance.unitary_szvav import native_cases

    originals = {}
    for path in (context / "rules/g36.szvav").glob("*/card.yaml"):
        path.write_text(json.dumps(card(context, path.parent.name, admitted=True)))
        for item in native_cases(context, "g36.szvav." + path.parent.name):
            originals[(item["ruleId"], item["request"])] = item["expected"]
    seen = []

    def fixture_evaluator(rule_id, raw):
        seen.append((rule_id, raw))
        answer = deepcopy(originals[(rule_id, raw)])
        if len(seen) == 1:
            answer["unexpected"] = True
        return answer

    value, diagnostics = run(context, p.SZVAV, "python", evaluator=fixture_evaluator)
    assert len(seen) == len(diagnostics) == len(value["results"]) == 253
    assert len(set(seen)) == len(originals)
    assert len({(r["ruleId"], r["caseId"]) for r in value["results"]}) == 253
    assert sum(not row["pass"] for row in value["results"]) == 1
    assert p.validate_report(value, context)


@pytest.mark.parametrize("failure", ["missing", "stale", "failed", "level"])
def test_declared_profile_with_incomplete_evidence_blocks_conformance(context, failure):
    configured = card(context, admitted=True)
    value = report(context)
    if failure == "stale":
        value["corpusDigest"] = "0" * 64
    elif failure == "failed":
        value["results"][0]["pass"] = False
        value["results"][0]["differences"] = ["declared failure"]
    elif failure == "level":
        value["results"][0]["level"] = 1
    evidence = [] if failure == "missing" else [value]
    # Select the card owning the mutated row so this probes its own subset.
    configured = card(context, value["results"][0]["ruleId"].rsplit(".", 1)[1], admitted=True)
    cell = profile_cells(context, configured, evidence)[p.SZVAV]["languages"]["python"]
    assert cell["status"] == {"missing": "unverified", "stale": "stale"}.get(failure, "failing")
    assert cell["casesPassed"] == 0


def test_strict_response_preserves_number_kind_and_signed_zero():
    import struct
    from conformance.profile_runner import strict_response

    value = strict_response('{"n":-0,"b":false,"z":0.0}')
    assert type(value["b"]) is bool
    assert struct.pack(">d", value["n"]) == struct.pack(">d", -0.0)
    assert struct.pack(">d", value["z"]) == struct.pack(">d", 0.0)
    for raw in ['{"x":1,"x":2}', '{"x":NaN}', '{"x":1e400}']:
        with pytest.raises(ValueError):
            strict_response(raw)


@pytest.mark.parametrize(
    "selected",
    [
        "g36.szvav.fc2",
        "g36.szvav.fc002",
        "g36.szvav.fc+2",
        "g36.szvav.fc-2",
        "g36.szvav.fc02 ",
        "g36.szvav.fc 02",
        "g36.szvav.fc01",
        "g36.szvav.fc16",
        "g36.szvav.fc2.0",
        None,
        True,
        2,
        [],
        {},
    ],
)
def test_profile_requires_exact_canonical_identity_before_condition_lookup(context, selected):
    configured = card(context, admitted=True)
    configured["id"] = selected
    _, reference = p.membership(context, p.SZVAV)
    with pytest.raises(ValueError, match="noncanonical profile card identity"):
        p.capability(configured, "python", p.SZVAV, reference, context)
    cell = profile_cells(context, configured, [report(context)])[p.SZVAV]["languages"]["python"]
    assert cell["status"] != "verified"
    assert cell["casesPassed"] == 0


def test_zero_own_subset_cannot_verify_even_with_a_valid_capability(context, monkeypatch):
    from conformance import profile_matrix

    configured = card(context, admitted=True)
    manifest, reference = p.membership(context, p.SZVAV)
    manifest["cases"] = [r for r in manifest["cases"] if r["ruleId"] != configured["id"]]
    monkeypatch.setattr(profile_matrix, "membership", lambda *_: (manifest, reference))
    cell = profile_matrix.profile_cells(context, configured, [report(context)])[p.SZVAV][
        "languages"
    ]["python"]
    assert cell["status"] != "verified"
    assert cell["casesRequired"] == cell["casesPassed"] == 0
    assert "no own profile membership subset" in cell["reason"]


@pytest.mark.parametrize("scope", ["global", "profile"])
def test_historical_schema_guard_rejects_other_capability_changes(scope):
    from conformance.tests.reset_trim_admission_support import historical_schema

    document = json.loads((ROOT / "spec/rule-card.schema.json").read_bytes())
    implementations = document["properties"]["implementations"]["anyOf"][0]
    properties = implementations["properties"]["python"]["properties"]
    if scope == "global":
        properties["status"]["enum"].append("unreviewed")
    else:
        properties["profiles"]["additionalProperties"]["oneOf"][0]["properties"]["status"][
            "enum"
        ].append("unreviewed")
    refusals: tuple[type[Exception], ...] = (AssertionError, ValueError)
    with pytest.raises(refusals):
        historical_schema(document)
