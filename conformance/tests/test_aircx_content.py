"""C6 literal teaching assets remain exact beside separate native completed-window APIs."""

import json
from pathlib import Path
from typing import Any, cast

from scripts.aircx_presentation import presentation
from scripts.aircx_projection import custody_errors
from scripts.build_content import build

ROOT = Path(__file__).resolve().parents[2]


def test_all_c6_payloads_are_readonly_with_exact_downloads():
    files, public = build()
    cards = list((ROOT / "rules/aircx").rglob("card.yaml"))
    assert len(cards) == 17
    cases = 0
    corrections = []
    annotations = 0
    for path in cards:
        card = json.loads(path.read_text())
        payload = json.loads(files[f"rule-{card['id']}.json"])
        assert payload["vectors"] == []
        assert payload["aircxPresentation"]["policyId"] == card["pipeline"]["aircx"]["policyId"]
        for language, entry in card["implementations"].items():
            if language in {"python", "rust", "r", "sql"}:
                assert entry["status"] == "implemented" and entry["path"]
                if language == "r":
                    assert entry["path"] == "packages/r/R/aircx-api.R"
                elif language == "sql":
                    assert entry["path"] == f"packages/sql/aircx/rules/{path.parent.name}.sql"
            else:
                assert entry["status"] == "not_implemented" and entry["path"] is None
        assert not custody_errors(path, ROOT)
        for item in payload["aircxVectors"]:
            cases += 1
            if "inputCorrection" in item:
                corrections.append(item["case"]["id"])
            annotations += "editorialAnnotation" in item
            folder = path.parent / "vectors" / item["case"]["id"]
            for name in ("case.json", "expected.json"):
                assert (
                    public[f"{card['id']}/{item['case']['id']}/{name}"]
                    == (folder / name).read_bytes()
                )
            assert f"{card['id']}/{item['case']['id']}/input.csv" not in public
            assert item["case"] == json.loads((folder / "case.json").read_text())
            assert item["expected"] == json.loads((folder / "expected.json").read_text())
    assert cases == 454
    assert corrections == ["sensor-both-fail-gap-other-test-repair"]
    assert annotations == 25


def test_annotation_is_separate_from_original_case():
    path = ROOT / "rules/aircx/air.low-duct-pressure/card.yaml"
    _, vectors = presentation(ROOT, path)
    annotated = [item for item in vectors if "editorialAnnotation" in item]
    assert annotated
    for item in annotated:
        note = item["editorialAnnotation"]
        assert item["case"]["basis"]["derivation"] == note["originalDerivation"]
        assert note["annotatedDerivation"] != note["originalDerivation"]


def test_available_c6_refuses_canonical_projection_before_any_frame_admission():
    from open_building_analytics import run
    import pytest

    paths = list((ROOT / "rules/aircx").rglob("card.yaml"))
    assert len(paths) == 17
    for path in paths:
        identifier = json.loads(path.read_text())["id"]
        with pytest.raises(ValueError, match="batch_only: use evaluate_aircx"):
            run(identifier, cast(Any, object()), {"unknown/parameter": object()})


def test_c6_lesson_branch_preserves_both_old_branches():
    before = json.loads(
        (
            ROOT / "docs/evidence/aircx-current-adoption/_generated/base-lesson.schema.json"
        ).read_text()
    )
    after = json.loads((ROOT / "contracts/lesson.schema.json").read_text())
    assert after["oneOf"][: len(before["oneOf"])] == before["oneOf"]
    additions = after["oneOf"][len(before["oneOf"]) :]
    assert len(additions) == 3
    pre_native, completed, commissioned = additions
    assert pre_native["properties"]["id"] == {"const": "aircx-completed-windows"}
    assert pre_native["properties"]["status"] == {"const": "pre-native"}
    assert "demo" not in pre_native["properties"]["sections"]["items"]["properties"]
    assert completed["properties"]["id"] == {"const": "aircx-completed-windows"}
    assert "demo" not in completed["properties"]["sections"]["items"]["properties"]
    assert completed["properties"]["status"] == {"const": "native-completed-window"}
    assert commissioned["properties"]["id"] == {"const": "cusum"}
    assert commissioned["properties"]["status"] == {"const": "native-commissioned-batch"}
    assert commissioned["properties"]["sections"] == {"$ref": "#/oneOf/1/properties/sections"}
    prior_native = json.loads(
        (
            ROOT
            / "docs/evidence/vpacc-native-admission/_generated/pre-admission/lesson.schema.json"
        ).read_text()
    )
    assert after["oneOf"][:-1] == prior_native["oneOf"]


def test_missing_or_stale_timing_figure_is_rejected(tmp_path):
    from shutil import copytree
    from scripts.aircx_metadata import validate_aircx

    original = ROOT / "rules/aircx/hw.high-loop-pressure"
    copied = tmp_path / "copied-condition"
    copytree(original, copied)
    path = copied / "card.yaml"
    assert validate_aircx(path, ROOT) == []
    figure = copied / "figures/timing.json"
    figure.unlink()
    assert any("missing/malformed timing" in issue for issue in validate_aircx(path, ROOT))
    stale = json.loads((original / "figures/timing.json").read_text())
    stale["records"][0]["emittedAtMicros"] = "1"
    figure.write_text(json.dumps(stale))
    assert any("timing figure differs" in issue for issue in validate_aircx(path, ROOT))


def test_literal_byte_mutation_does_not_pass_custody(tmp_path):
    from shutil import copytree

    copied = tmp_path / "condition"
    copytree(ROOT / "rules/aircx/hw.high-loop-pressure", copied)
    path = next(copied.glob("vectors/*/expected.json"))
    path.write_bytes(path.read_bytes() + b"\n")
    assert any(
        "differs from frozen literal bytes" in issue
        for issue in custody_errors(copied / "card.yaml", ROOT)
    )


def test_prior_card_role_and_source_content_survives_scoped_vpacc_admission():
    import hashlib

    baseline = ROOT / "docs/evidence/aircx-current-adoption/_generated"
    old_roles = json.loads((baseline / "base-roles.json").read_text())
    from conformance.tests.reset_trim_admission_support import (
        historical_roles,
        historical_sources,
        prove_admission,
    )

    prove_admission(ROOT)
    current = historical_roles(json.loads((ROOT / "spec/roles/oba-roles.json").read_text()))
    by_name = {item["name"]: item for item in current["roles"]}
    assert len(old_roles["roles"]) == 56 and len(by_name) == 78
    assert all(by_name[item["name"]] == item for item in old_roles["roles"])
    old_sources = json.loads((baseline / "base-sources.json").read_text())
    by_id = {
        item["id"]: item
        for item in historical_sources(json.loads((ROOT / "spec/sources.json").read_text()))[
            "sources"
        ]
    }
    assert all(by_id[item["id"]] == item for item in old_sources["sources"])
    records = json.loads(
        (ROOT / "docs/evidence/aircx-final-admission/prior87-current-base.json").read_text()
    )["files"]
    cards = [item for item in records if item["path"].endswith("/card.yaml")]
    assert len(cards) == 87
    for item in cards:
        from conformance.tests.vpacc_admission_support import historical_bytes

        assert (
            hashlib.sha256(historical_bytes(ROOT, ROOT / item["path"])).hexdigest()
            == item["sha256"]
        )
