"""Data-only controls on isolated owned metadata; no SDK or numerical execution."""

import builtins
import json
from pathlib import Path
import shutil
import pytest

ROOT = Path(__file__).resolve().parents[2]
RULE = "rules/openfdd/vav-2/"
SPEC = "spec/terminal-setback/v1/"
MODULE = "packages/python/src/open_building_analytics/terminal_setback/"


@pytest.fixture
def metadata(tmp_path, monkeypatch):
    original = builtins.__import__
    attempts = []

    def veto(name, *args, **kwargs):
        if name.split(".")[0] in {"open_building_analytics", "open_fdd", "numpy", "pandas"}:
            attempts.append(name)
            raise AssertionError("Scientific/SDK import in metadata control")
        return original(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", veto)
    for relative in [RULE, SPEC]:
        shutil.copytree(ROOT / relative, tmp_path / relative)
    paths = [
        "spec/roles/oba-roles.json",
        "spec/sources.json",
        "spec/evaluation-profiles/registry.json",
        "spec/evaluation-profiles/_generated/terminal-setback-v1.json",
        MODULE + "_compiled.py",
        MODULE + "source/_generated/contract.json",
    ]
    contract = json.loads((ROOT / paths[-1]).read_bytes())
    paths += [MODULE + ref["path"] for ref in contract["moduleFiles"]]
    for relative in paths:
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    yield tmp_path
    assert attempts == []


def card(root):
    return root / RULE / "card.yaml"


def change(path, function):
    value = json.loads(path.read_bytes())
    function(value)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def test_owned_data_and_exact_downloads_without_sdk(metadata):
    from scripts.terminal_setback.validate import validate_card
    from scripts.terminal_setback.presentation import presentation
    from scripts.terminal_setback.data import records, raw

    assert validate_card(card(metadata), metadata) == []
    public = {}
    view = presentation(metadata, card(metadata), public)
    assert len(view["examples"]) == 15
    assert sum(row["minimum"] for row in view["examples"]) == 7
    for row, example in zip(records(metadata), view["examples"]):
        for ref, link in zip(row["files"].values(), example["files"]):
            assert public[link["url"].removeprefix("./vectors/")] == raw(metadata, ref["path"])
    assert {r["name"] for r in view["sourceFiles"] if r["preview"] is not None} == {
        "runner.py",
        "clock.py",
    }
    assert view["globalAvailability"] == "not_implemented"


@pytest.mark.parametrize("kind", ["bool", "float-kind", "signed-zero", "order"])
def test_request_hash_tamper_rejects(metadata, kind):
    from scripts.terminal_setback.validate import validate_card

    path = metadata / RULE / "vectors/fault/request.json"

    def mutate(value):
        if kind == "bool":
            value["context"]["applyQuality"] = 1
        elif kind == "float-kind":
            value["pollSeconds"] = 120
        elif kind == "signed-zero":
            value["columns"]["occupancy_status"][0] = -0.0
        else:
            value["context"] = dict(reversed(list(value["context"].items())))

    change(path, mutate)
    assert validate_card(card(metadata), metadata)


@pytest.mark.parametrize("kind", ["unit", "default", "bound", "global", "profile"])
def test_independent_metadata_contract_seams(metadata, kind):
    from scripts.terminal_setback.validate import validate_card

    def mutate(value):
        if kind == "unit":
            value["roles"]["required"][0]["unit"] = "K"
        elif kind == "default":
            value["parameters"][1]["default"] = 300.0
        elif kind == "bound":
            value["parameters"][0]["min"] = 0.0
        elif kind == "global":
            value["implementations"]["python"]["status"] = "implemented"
        else:
            value["pipeline"]["terminalSetback"]["profileId"] = "foreign"

    change(card(metadata), mutate)
    assert validate_card(card(metadata), metadata)


def test_extra_case_file_rejects(metadata):
    from scripts.terminal_setback.validate import validate_card

    (metadata / RULE / "vectors/fault/extra.json").write_text("{}")
    assert validate_card(card(metadata), metadata)


def test_same_byte_owned_alias_rejects(metadata):
    from scripts.terminal_setback.validate import validate_card

    target = metadata / RULE / "vectors/fault/request.json"
    saved = metadata / "same-request.json"
    target.rename(saved)
    target.symlink_to(saved)
    assert validate_card(card(metadata), metadata)


def test_native_source_download_drift_rejects(metadata):
    from scripts.terminal_setback.presentation import presentation

    target = metadata / MODULE / "clock.py"
    target.write_bytes(target.read_bytes() + b"\n# source drift\n")
    with pytest.raises(ValueError, match="digest"):
        presentation(metadata, card(metadata), {})


def test_conflicting_download_rejects(metadata):
    from scripts.terminal_setback.presentation import presentation

    public = {
        "openfdd.vav-2/source/vav2-numeric-default-quality-true-fault-900/request.json": b"wrong"
    }
    with pytest.raises(ValueError, match="Conflicting"):
        presentation(metadata, card(metadata), public)
