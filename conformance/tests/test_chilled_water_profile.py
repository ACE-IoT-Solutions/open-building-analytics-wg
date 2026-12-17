"""Unavailable real metadata and independent protocol negatives; no scientific execution."""

from copy import deepcopy
import json
from pathlib import Path
import shutil
from typing import Any

import jsonschema

import pytest

from conformance import chilled_water as chw, profiles
from conformance.profile_runner import run
from conformance.profile_matrix import profile_cells
from scripts.chilled_water.validate import metadata_paths
from scripts.chilled_water.admission import unavailable_bytes

ROOT = Path(__file__).resolve().parents[2]
INPUT_REFUSALS: tuple[type[Exception], ...] = (ValueError, OSError)
REPORT_REFUSALS: tuple[type[Exception], ...] = (ValueError, jsonschema.ValidationError)


def read(path):
    return json.loads(path.read_bytes())


@pytest.fixture
def context(tmp_path):
    # Materialize the complete validator and native933 closure in a single batch.
    paths = set(metadata_paths(ROOT))
    index = read(ROOT / chw.NATIVE_SOURCE / "authority-index.json")
    paths.update(ROOT / row["path"] for row in index["files"])
    paths.update((ROOT / chw.NATIVE_SOURCE).glob("*.json"))
    for source in paths:
        target = tmp_path / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    for name, body in unavailable_bytes(ROOT).items():
        (tmp_path / name).write_bytes(body)
    return tmp_path


def test_real_unavailable_membership_and_six_disjoint_cells(context):
    manifest, reference = profiles.membership(context, chw.PROFILE)
    assert len(manifest["cases"]) == 66
    assert manifest["availability"] == "metadata_only"
    card = read(context / chw.CARD)
    before = deepcopy(card)
    for language in ("python", "rust"):
        with pytest.raises(ValueError, match="metadata-only"):
            profiles.capability(card, language, chw.PROFILE, reference, context)
        with pytest.raises(ValueError, match="metadata-only"):
            run(context, chw.PROFILE, language)
    cells = profile_cells(context, card, [])[chw.PROFILE]
    assert cells["conformanceLevel"] == 1
    assert set(cells["languages"]) == {"python", "rust", "sql", "r", "axon", "cdl"}
    assert all(cell["status"] == "not implemented" for cell in cells["languages"].values())
    assert all(cell["casesRequired"] == 66 for cell in cells["languages"].values())
    assert card == before
    assert all(record["status"] == "not_implemented" for record in card["implementations"].values())


def test_runner_rejects_injected_science_before_calling_it():
    def poison(*args):
        raise AssertionError("injected evaluator must never execute")

    with pytest.raises(ValueError, match="actual native public API"):
        run(ROOT, chw.PROFILE, "python", evaluator=poison)


@pytest.mark.parametrize("mutation", ["missing", "stale", "duplicate", "cross-profile"])
def test_closed_membership_refuses_mutated_authority(context, mutation):
    index = read(context / chw.NATIVE_SOURCE / "authority-index.json")
    if mutation in {"missing", "stale"}:
        target = context / index["files"][0]["path"]
        if mutation == "missing":
            target.unlink()
        else:
            target.write_bytes(target.read_bytes() + b"\n")
    else:
        target = context / chw.MANIFEST
        manifest = read(target)
        if mutation == "duplicate":
            manifest["cases"][1] = manifest["cases"][0]
        else:
            manifest["profileId"] = profiles.MINIMUM_OA
        target.write_text(json.dumps(manifest))
    with pytest.raises(INPUT_REFUSALS):
        chw.membership(context)


@pytest.mark.parametrize(
    "actual, expected", [(True, 1), ("1", 1), ("1.0", "1.00"), ({}, {"x": None}), ([1], [1, 2])]
)
def test_complete_comparison_preserves_kind_scale_keys_and_length(actual, expected):
    assert chw.compare(actual, expected)


def test_native_primitive_shapes_compare_without_decimal_conversion():
    assert (
        chw.compare(
            {"aggregate": {"total": "0.00000000000000000000", "missing": None}},
            {"aggregate": {"total": "0.00000000000000000000", "missing": None}},
        )
        == []
    )


@pytest.mark.parametrize("mutation", ["duplicate", "missing", "foreign", "level2", "boolean-level"])
def test_report_membership_and_level_reject_before_unavailable_gate(mutation):
    # Explicitly synthetic mechanics report, never a scientific result.
    manifest, reference = chw.membership(ROOT)
    report: dict[str, Any] = dict(
        schemaVersion="oba-profile-report-v1",
        evaluationProfile=chw.PROFILE,
        membershipManifest=reference,
        language="python",
        corpusDigest="0" * 64,
        results=[
            dict(
                ruleId=chw.RULE,
                caseId=row["caseId"],
                level=1,
                **{"pass": True},
                differences=[],
                implementationVersion="mechanics-not-science",
                runtimeVersion="mechanics",
            )
            for row in manifest["cases"]
        ],
    )
    if mutation == "duplicate":
        report["results"][1] = report["results"][0]
    elif mutation == "missing":
        report["results"].pop()
    elif mutation == "foreign":
        report["results"][0]["caseId"] = "oa1:healthy"
    else:
        report["results"][0]["level"] = 2 if mutation == "level2" else True
    with pytest.raises(REPORT_REFUSALS):
        profiles.validate_report(report, ROOT)


@pytest.mark.parametrize("raw", [b'{"a":1,"a":2}', b'{"a":NaN}', b"\xff{}"])
def test_native_response_refuses_duplicate_constant_and_invalid_utf8(raw):
    with pytest.raises(ValueError):
        chw.strict_response(raw)


def test_registered_actual_response_validation_covers_all_frozen_shapes():
    manifest, _ = chw.membership(ROOT)
    schemas = chw.response_validators(ROOT)
    for member in manifest["cases"]:
        expected = read(ROOT / member["expected"]["path"])
        assert chw.response_differences(expected, schemas) == []
        changed = {**expected, "unregistered": True}
        assert chw.response_differences(changed, schemas)
    assert chw.response_differences({"profileId": profiles.MINIMUM_OA, "groups": []}, schemas)
    assert chw.response_differences(
        {"profileId": chw.PROFILE, "groups": [{"aggregate": {}}]}, schemas
    )
