"""R17 exact metadata and semantic capability gates; no R evaluation."""

import json
from pathlib import Path
import shutil

import pytest

from conformance.tests.aircx_r_admission_support import R_PATH, preceding_card_bytes
from scripts.aircx_metadata import validate_aircx

ROOT = Path(__file__).resolve().parents[2]
CARDS = sorted((ROOT / "rules/aircx").glob("*/card.yaml"))


def changed_card(tmp_path, language, status, path):
    folder = tmp_path / "card"
    shutil.copytree(CARDS[0].parent, folder)
    target = folder / "card.yaml"
    card = json.loads(target.read_bytes())
    card["implementations"][language].update(status=status, path=path)
    target.write_text(json.dumps(card))
    return target


def test_all_seventeen_cards_have_only_reviewed_r_value_delta():
    assert len(CARDS) == 17
    for path in CARDS:
        before = json.loads(preceding_card_bytes(ROOT, path))
        assert before["implementations"]["r"]["status"] == "not_implemented"
        assert before["implementations"]["r"]["path"] is None


@pytest.mark.parametrize("status", ["implemented", "verified"])
def test_semantic_guard_accepts_exact_r_native_path(tmp_path, status):
    path = changed_card(tmp_path, "r", status, R_PATH)
    assert not validate_aircx(path, ROOT)


@pytest.mark.parametrize("status", ["implemented", "verified"])
def test_semantic_guard_refuses_wrong_r_native_path(tmp_path, status):
    path = changed_card(tmp_path, "r", status, R_PATH + ".foreign")
    assert "C6 native path is not admitted for r" in validate_aircx(path, ROOT)


@pytest.mark.parametrize("language", ["sql", "axon", "cdl"])
def test_other_unimplemented_languages_stay_closed(tmp_path, language):
    path = changed_card(tmp_path, language, "implemented", R_PATH)
    assert f"C6 native path is not admitted for {language}" in validate_aircx(
        path, ROOT
    )


def test_semantic_guard_refuses_nim_nonnull_r_path(tmp_path):
    path = changed_card(tmp_path, "r", "not_implemented", R_PATH)
    assert "C6 unavailable capability is invalid for r" in validate_aircx(path, ROOT)
