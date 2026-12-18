"""OCL cross-links retain their pinned identities without borrowing verification claims."""

import json
from pathlib import Path
import shutil

import pytest

from scripts.crosswalk_data import resolve_crosswalk
from scripts.ocl_crosswalk import load_references, resolve_references

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = Path("docs/evidence/ocl-crosswalk-20261218/_generated")


@pytest.fixture
def context(tmp_path: Path) -> Path:
    for relative in [
        Path("rules/ocl-crosswalk.yaml"),
        EVIDENCE / "source-pins.json",
        EVIDENCE / "upstream/registry.json",
    ]:
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    return tmp_path


def test_fifteen_reviewed_g36_fault_codes_use_pinned_links(context: Path) -> None:
    refs = load_references(context)
    assert set(refs) == {f"AHU-{i:04}" for i in range(1, 16)}
    registry = json.loads((context / EVIDENCE / "upstream/registry.json").read_text())
    by_id = {r["id"]: r for r in registry["bundles"]}
    for i in range(1, 16):
        ref = refs[f"AHU-{i:04}"]
        assert ref["cardId"] == f"g36.mzvav.fc{i:02}"
        assert by_id[ref["id"]]["g36"] == f"§5.16.14 FC#{i}"
        assert f"/blob/{ref['commit']}/faults/ahu/{ref['id']}/card.md" in ref["url"]
        assert ref["relationship"] == "related-physical-idea"
        assert ref["differences"]
        assert "status" not in ref and "verified" not in ref


@pytest.mark.parametrize(
    "mutation", ["registry", "commit", "routine", "duplicate", "differences", "difference-string"]
)
def test_unpinned_or_unreviewed_references_fail(context: Path, mutation: str) -> None:
    path = context / "rules/ocl-crosswalk.yaml"
    authored = json.loads(path.read_text())
    if mutation == "registry":
        registry = context / EVIDENCE / "upstream/registry.json"
        registry.write_bytes(registry.read_bytes() + b"\n")
    elif mutation == "commit":
        authored["commit"] = "0" * 40
    elif mutation == "routine":
        authored["references"][0]["code"] = "G36-05-03-ZONE-STATE"
    elif mutation == "duplicate":
        authored["references"].append(authored["references"][0])
    elif mutation == "differences":
        authored["references"][0]["differences"] = []
    else:
        authored["references"][0]["differences"] = "unreviewed"
    path.write_text(json.dumps(authored))
    with pytest.raises(ValueError):
        load_references(context)


@pytest.mark.parametrize(
    "codes",
    [["AHU-0001", "AHU-0001"], ["AHU-0002"], ["unknown"], "AHU-0001", [1], "", {}, False, 0],
)
def test_idea_cannot_claim_an_unreviewed_association(context: Path, codes: object) -> None:
    with pytest.raises(ValueError):
        resolve_references(
            {"cards": ["g36.mzvav.fc01"], "openControlLibrary": codes}, load_references(context)
        )


def test_catalog_resolution_preserves_authored_crosswalk() -> None:
    path = ROOT / "rules/crosswalk.yaml"
    before = path.read_bytes()
    cards = [
        {key: card[key] for key in ("id", "title", "status")}
        for p in (ROOT / "rules").glob("*/*/card.yaml")
        for card in [json.loads(p.read_text())]
    ]
    resolved = resolve_crosswalk(ROOT, cards)
    assert path.read_bytes() == before
    links = [ref for idea in resolved for ref in idea["openControlLibrary"]]
    assert {ref["id"] for ref in links} == {f"AHU-{i:04}" for i in range(1, 16)}
