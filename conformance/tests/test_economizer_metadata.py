"""Economizer metadata, immutable expectations and controlled native capability admission."""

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
def test_fixed_metadata_and_portable_fixture_pins(path):
    card = json.loads(path.read_text())
    assert not list(validator("rule-card.schema.json").iter_errors(card))
    assert not validate_economizer(path, ROOT)
    for language, capability in card["implementations"].items():
        if language in {"python", "rust", "sql", "r"}:
            assert capability["status"] == "implemented"
            assert capability["path"] and (ROOT / capability["path"]).is_file()
            if language == "sql":
                assert capability["path"] == f"packages/sql/economizer/rules/{path.parent.name}.sql"
            elif language == "r":
                assert capability["path"] == f"packages/r/R/{path.parent.name}.R"
        else:
            assert capability["path"] is None
            assert capability["status"] == "not_implemented"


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
    error: dict = {"error": {"code": "source_execution_error", "sqlstate": "22003"}}
    assert not list(schema.iter_errors(error))
    partial = copy.deepcopy(error)
    partial["raw"] = []
    assert list(schema.iter_errors(partial))


def test_prior_104_science_survives_explicit_vpacc_representation_and_admission():
    baseline = json.loads((ROOT / EVIDENCE / "prior104-science.json").read_text())
    assert len(baseline["cards"]) == 104
    assert baseline["vectorFiles"] == sum(row["vectorFiles"] for row in baseline["cards"]) == 8541
    assert sum(row["vectors"] for row in baseline["cards"]) == 2924
    for row in baseline["cards"]:
        card = ROOT / row["card"]
        paths = [card, *sorted((card.parent / "vectors").rglob("*"))]
        digest = hashlib.sha256()
        from conformance.tests.vpacc_admission_support import historical_bytes, prior_science_paths

        for path in prior_science_paths(ROOT, paths):
            if path.is_file():
                digest.update(
                    path.relative_to(ROOT).as_posix().encode()
                    + b"\0"
                    + historical_bytes(ROOT, path)
                    + b"\0"
                )
        assert digest.hexdigest() == row["sha256"]


def test_18_read_only_original_diagrams_are_renderable():
    from scripts.unitary_figures import diagram

    figures = [p for card in CARDS for p in card.parent.glob("figures/*.mmd")]
    assert len(figures) == 18
    for figure in figures:
        graph = diagram(figure.read_text())
        assert graph["nodes"] and graph["edges"]


def test_gap_wording_overlay_preserves_the_reviewed_registry_science():
    overlay = ROOT / EVIDENCE / "gap-wording-overlay"
    ledger = json.loads((overlay / "field-overlay.json").read_text())
    before_path = overlay / "_generated/registry-before.json"
    after_path = ROOT / f"spec/profiles/{PROFILE}/registry.json"
    assert hashlib.sha256(before_path.read_bytes()).hexdigest() == ledger["registryBeforeSha256"]
    assert hashlib.sha256(after_path.read_bytes()).hexdigest() == ledger["registryAfterSha256"]
    before = json.loads(before_path.read_text())
    after = json.loads(after_path.read_text())
    changes = [c for c in ledger["changes"] if c["path"] == str(after_path.relative_to(ROOT))]
    assert len(changes) == 6
    for index, change in enumerate(changes):
        assert change["pointer"] == f"/rules/{index}/steps/5"
        assert before["rules"][index]["steps"][5] == change["before"]
        assert after["rules"][index]["steps"][5] == change["after"]
        assert "including 3600 seconds contribute their exact duration" in change["after"]
        assert "greater than 3600 seconds contribute zero and break confirmation" in change["after"]
        before["rules"][index]["steps"][5] = change["after"]
    assert before == after


@pytest.mark.parametrize("path", CARDS, ids=lambda p: p.parent.name)
def test_math_is_typed_source_presentation_without_an_expression_tree(path):
    card = json.loads(path.read_text())
    assert card["logic"]["kind"] == "procedural" and "expression" not in card["logic"]
    assert card["math"]["symbols"]
    for symbol in card["math"]["symbols"]:
        assert len({"role", "parameter", "economizerOperand"} & symbol.keys()) == 1
    mutated = copy.deepcopy(card)
    mutated["math"]["symbols"][0]["economizerOperand"] = "canonical-timing"
    assert list(validator("rule-card.schema.json").iter_errors(mutated))


def test_math_local_labels_cannot_leak_into_the_prior_104_families():
    baseline = json.loads((ROOT / EVIDENCE / "prior104-science.json").read_text())
    for row in baseline["cards"]:
        card = json.loads((ROOT / row["card"]).read_text())
        card["math"]["symbols"].append(
            {
                "symbol": "x",
                "meaning": "Foreign local label",
                "unit": "1",
                "economizerOperand": "row-predicate",
            }
        )
        assert list(validator("rule-card.schema.json").iter_errors(card))
