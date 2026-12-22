"""Exercise the cards CI command against an isolated, independently mutated corpus."""

import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from scripts.validate_cards import validate

ROOT = Path(__file__).resolve().parents[2]
KINDS = ("healthy", "fault", "boundary", "missing", "gap", "gate_off", "irregular")


@pytest.fixture
def corpus(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "spec", tmp_path / "spec")
    relative = Path("rules/g36.mzvav/fc01")
    shutil.copytree(ROOT / relative, tmp_path / relative)
    cards, errors = validate(tmp_path)
    assert len(cards) == 1
    assert errors == [], errors
    return tmp_path


def card_command(corpus: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts/validate_cards.py"), "--root", str(corpus)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_intact_card_passes_actual_ci_validator(corpus: Path) -> None:
    result = card_command(corpus)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "1 cards and all vector fixtures valid" in result.stdout


def test_card_without_vectors_fails_actual_ci_validator(corpus: Path) -> None:
    shutil.rmtree(corpus / "rules/g36.mzvav/fc01/vectors")
    result = card_command(corpus)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "missing vector kinds" in result.stdout
    for kind in KINDS:
        assert repr(kind) in result.stdout
    assert "workedExample does not resolve" in result.stdout


@pytest.mark.parametrize("kind", KINDS)
def test_missing_one_minimum_vector_kind_fails(corpus: Path, kind: str) -> None:
    removed = 0
    for case in (corpus / "rules/g36.mzvav/fc01/vectors").glob("*/case.json"):
        if json.loads(case.read_text())["kind"] == kind:
            shutil.rmtree(case.parent)
            removed += 1
    assert removed > 0
    result = card_command(corpus)
    assert result.returncode == 1, result.stdout + result.stderr
    assert f"missing vector kinds ['{kind}']" in result.stdout


def test_scoped_validation_checks_only_the_changed_rules_vectors(corpus: Path) -> None:
    sibling = corpus / "rules/g36.mzvav/fc02"
    shutil.copytree(ROOT / "rules/g36.mzvav/fc02", sibling)
    shutil.rmtree(sibling / "vectors")
    checked, errors = validate(corpus, selected_rules={"g36.mzvav.fc01"})
    assert [p.parent.name for p in checked] == ["fc01"]
    assert errors == []
    _, full_errors = validate(corpus)
    assert any("fc02" in error and "missing vector kinds" in error for error in full_errors)
    shutil.rmtree(corpus / "rules/g36.mzvav/fc01/vectors")
    _, selected_errors = validate(corpus, selected_rules={"g36.mzvav.fc01"})
    assert any("fc01" in error and "missing vector kinds" in error for error in selected_errors)
