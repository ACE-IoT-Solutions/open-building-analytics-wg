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


def test_annotation_is_separate_from_original_case():
    path = ROOT / "rules/aircx/air.low-duct-pressure/card.yaml"
    _, vectors = presentation(ROOT, path)
    annotated = [item for item in vectors if "editorialAnnotation" in item]
    assert annotated
    for item in annotated:
        note = item["editorialAnnotation"]
        assert item["case"]["basis"]["derivation"] == note["originalDerivation"]
        assert note["annotatedDerivation"] != note["originalDerivation"]
