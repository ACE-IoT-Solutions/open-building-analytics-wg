"""Static saved admission controls; SDK/evaluator imports are forbidden in consumers."""

import builtins
from copy import deepcopy
import json
from pathlib import Path
from typing import Any

import pytest
import jsonschema

from conformance.profiles import validate_report
from conformance.zone_comfort import PROFILE, RULES, membership, profile_digest, profile_cells
import conformance.zone_comfort as zone
import conformance.zone_comfort_evidence as evidence

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def no_sdk_import(monkeypatch):
    original = builtins.__import__

    def checked(name, *args, **kwargs):
        if name == "open_building_analytics" or name.startswith("open_building_analytics."):
            raise AssertionError("SDK import veto in static admission controls")
        return original(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", checked)


def candidate_report() -> dict[str, Any]:
    """Unit fixture from owned approved rows; this does not manufacture a published report."""
    index = evidence.load_index(ROOT)
    return dict(
        schemaVersion="oba-profile-report-v1",
        evaluationProfile=PROFILE,
        membershipManifest=deepcopy(index["sourceIdentity"]["membershipManifest"]),
        language="python",
        corpusDigest=profile_digest(ROOT, "python"),
        results=deepcopy(index["approvedReportRows"]),
    )


def test_saved_fixture_is_fresh_and_named_cells_accept_without_sdk():
    report = candidate_report()
    assert validate_report(report, ROOT)
    rule = RULES[0]
    card = json.loads((ROOT / "rules/openfdd" / rule.split(".", 1)[1] / "card.yaml").read_bytes())
    cell = profile_cells(ROOT, card, [report])[PROFILE]["python"]
    assert cell["status"] == "passing" and cell["casesPassed"] == cell["casesRequired"]
    assert card["implementations"]["python"]["status"] == "not_implemented"
    assert card["implementations"]["python"]["profiles"][PROFILE]["status"] == "implemented"


REPORT_MUTATIONS = [
    "report-partial26",
    "report-duplicate",
    "report-foreign-rule",
    "report-language",
    "report-level1",
    "report-level-bool",
    "report-pass-number",
    "report-runtime",
    "report-implementation",
    "report-differences",
    "qualification-extras-as-membership",
    "caller-index-override",
    "membership-reference-wrong",
]


@pytest.mark.parametrize("control", REPORT_MUTATIONS)
def test_report_tampering_cannot_gain_credit(control):
    value = candidate_report()
    row = value["results"][0]
    if control == "report-partial26":
        value["results"].pop()
    elif control == "report-duplicate":
        value["results"][-1] = deepcopy(row)
    elif control == "report-foreign-rule":
        row["ruleId"] = "openfdd.oa-1"
    elif control == "report-language":
        value["language"] = "rust"
    elif control == "report-level1":
        row["level"] = 1
    elif control == "report-level-bool":
        row["level"] = True
    elif control == "report-pass-number":
        row["pass"] = 1
    elif control == "report-runtime":
        row["runtimeVersion"] += ";unobserved"
    elif control == "report-implementation":
        row["implementationVersion"] = "unobserved"
    elif control == "report-differences":
        row["differences"] = ["not accepted"]
    elif control == "qualification-extras-as-membership":
        row["caseId"] = "python-bool"
    elif control == "caller-index-override":
        value["qualificationIndex"] = {"path": "caller.json", "sha256": "0" * 64}
    elif control == "membership-reference-wrong":
        value["membershipManifest"]["sha256"] = "0" * 64
    expected_errors: tuple[type[Exception], ...] = (ValueError, jsonschema.ValidationError)
    with pytest.raises(expected_errors) as caught:
        validate_report(value, ROOT)
    assert not isinstance(caught.value, AssertionError), (
        "Consumer attempted SDK instead of rejection"
    )


INDEX_MUTATIONS = [
    "index-byte-drift",
    "one-route-missing",
    "artifact-wrong",
    "evaluation-source-wrong",
    "native-byte-drift",
    "contract-resource-drift",
    "typed-input-binding-drift",
    "missing-saved-row",
    "missing-independent-review",
    "unpaired-state",
]


@pytest.mark.parametrize("control", INDEX_MUTATIONS)
def test_owned_index_changes_cannot_be_adopted(control, tmp_path):
    value = deepcopy(evidence.load_index(ROOT))
    if control == "index-byte-drift":
        value["normalization"] += " changed"
    elif control == "one-route-missing":
        del value["outcomes"][0]["rawLineage"]["sdist-wheel"]
    elif control == "artifact-wrong":
        value["evaluatedArtifacts"]["direct-wheel"]["sha256"] = "0" * 64
    elif control == "evaluation-source-wrong":
        value["evaluationSourceCommit"] = "0" * 40
    elif control == "native-byte-drift":
        value["sourceIdentity"]["moduleFiles"][0]["sha256"] = "0" * 64
    elif control == "contract-resource-drift":
        value["sourceIdentity"]["resources"][0]["sha256"] = "0" * 64
    elif control == "typed-input-binding-drift":
        value["outcomes"][0]["actualNormalizedOutcome"]["complete19"]["type"] = "list"
    elif control == "missing-saved-row":
        value["outcomes"].pop()
    elif control == "missing-independent-review":
        del value["reviews"]["wholeIndependent"]
    elif control == "unpaired-state":
        value["namedAvailability"] = "qualified"
    path = tmp_path / evidence.INDEX
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(value, indent=2) + "\n")
    with pytest.raises(ValueError, match="bytes differ"):
        evidence.load_index(tmp_path)


def test_missing_owned_index_is_unavailable(tmp_path):
    with pytest.raises(ValueError, match="Missing owned"):
        evidence.load_index(tmp_path)


def test_stale_report_has_no_credit():
    value = candidate_report()
    value["corpusDigest"] = "0" * 64
    assert not validate_report(value, ROOT)


def test_metadata_only_state_cannot_gain_credit(monkeypatch):
    value = candidate_report()
    current, reference = membership(ROOT)
    unavailable = deepcopy(current)
    unavailable["availability"] = "metadata_only"
    monkeypatch.setattr(zone, "membership", lambda root: (unavailable, reference))
    with pytest.raises(ValueError, match="declaration"):
        validate_report(value, ROOT)


def test_actual_physical_capability_still_attempts_sdk_before_returning():
    manifest, reference = membership(ROOT)
    card = json.loads((ROOT / "rules/openfdd/zone-co2-hi/card.yaml").read_bytes())
    assert manifest["availability"] == "implemented"
    with pytest.raises(AssertionError, match="SDK import veto"):
        zone.capability(ROOT, card, "python", reference)


def test_no_matching_evidence_keeps_zero_credit():
    card = json.loads((ROOT / "rules/openfdd/zone-co2-hi/card.yaml").read_bytes())
    for reports in ([], [{"evaluationProfile": "foreign", "language": "python"}]):
        cell = profile_cells(ROOT, card, reports)[PROFILE]["python"]
        assert cell["status"] == "unverified" and cell["casesPassed"] == 0


def isolated_copy(root, relative, content):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def test_current_native_bytes_are_checked_before_later_modules(tmp_path):
    index = evidence.load_index(ROOT)
    manifest, reference = membership(ROOT)
    first = index["sourceIdentity"]["moduleFiles"][0]
    original = (ROOT / first["path"]).read_bytes()
    isolated_copy(tmp_path, first["path"], bytes([original[0] ^ 1]) + original[1:])
    with pytest.raises(ValueError, match="Owned qualification bytes differ"):
        evidence.declared(tmp_path, index, manifest, reference)


def test_current_canonical_resource_bytes_are_checked(tmp_path):
    first = evidence.load_index(ROOT)["sourceIdentity"]["resources"][0]
    original = (ROOT / first["path"]).read_bytes()
    isolated_copy(tmp_path, first["path"], bytes([original[0] ^ 1]) + original[1:])
    with pytest.raises(ValueError, match="Owned qualification bytes differ"):
        evidence.body(tmp_path, first)


def test_owned_source_alias_is_checked_before_later_modules(tmp_path):
    index = evidence.load_index(ROOT)
    manifest, reference = membership(ROOT)
    first = index["sourceIdentity"]["moduleFiles"][0]
    target = isolated_copy(tmp_path, "alias-target.txt", (ROOT / first["path"]).read_bytes())
    alias = tmp_path / first["path"]
    alias.parent.mkdir(parents=True)
    alias.symlink_to(target)
    with pytest.raises(ValueError, match="Owned qualification aliases"):
        evidence.declared(tmp_path, index, manifest, reference)


def first_object_fixture(tmp_path):
    index = evidence.load_index(ROOT)
    ref = index["proofCopyIndex"]
    raw = (ROOT / ref["path"]).read_bytes()
    isolated_copy(tmp_path, ref["path"], raw)
    first = json.loads(raw)["logicalFiles"][0]["stored"]
    return index, first, (ROOT / first["path"]).read_bytes()


def test_compressed_proof_bytes_are_checked_before_later_objects(tmp_path):
    index, first, original = first_object_fixture(tmp_path)
    altered = bytes([original[0] ^ 1]) + original[1:]
    isolated_copy(tmp_path, first["path"], altered)
    with pytest.raises(ValueError, match="Qualification compressed bytes differ"):
        evidence.provenance(tmp_path, index)


def test_owned_proof_alias_is_checked_before_later_objects(tmp_path):
    index, first, original = first_object_fixture(tmp_path)
    target = isolated_copy(tmp_path, "alias-target.gz", original)
    alias = tmp_path / first["path"]
    alias.parent.mkdir(parents=True)
    alias.symlink_to(target)
    with pytest.raises(ValueError, match="Owned qualification aliases"):
        evidence.provenance(tmp_path, index)
