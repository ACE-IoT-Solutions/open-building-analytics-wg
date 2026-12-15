"""Economizer metadata, immutable expectations and absence of capability promotion."""

import copy
import hashlib
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.economizer_metadata import EVIDENCE, PROFILE, validate_economizer  # noqa: E402
from scripts.validate_cards import validator  # noqa: E402

CARDS = sorted(ROOT.glob("rules/openfdd/econ-*/card.yaml"))


@pytest.mark.parametrize("path", CARDS, ids=lambda p: p.parent.name)
def test_fixed_metadata_and_custody(path):
    card = json.loads(path.read_text())
    assert not list(validator("rule-card.schema.json").iter_errors(card))
    assert not validate_economizer(path, ROOT)
    assert all(
        c["path"] is None and c["status"] == "not_implemented"
        for c in card["implementations"].values()
    )


@pytest.mark.parametrize("field", ["profileId", "sourceId", "pollSecondsParameter"])
def test_foreign_pipeline_identity_is_rejected(field):
    card = json.loads(CARDS[0].read_text())
    card["pipeline"]["economizerScreening"][field] = "foreign-profile"
    assert list(validator("rule-card.schema.json").iter_errors(card))


@pytest.mark.parametrize("language", ["python", "rust", "sql", "r", "axon", "cdl"])
def test_metadata_schema_cannot_promote_capability(language):
    card = json.loads(CARDS[0].read_text())
    card["implementations"][language].update(path="unreviewed.py", status="implemented")
    assert list(validator("rule-card.schema.json").iter_errors(card))


def test_355_preserved_expected_files_and_unique_identities():
    packet = json.loads((ROOT / EVIDENCE / "input-custody.json").read_text())
    cases = packet["cases"]
    assert len(cases) == len({c["identity"] for c in cases}) == 355
    assert len({c["adoptedVector"] for c in cases}) == 355
    assert packet["profileId"] == PROFILE
    assert sum(c["identity"].startswith("original330/") for c in cases) == 330
    assert sum(c["identity"].startswith("supplement24/") for c in cases) == 24
    for case in cases:
        expected = ROOT / case["adoptedVector"] / "expected.json"
        if "inputSha256" in case["authority"]:
            assert (
                hashlib.sha256((expected.parent / "input.csv").read_bytes()).hexdigest()
                == (case["authority"]["inputSha256"])
            )
        assert (
            hashlib.sha256(expected.read_bytes()).hexdigest() == case["authority"]["expectedSha256"]
        )


def test_error_is_whole_batch_not_partial_success():
    schema = validator("economizer-expected.schema.json")
    error = {"error": {"code": "source_execution_error", "sqlstate": "22003"}}
    assert not list(schema.iter_errors(error))
    partial = copy.deepcopy(error)
    partial["raw"] = []
    assert list(schema.iter_errors(partial))


def test_prior_104_cards_and_all_vectors_remain_exact():
    baseline = json.loads((ROOT / EVIDENCE / "prior104-science.json").read_text())
    assert len(baseline["cards"]) == 104
    assert baseline["vectorFiles"] == sum(row["vectorFiles"] for row in baseline["cards"]) == 8541
    assert sum(row["vectors"] for row in baseline["cards"]) == 2924
    for row in baseline["cards"]:
        card = ROOT / row["card"]
        paths = [card, *sorted((card.parent / "vectors").rglob("*"))]
        digest = hashlib.sha256()
        for path in paths:
            if path.is_file():
                digest.update(
                    path.relative_to(ROOT).as_posix().encode() + b"\0" + path.read_bytes() + b"\0"
                )
        assert digest.hexdigest() == row["sha256"]


def test_18_read_only_original_diagrams_are_renderable():
    from scripts.unitary_figures import diagram

    figures = [p for card in CARDS for p in card.parent.glob("figures/*.mmd")]
    assert len(figures) == 18
    for figure in figures:
        graph = diagram(figure.read_text())
        assert graph["nodes"] and graph["edges"]
