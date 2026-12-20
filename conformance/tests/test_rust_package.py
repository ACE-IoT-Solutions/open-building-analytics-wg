"""Standalone metadata bundles must remain byte-exact with authoritative sources."""

import json
from pathlib import Path
import shutil

import pytest

from conformance.provenance import corpus_digest
from scripts.sync_rust_package import CRATE, EXTRA, expected, synchronize


def fixture_root(root: Path) -> Path:
    card = root / "rules/test/one/card.yaml"
    card.parent.mkdir(parents=True)
    card.write_text('{"id":"test.one"}\n')
    for name in EXTRA:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"source {name}\n")
    source = Path(__file__).resolve().parents[2]
    resources = set()
    for module in ["minimum_oa", "chilled_water", "condenser_water"]:
        native = CRATE / "src" / module / "source/_generated"
        shutil.copytree(source / native, root / native)
        contract = json.loads((source / native / "contract.json").read_bytes())
        index = json.loads((source / native / "authority-index.json").read_bytes())
        resources.update(ref["path"] for ref in index["files"])
        resources.update(contract["mutableQualificationFiles"])
    for name in resources:
        destination = root / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / name, destination)
    synchronize(root, check=False)
    return root


def test_rust_package_authoritative_inventory() -> None:
    root = Path(__file__).resolve().parents[2]
    assert synchronize(root, check=True) == []
    paths = expected(root)
    assert sum(path.endswith("/card.yaml") for path in paths) == len(
        list((root / "rules").glob("*/*/card.yaml"))
    )


@pytest.mark.parametrize("change", ["card", "registry", "missing", "extra", "new-authoritative"])
def test_rust_package_detects_drift(tmp_path: Path, change: str) -> None:
    root = fixture_root(tmp_path)
    card = root / CRATE / "bundle/rules/test/one/card.yaml"
    if change == "card":
        card.write_text('{"id":"test.changed"}\n')
    elif change == "registry":
        (root / CRATE / "bundle/spec/apar/registry.json").write_text("{}\n")
    elif change == "missing":
        card.unlink()
    elif change == "extra":
        card.with_name("unlisted.json").write_text("{}\n")
    else:
        source = root / "rules/test/two/card.yaml"
        source.parent.mkdir()
        source.write_text('{"id":"test.two"}\n')
    assert synchronize(root, check=True)
    synchronize(root, check=False)
    assert synchronize(root, check=True) == []


def test_rust_provenance_includes_bundle_inputs(tmp_path: Path) -> None:
    root = fixture_root(tmp_path)
    before = corpus_digest(root, "rust")
    (root / CRATE / "bundle/spec/apar/registry.json").write_text("changed registry")
    assert corpus_digest(root, "rust") != before
