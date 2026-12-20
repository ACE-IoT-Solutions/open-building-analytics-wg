"""A metadata refresh cannot replace the unchanged scientific owners or observations."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

import conformance.zone_comfort_evidence as evidence
import conformance.zone_comfort_refresh as refresh
from conformance.tests.test_zone_comfort_report_admission import no_sdk_import  # noqa: F401

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.usefixtures("no_sdk_import")


@pytest.mark.parametrize("change", ["native", "resource", "route", "membership"])
def test_refresh_refuses_changes_outside_its_closed_metadata_delta(monkeypatch, change):
    descriptor = json.loads((ROOT / refresh.REFRESH).read_bytes())
    if change == "native":
        next(
            r
            for r in descriptor["sourceIdentity"]["moduleFiles"]
            if r["path"].endswith("/__init__.py")
        )["sha256"] = "0" * 64
    elif change == "resource":
        next(
            r
            for r in descriptor["sourceIdentity"]["resources"]
            if r["path"] not in refresh.RESOURCE_EDITS
        )["sha256"] = "0" * 64
    elif change == "route":
        descriptor["routes"].pop("sdist")
    else:
        descriptor["sourceIdentity"]["moduleFiles"].pop()
    original = evidence.body

    def changed_body(root, reference):
        return (
            json.dumps(descriptor).encode()
            if reference["path"] == refresh.REFRESH
            else original(root, reference)
        )

    monkeypatch.setattr(evidence, "body", changed_body)
    with pytest.raises(ValueError):
        refresh.effective_identity(ROOT, evidence.load_index(ROOT))


@pytest.mark.parametrize("change", ["result", "warning", "mutation", "field-type", "source"])
def test_refresh_checks_actual_captures_without_importing_or_unpickling_sdk(monkeypatch, change):
    original = refresh.decoded

    def changed_capture(root, reference):
        raw = original(root, reference)
        value = json.loads(raw) if raw.startswith(b'{\n  "results"') else None
        if value is None:
            return raw
        value = deepcopy(value)
        if change == "result":
            value["results"][0]["runtimeVersion"] = "invented-runtime"
        elif change == "warning":
            value["outcomes"][0]["warnings"] = ["unexpected"]
        elif change == "mutation":
            value["outcomes"][0]["inputUnchanged"] = False
        elif change == "field-type":
            value["outcomes"][0]["complete19Fields"] = 19.0
        else:
            value["captureSourceSHA256"] = "0" * 64
        return json.dumps(value).encode()

    monkeypatch.setattr(refresh, "decoded", changed_capture)
    with pytest.raises(ValueError):
        refresh.effective_identity(ROOT, evidence.load_index(ROOT))
