"""C6 read-only assets retain literal cases and have no CSV/native projection."""

import json
from pathlib import Path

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
        assert all(
            x["status"] == "not_implemented" and x["path"] is None
            for x in card["implementations"].values()
        )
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


def test_new_metadata_is_refused_before_any_python_frame_admission():
    from open_building_analytics import run
    import pytest

    paths = list((ROOT / "rules/aircx").rglob("card.yaml"))
    assert len(paths) == 17
    for path in paths:
        identifier = json.loads(path.read_text())["id"]
        with pytest.raises(NotImplementedError, match="not_implemented"):
            run(identifier, object(), {"unknown/parameter": object()})


def test_c6_lesson_branch_preserves_both_old_branches():
    import subprocess

    before = json.loads(
        subprocess.check_output(["git", "show", "45518d34:contracts/lesson.schema.json"])
    )
    after = json.loads((ROOT / "contracts/lesson.schema.json").read_text())
    assert after["oneOf"][:-1] == before["oneOf"]
    assert after["oneOf"][-1]["properties"]["id"] == {"const": "aircx-completed-windows"}
    assert "demo" not in after["oneOf"][-1]["properties"]["sections"]["items"]["properties"]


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


def test_prior_card_role_and_source_content_survives_current_merge():
    import subprocess

    old_roles = json.loads(
        subprocess.check_output(
            ["git", "show", "1d9cfa3fe51170f227b56858a1a9a37b0a730d4c:spec/roles/oba-roles.json"]
        )
    )
    current = json.loads((ROOT / "spec/roles/oba-roles.json").read_text())
    by_name = {item["name"]: item for item in current["roles"]}
    assert len(old_roles["roles"]) == 56 and len(by_name) == 74
    assert all(by_name[item["name"]] == item for item in old_roles["roles"])
    old_sources = json.loads(
        subprocess.check_output(
            ["git", "show", "1d9cfa3fe51170f227b56858a1a9a37b0a730d4c:spec/sources.json"]
        )
    )
    current_sources = json.loads((ROOT / "spec/sources.json").read_text())
    by_id = {item["id"]: item for item in current_sources["sources"]}
    assert all(by_id[item["id"]] == item for item in old_sources["sources"])
    old_paths = (
        subprocess.check_output(
            [
                "git",
                "ls-tree",
                "-r",
                "--name-only",
                "1d9cfa3fe51170f227b56858a1a9a37b0a730d4c",
                "rules",
            ]
        )
        .decode()
        .splitlines()
    )
    cards = [path for path in old_paths if path.endswith("/card.yaml")]
    assert len(cards) == 87
    for path in cards:
        assert (ROOT / path).read_bytes() == subprocess.check_output(
            ["git", "show", f"1d9cfa3fe51170f227b56858a1a9a37b0a730d4c:{path}"]
        )
