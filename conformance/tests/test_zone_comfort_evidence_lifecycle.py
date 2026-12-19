"""Metadata-only historical/fresh lifecycle; never import or evaluate the SDK."""

import builtins
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path

import jsonschema
import pytest

import conformance.profiles as profiles
import conformance.zone_comfort as zone
import conformance.zone_comfort_evidence as evidence

ROOT = Path(__file__).resolve().parents[2]
SDK_ENTRY = ROOT / "packages/python/src/open_building_analytics/__init__.py"


@pytest.fixture(autouse=True)
def no_sdk(monkeypatch):
    original = builtins.__import__

    def checked(name, *args, **kwargs):
        if name == "open_building_analytics" or name.startswith("open_building_analytics."):
            raise AssertionError("SDK import prohibited in lifecycle metadata checks")
        return original(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", checked)


def historical_report():
    # Historical evaluation is independent of any later current-report projection.
    digest = "0239063444c16a98de820f33c788c69cdf9afd45473c4dc7b1a77fb096aae0a7"
    archive = ROOT / (
        "docs/evidence/zone-comfort-native-20261218/_generated/report-admission-3485/objects/"
        + digest
        + ".gz"
    )
    raw = gzip.decompress(archive.read_bytes())
    assert hashlib.sha256(raw).hexdigest() == digest
    return json.loads(raw)


def fresh_fixture():
    """Approved historical rows with current controller digest, not an admitted new report."""
    value = historical_report()
    value["corpusDigest"] = zone.profile_digest(ROOT, "python")
    return value


def forbid_owned_proof(*args, **kwargs):
    raise AssertionError("Historical no-credit classification opened expensive owned proof")


def test_original_report_is_stale_before_old_proof_is_opened(monkeypatch):
    value = historical_report()
    assert (
        value["corpusDigest"] == "85808e15366145dd6248f75a17b88573d64b91433ce10112a6ec0ba5d091aba4"
    )
    monkeypatch.setattr(evidence, "validate_saved_report", forbid_owned_proof)
    assert not profiles.validate_report(value, ROOT)


def test_sdk_entry_footprint_makes_old_report_stale_without_import(monkeypatch):
    value = fresh_fixture()
    original = Path.read_bytes

    def changed(path):
        raw = original(path)
        return raw + b"\n# SDK export-only metadata test\n" if path == SDK_ENTRY else raw

    monkeypatch.setattr(Path, "read_bytes", changed)
    assert zone.profile_digest(ROOT, "python") != value["corpusDigest"]
    monkeypatch.setattr(evidence, "validate_saved_report", forbid_owned_proof)
    assert not profiles.validate_report(value, ROOT)


@pytest.mark.parametrize(
    "mutation",
    [
        "schema",
        "partial",
        "duplicate",
        "foreign",
        "level-bool",
        "level1",
        "language",
        "pass-differences",
    ],
)
def test_stale_report_still_obeys_schema_and_basic_membership(mutation, monkeypatch):
    value = historical_report()
    if mutation == "schema":
        del value["schemaVersion"]
    elif mutation == "partial":
        value["results"].pop()
    elif mutation == "duplicate":
        value["results"][-1] = deepcopy(value["results"][0])
    elif mutation == "foreign":
        value["results"][0]["ruleId"] = "openfdd.oa-1"
    elif mutation == "level-bool":
        value["results"][0]["level"] = True
    elif mutation == "level1":
        value["results"][0]["level"] = 1
    elif mutation == "language":
        value["language"] = "rust"
    else:
        value["results"][0]["differences"] = ["inconsistent passing row"]
    monkeypatch.setattr(evidence, "validate_saved_report", forbid_owned_proof)
    expected: tuple[type[Exception], ...] = (ValueError, jsonschema.ValidationError)
    with pytest.raises(expected):
        profiles.validate_report(value, ROOT)


def test_current_same_owned_source_still_requires_complete_proof(monkeypatch):
    value = fresh_fixture()
    original = evidence.validate_saved_report
    calls = []

    def checked(root, report):
        calls.append(report["corpusDigest"])
        return original(root, report)

    monkeypatch.setattr(evidence, "validate_saved_report", checked)
    assert profiles.validate_report(value, ROOT)
    assert calls == [value["corpusDigest"]]


@pytest.mark.parametrize("field", ["runtimeVersion", "implementationVersion", "pass"])
def test_fresh_tampered_rows_do_not_get_current_credit(field):
    value = fresh_fixture()
    value["results"][0][field] = False if field == "pass" else "not-observed"
    with pytest.raises(ValueError, match="accepted actual outcome"):
        profiles.validate_report(value, ROOT)


def test_fresh_index_unavailable_is_not_mapped_to_stale(monkeypatch):
    value = fresh_fixture()

    def missing(root):
        raise ValueError("Owned index unavailable")

    monkeypatch.setattr(evidence, "load_index", missing)
    with pytest.raises(ValueError, match="Owned index unavailable"):
        profiles.validate_report(value, ROOT)


def test_fresh_digest_cannot_bypass_changed_sdk_owner(monkeypatch):
    original = Path.read_bytes

    def changed(path):
        raw = original(path)
        return raw + b"\n# unqualified SDK export\n" if path == SDK_ENTRY else raw

    monkeypatch.setattr(Path, "read_bytes", changed)
    value = fresh_fixture()
    with pytest.raises(ValueError, match="Owned qualification byte"):
        profiles.validate_report(value, ROOT)


def test_current_digest_failure_is_not_silently_stale(monkeypatch):
    def invalid(*args, **kwargs):
        raise ValueError("Current source membership unverifiable")

    monkeypatch.setattr(profiles, "profile_digest", invalid)
    with pytest.raises(ValueError, match="Current source membership unverifiable"):
        profiles.validate_report(historical_report(), ROOT)


def test_historical_fixture_survives_current_report_refresh(monkeypatch):
    before = historical_report()
    canonical = ROOT / "conformance/profile-results/zone-comfort-python.json"
    original = Path.read_bytes

    def refreshed(path):
        if path == canonical:
            value = deepcopy(before)
            value["corpusDigest"] = "0" * 64
            return json.dumps(value).encode()
        return original(path)

    monkeypatch.setattr(Path, "read_bytes", refreshed)
    assert json.loads(canonical.read_bytes())["corpusDigest"] == "0" * 64
    assert historical_report() == before
    assert historical_report()["corpusDigest"] == (
        "85808e15366145dd6248f75a17b88573d64b91433ce10112a6ec0ba5d091aba4"
    )
