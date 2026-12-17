"""Public metadata/laziness mechanics; positive scientific qualification is separate."""

import json
from pathlib import Path
import shutil

import pytest

from packages.axon import apar
from packages.axon.harness import apar_api
from packages.axon.harness.apar_policy import NOTES
from scripts import apar_axon_custody as custody

ROOT = Path(__file__).resolve().parents[3]


def facade_source(root):
    target = root / "packages/axon/apar.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "packages/axon/apar.py", target)


class Poison:
    def __str__(self):
        raise AssertionError("payload/path touched")

    def __getitem__(self, key):
        raise AssertionError("payload touched")


@pytest.mark.parametrize(
    "selector", ["apar.r1", "apar.r001", "apar.r+1", "apar.r29", True, 1, None, []]
)
def test_unknown_selectors_precede_all_payload_kinds(selector):
    with pytest.raises(apar_api.APARError) as caught:
        apar.evaluate(selector, Poison(), apar_binding=Poison())
    assert caught.value.code == "not_implemented"


@pytest.mark.parametrize("index", range(1, 29))
def test_preserved_physical_nim_metadata_precedes_all_file_access(tmp_path, monkeypatch, index):
    facade_source(tmp_path)
    relative = f"rules/apar/r{index:02}/card.yaml"
    target = tmp_path / relative
    target.parent.mkdir(parents=True)
    shutil.copy2(ROOT / custody.PLAN / "root-preimages" / relative, target)
    monkeypatch.setattr(apar, "ROOT", tmp_path)
    with pytest.raises(apar_api.APARError) as caught:
        apar.evaluate_csv(f"apar.r{index:02}", Poison(), Poison(), Poison())
    assert caught.value.code == "not_implemented"


def test_metadata_policy_matches_exact_custody_notes():
    assert NOTES == custody.NOTES


@pytest.mark.parametrize("streaming", [True, 0, None, "false", []])
def test_available_metadata_requires_literal_false_before_native_or_csv(
    tmp_path, monkeypatch, streaming
):
    # Metadata lab only: no compiled artifact and zero scientific/API-positive credit.
    facade_source(tmp_path)
    relative = "rules/apar/r01/card.yaml"
    target = tmp_path / relative
    target.parent.mkdir(parents=True)
    shutil.copy2(ROOT / custody.PLAN / "proposed-production-postimages" / relative, target)
    native = tmp_path / custody.PATH
    native.parent.mkdir(parents=True)
    shutil.copy2(ROOT / custody.PATH, native)
    monkeypatch.setattr(apar, "ROOT", tmp_path)
    with pytest.raises(apar_api.APARError) as caught:
        apar.evaluate_csv("apar.r01", Poison(), Poison(), Poison(), streaming=streaming)
    assert caught.value.code == "unsupported_streaming"


def test_bad_review_notes_fail_before_payload(tmp_path, monkeypatch):
    facade_source(tmp_path)
    relative = "rules/apar/r01/card.yaml"
    card = json.loads(
        (ROOT / custody.PLAN / "proposed-production-postimages" / relative).read_bytes()
    )
    card["implementations"]["axon"]["notes"] = "unsupported qualification claim"
    target = tmp_path / relative
    target.parent.mkdir(parents=True)
    target.write_text(json.dumps(card))
    native = tmp_path / custody.PATH
    native.parent.mkdir(parents=True)
    shutil.copy2(ROOT / custody.PATH, native)
    monkeypatch.setattr(apar, "ROOT", tmp_path)
    with pytest.raises(apar_api.APARError) as caught:
        apar.evaluate("apar.r01", Poison(), apar_binding=Poison())
    assert caught.value.code == "invalid_configuration"


def test_changed_facade_cannot_borrow_current_source_identity(tmp_path, monkeypatch):
    facade_source(tmp_path)
    path = tmp_path / "packages/axon/apar.py"
    path.write_text(path.read_text() + "\n# altered executing facade\n")
    monkeypatch.setattr(apar, "ROOT", tmp_path)
    with pytest.raises(apar_api.APARError) as caught:
        apar.evaluate("apar.r01", Poison(), apar_binding=Poison())
    assert caught.value.code == "invalid_runtime"
