"""Real package builds demonstrate data-only and metadata-only stale reuse rejection."""

from pathlib import Path

import pytest

from scripts.release.common import sha
from scripts.release.python_guard import build_reference, source_proof


def project(root: Path) -> Path:
    package = root / "packages/python"
    source = package / "src/demo"
    source.mkdir(parents=True)
    (source / "__init__.py").write_text('VALUE = "unchanged"\n')
    (source / "config.json").write_text('{"threshold": 1}\n')
    (package / "LICENSE").write_text("Original license text\n")
    (package / "README.md").write_text("Package description\n")
    (package / "pyproject.toml").write_text("""[project]
name = "demo"
version = "0.1.0"
description = "before"
readme = "README.md"
license = "MIT"
license-files = ["LICENSE"]
[build-system]
requires = ["hatchling>=1.27.0"]
build-backend = "hatchling.build"
[tool.hatch.build.targets.wheel]
packages = ["src/demo"]
""")
    card = root / "rules/example/card.yaml"
    card.parent.mkdir(parents=True)
    card.write_text('{"id": "example"}\n')
    return package


@pytest.mark.parametrize("mutation", ["runtime-json", "metadata", "license", "new-data"])
def test_actual_build_rejects_non_python_only_change(tmp_path, mutation):
    root = tmp_path / "root"
    package = project(root)
    wheel, sdist = build_reference(root, tmp_path / "baseline")
    module = package / "src/demo/__init__.py"
    card = root / "rules/example/card.yaml"
    original = sha(module), sha(card)
    if mutation == "runtime-json":
        (package / "src/demo/config.json").write_text('{"threshold": 2}\n')
    elif mutation == "metadata":
        path = package / "pyproject.toml"
        path.write_text(path.read_text().replace('description = "before"', 'description = "after"'))
    elif mutation == "license":
        (package / "LICENSE").write_text("Changed license text\n")
    else:
        (package / "src/demo/new.json").write_text('{"new": true}\n')
    assert (sha(module), sha(card)) == original
    with pytest.raises(ValueError, match="Stale wheel payload"):
        source_proof(root, wheel, sdist, tmp_path / "reference")
    assert (sha(module), sha(card)) == original


def test_current_complete_payload_and_narrative_only_change(tmp_path):
    root = tmp_path / "root"
    package = project(root)
    wheel, sdist = build_reference(root, tmp_path / "baseline")
    (package / "CHANGELOG.md").write_text("New release narrative, no execution or build inputs.\n")
    result = source_proof(root, wheel, sdist, tmp_path / "reference")
    assert "demo/config.json" in result["wheelMembers"]
    assert "pyproject.toml" in result["sdistMembers"]
    assert result["excludedSdistNarrative"] == ["CHANGELOG.md"]
