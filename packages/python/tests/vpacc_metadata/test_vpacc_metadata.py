"""VPACC pre-native metadata/custody controls; never evaluate a CUSUM recurrence."""

from copy import deepcopy
import csv
import hashlib
import json
from pathlib import Path
from typing import Any, cast

import pandas as pd
import pytest

from scripts.logic_tools import analyse
from scripts.validate_cards import validator
from scripts.vpacc_profiles import available, fixture_admission, validate_binding, validate_vpacc

ROOT = Path(__file__).resolve().parents[4]
FROZEN = ROOT / "docs/evidence/c5-metadata-admission/frozen-candidates"
CARDS = sorted((ROOT / "rules/vpacc").glob("*/card.yaml"))
VECTORS = [case for card in CARDS for case in card.parent.glob("vectors/*/case.json")]
CONTROLS = sorted((ROOT / "spec/vpacc/admission").glob("*/*.json"))


def read(path):
    return json.loads(path.read_text())


@pytest.mark.parametrize("path", CARDS, ids=lambda path: path.parent.name)
def test_three_registry_bound_procedures_and_scoped_capabilities(path):
    card = read(path)
    assert validator("rule-card.schema.json", ROOT).is_valid(card)
    assert not validate_vpacc(card, ROOT)
    assert card["status"] == "draft" and card["logic"]["kind"] == "procedural"
    for language, item in card["implementations"].items():
        if language in {"python", "rust", "r", "sql"}:
            assert item["status"] == "implemented" and (ROOT / item["path"]).is_file()
            if language == "sql":
                assert item["path"] == f"packages/sql/vpacc/rules/{path.parent.name}.sql"
        else:
            assert item["path"] is None and item["status"] == "not_implemented"
    assert not analyse(card, ROOT)["errors"]


@pytest.mark.parametrize("path", CARDS, ids=lambda path: path.parent.name)
def test_r_admission_preserves_exact_paths_and_unavailable_targets(path):
    card = read(path)
    schema = validator("rule-card.schema.json", ROOT)
    assert card["implementations"]["r"]["path"] == "packages/r/R/vpacc-api.R"
    assert schema.is_valid(card) and not validate_vpacc(card, ROOT)
    unavailable = deepcopy(card)
    unavailable["implementations"]["r"].update(status="not_implemented", path=None)
    assert schema.is_valid(unavailable) and not validate_vpacc(unavailable, ROOT)
    for status, entrypoint in (
        ("implemented", None),
        ("implemented", "packages/r/R/api.R"),
        ("not_implemented", "packages/r/R/vpacc-api.R"),
    ):
        invalid = deepcopy(card)
        invalid["implementations"]["r"].update(status=status, path=entrypoint)
        assert not schema.is_valid(invalid) and validate_vpacc(invalid, ROOT)
    for language in ("sql", "axon", "cdl"):
        invalid = deepcopy(card)
        invalid["implementations"][language].update(
            status="implemented", path="packages/r/R/vpacc-api.R"
        )
        assert not schema.is_valid(invalid) and validate_vpacc(invalid, ROOT)


@pytest.mark.parametrize("path", VECTORS, ids=lambda path: str(path.relative_to(ROOT / "rules")))
def test_actual_fixture_schema_and_structural_refusals(path):
    card, case, expected = (
        read(path.parents[2] / "card.yaml"),
        read(path),
        read(path.parent / "expected.json"),
    )
    assert validator("vpacc-vector-case.schema.json", ROOT).is_valid(case)
    assert validator("vpacc-vector-expected.schema.json", ROOT).is_valid(expected)
    with (path.parent / "input.csv").open() as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        refusal = fixture_admission(card, case, reader.fieldnames, rows, ROOT)
    if "error" in expected:
        assert refusal == expected["error"]["code"] == "invalid_timestamp"
        assert "raw" not in expected and "summary" not in expected
    else:
        assert refusal is None
        assert len(expected["raw"]) == len(rows) == len(expected["diagnostics"]["upperCusum"])


@pytest.mark.parametrize(
    "path", CONTROLS, ids=lambda path: str(path.relative_to(ROOT / "spec/vpacc/admission"))
)
def test_all_frozen_admission_controls_without_observation_math(path):
    control = read(path)
    name = control["cardId"].split(".", 1)[1]
    card = read(ROOT / "rules/vpacc" / name / "card.yaml")
    given, expected = control["input"], control["expected"]
    refusal = fixture_admission(
        card, {"vpaccBinding": given["binding"]}, given["fieldnames"], given["rows"], ROOT
    )
    if expected["accepted"]:
        assert refusal is None
        assert available(card["id"], given["binding"]["structural"]) is False
    else:
        assert refusal == expected["reason"]


@pytest.mark.parametrize("value", [True, "0", None, float("nan"), float("inf"), 10**400])
def test_calibration_finite_typed_ingress_refuses_without_traceback(value):
    card = read(CARDS[0])
    binding = read(CARDS[0].parent / "vectors/sustained-fault/case.json")["vpaccBinding"]
    binding["calibration"]["mu"] = value
    assert any("invalid_calibration" in error for error in validate_binding(card, binding, ROOT))


def test_procedural_namespace_cannot_become_a_canonical_or_source_expression():
    for path in (ROOT / "rules").glob("*/*/card.yaml"):
        card = read(path)
        if card["family"] == "vpacc":
            card["logic"] = {"kind": "expression", "expression": {"constant": True}}
        elif card["math"]["symbols"]:
            card["math"]["symbols"][0]["vpaccOperand"] = "S"
        else:
            # Screening procedures admit no expression symbols at all.
            card["math"]["symbols"].append({"vpaccOperand": "S"})
        # Later Source profiles permit prose-only symbols. Their metadata analyzer
        # must still reject a foreign operand even where JSON Schema permits annotations.
        assert (
            not validator("rule-card.schema.json", ROOT).is_valid(card)
            or analyse(card, ROOT)["errors"]
        )
    for schema in ("vector-case.schema.json", "vector-expected.schema.json"):
        assert not validator(schema, ROOT).is_valid({"policyId": "oba-vpacc-6964-corrected-60s-v1"})


def test_analysis_checks_procedural_local_dimensions_and_registered_role_scope():
    card = read(CARDS[0])
    card["math"]["symbols"][0]["unit"] = "Pa"
    assert any("operand" in error for error in analyse(card, ROOT)["errors"])
    card = read(CARDS[0])
    card["roles"]["required"][0]["quantityKind"] = "pressure"
    assert any("quantity/unit" in error for error in analyse(card, ROOT)["errors"])


def test_literal_projection_custody_and_missing_kind_map():
    projection = read(ROOT / "docs/evidence/c5-metadata-admission/fixture-projection.json")
    assert len(projection["cases"]) == 72
    assert len(VECTORS) == 73 and len(CONTROLS) == 115
    assert {case["target"] + "/case.json" for case in projection["cases"]} == {
        path.relative_to(ROOT).as_posix()
        for path in VECTORS
        if path.parent.name != "open-reset-nonzero-mean-discriminator"
    }
    for case in projection["cases"]:
        source = FROZEN / case["source"]
        assert hashlib.sha256(source.read_bytes()).hexdigest() == case["sourceSha256"]
        frozen = read(source)
        expected = read(ROOT / case["target"] / "expected.json")
        if "expectedAdmission" in frozen:
            assert expected["error"]["code"] == frozen["expectedAdmission"]["reason"]
        else:
            original = frozen.get("expected", frozen.get("expectedRle"))
            assert expected["summary"] == original["summary"]
        assert (
            "missing_data→missing" == case["kindMap"] if frozen["kind"] == "missing_data" else True
        )


@pytest.mark.parametrize("path", CARDS)
def test_batch_only_python_route_refuses_before_frame_and_parameters(path):
    from open_building_analytics import run

    with pytest.raises(ValueError, match="batch_only"):
        run(read(path)["id"], pd.DataFrame({"bad": ["text"]}), {"bad": True})


@pytest.mark.parametrize("path", CARDS)
def test_absent_sql_capability_refuses_before_rows_parameters_or_engine(path):
    from packages.sql.harness.run import evaluate

    with pytest.raises(NotImplementedError, match="not_implemented"):
        evaluate(read(path), [], {"bad": True}, engine="invalid")


def test_axon_selector_does_not_claim_draft_kernels():
    from packages.axon.runner import collect

    assert collect(ROOT, "vpacc.*") == []


def test_unavailable_channel_does_not_require_invented_target_or_calibration():
    path = ROOT / "rules/vpacc/airflow/card.yaml"
    card = read(path)
    case = read(path.parent / "vectors/sustained-fault/case.json")
    binding = case["vpaccBinding"]
    binding["structural"]["pressureIndependent"] = False
    binding["calibration"] = None
    del binding["roles"]["flowSetpoint"]
    assert not validate_binding(card, binding, ROOT)
    assert validator("vpacc-binding.schema.json", ROOT).is_valid(binding)
    assert fixture_admission(card, case, [], [], ROOT) is None


def test_reheat_reference_provenance_cannot_be_inferred():
    path = ROOT / "rules/vpacc/reheat-differential/card.yaml"
    card = read(path)
    binding = read(path.parent / "vectors/sustained-fault/case.json")["vpaccBinding"]
    del binding["temperaturePair"]
    assert any("qualified own reheat" in error for error in validate_binding(card, binding, ROOT))
    binding["temperaturePair"] = {
        "kind": "qualified-serving-AHU-approximation",
        "description": "Explicit thermal path requires a named serving AHU",
        "servingAhuId": None,
    }
    assert any("serving AHU" in error for error in validate_binding(card, binding, ROOT))


def test_exact_fixture_hardware_identity_is_not_numeric_coercion():
    path = CARDS[0]
    card = read(path)
    case = read(path.parent / "vectors/sustained-fault/case.json")
    case["vpaccBinding"]["hardwareId"] = "01"
    case["vpaccBinding"]["calibration"]["hardwareId"] = "01"
    headers = [
        "timestamp_utc",
        "equipment_id",
        *[role["name"] for role in card["roles"]["required"]],
    ]
    assert (
        fixture_admission(
            card,
            case,
            headers,
            [{"timestamp_utc": "1970-01-01T00:00:00Z", "equipment_id": "1"}],
            ROOT,
        )
        == "invalid_binding"
    )


def test_hand_lesson_is_explicitly_unavailable_and_does_not_relax_existing_lessons():
    schema = read(ROOT / "contracts/lesson.schema.json")
    import jsonschema

    check = cast(Any, jsonschema.validators.validator_for(schema))(schema)
    lesson = read(ROOT / "web/src/data/lessons/cusum.json")
    assert check.is_valid(lesson)
    changed = deepcopy(lesson)
    changed["status"] = "authored"
    assert not check.is_valid(changed)
    changed = deepcopy(lesson)
    changed["sections"][1]["figure"]["presets"][0]["raw"][2] = False
    assert not check.is_valid(changed)


def test_observational_crop_is_source_pinned_and_has_no_assessment_fields():
    from scripts.check_lbnl_fpu import validate

    assert validate(ROOT) == 240


@pytest.mark.parametrize("mutation", ["hash", "whole_archive", "extra_assessment"])
def test_observation_checker_rejects_false_integrity_or_assessment_claims(tmp_path, mutation):
    import shutil
    from scripts.check_lbnl_fpu import validate

    folder = tmp_path / "web/public/datasets/lbnl-fpu"
    shutil.copytree(ROOT / "web/public/datasets/lbnl-fpu", folder)
    (tmp_path / "scripts").mkdir()
    shutil.copyfile(ROOT / "scripts/curate_lbnl_fpu.py", tmp_path / "scripts/curate_lbnl_fpu.py")
    manifest = read(folder / "manifest.json")
    if mutation == "whole_archive":
        manifest["source"]["archiveWholeHashClaim"] = True
    elif mutation == "hash":
        manifest["files"]["raw.csv"]["sha256"] = "0" * 64
    else:
        path = folder / "observations.json"
        rows = read(path)
        rows[0]["fault"] = False
        path.write_text(json.dumps(rows))
        manifest["files"][path.name] = {
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    (folder / "manifest.json").write_text(json.dumps(manifest))
    with pytest.raises(ValueError):
        validate(tmp_path)


def test_deferred_quiz_scope_keeps_old_coverage_and_allows_new_lessons(tmp_path):
    from scripts.quiz_review import load_bank, validate_bank

    for name in ("spec", "contracts"):
        (tmp_path / name).symlink_to(ROOT / name, target_is_directory=True)
    folder = tmp_path / "web/src/data/lessons"
    folder.mkdir(parents=True)
    for path in (ROOT / "web/src/data/lessons").glob("*.json"):
        (folder / path.name).symlink_to(path)
    (folder / "future-native.json").write_text(
        json.dumps({"id": "future-native", "sections": [], "sources": []})
    )
    bank = load_bank(ROOT)
    assert len(bank["coverageLessonIds"]) == 14
    assert not validate_bank(bank, tmp_path)
    required = bank["coverageLessonIds"][0]
    bank["questions"] = [q for q in bank["questions"] if q["lessonId"] != required]
    assert f"{required}: needs at least two authored review questions" in validate_bank(
        bank, tmp_path
    )


def test_deferred_quiz_scope_cannot_remove_an_old_coverage_obligation():
    from scripts.quiz_review import load_bank, validate_bank

    bank = load_bank(ROOT)
    bank["coverageLessonIds"].pop()
    assert validate_bank(bank, ROOT)


def test_metadata_cannot_advertise_unadmitted_vpacc_path():
    card = read(CARDS[0])
    card["implementations"]["python"]["path"] = "packages/python/arbitrary.py"
    assert any("scoped native admission" in error for error in validate_vpacc(card, ROOT))


@pytest.mark.parametrize("mutation", ["short", "extra"])
def test_malformed_observation_width_is_a_metadata_refusal(mutation):
    path = CARDS[0].parent / "vectors/sustained-fault"
    card, case = read(CARDS[0]), read(path / "case.json")
    with (path / "input.csv").open() as stream:
        reader = csv.DictReader(stream)
        rows, headers = list(reader), reader.fieldnames
    if mutation == "short":
        rows[0]["timestamp_utc"] = None
    else:
        rows[0][None] = ["extra"]
    assert fixture_admission(card, case, headers, rows, ROOT) == "invalid_configuration"


def test_every_condition_input_calibration_and_literal_series_has_exact_custody():
    from scripts.vpacc_projection import validate_projection

    assert not validate_projection(ROOT)


@pytest.mark.parametrize("mutation", ["expected", "calibration", "input"])
def test_projection_rejects_changed_hand_series_or_observations(tmp_path, mutation):
    import shutil
    from scripts.vpacc_projection import validate_projection

    shutil.copytree(ROOT / "rules/vpacc", tmp_path / "rules/vpacc")
    base = tmp_path / "docs/evidence/c5-metadata-admission"
    base.mkdir(parents=True)
    (base / "frozen-candidates").symlink_to(FROZEN, target_is_directory=True)
    shutil.copyfile(
        ROOT / "docs/evidence/c5-metadata-admission/fixture-projection.json",
        base / "fixture-projection.json",
    )
    target = tmp_path / "rules/vpacc/airflow/vectors/sustained-fault"
    if mutation == "expected":
        value = read(target / "expected.json")
        value["diagnostics"]["upperCusum"][-1] = 999
        (target / "expected.json").write_text(json.dumps(value))
    elif mutation == "calibration":
        value = read(target / "case.json")
        value["vpaccBinding"]["calibration"]["mu"] = 1
        (target / "case.json").write_text(json.dumps(value))
    else:
        path = target / "input.csv"
        path.write_text(path.read_text().replace(",6,1,true", ",7,1,true", 1))
    assert validate_projection(tmp_path)
