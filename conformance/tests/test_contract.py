"""Evidence gates must reject incomplete, stale and self-produced conformance claims."""

import copy
import json
import sys
from pathlib import Path
from typing import Any

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from conformance.build_matrix import build_matrix, load_reports  # noqa: E402 - repository bootstrap for direct script invocation
from conformance.provenance import corpus_digest  # noqa: E402 - repository bootstrap for direct script invocation
from scripts.logic_tools import analyse  # noqa: E402 - repository bootstrap for direct script invocation
from scripts.validate_cards import validator  # noqa: E402 - repository bootstrap for direct script invocation


@pytest.fixture
def corpus(tmp_path):
    """Use real schema/card semantics, with a tiny independently declared case inventory."""
    (tmp_path / "spec").mkdir()
    (tmp_path / "spec/VERSION").write_text("0.1.0\n")
    (tmp_path / "spec/semantics.md").write_text("independent semantic witness\n")
    (tmp_path / "conformance").mkdir()
    (tmp_path / "conformance/results.schema.json").write_bytes(
        (ROOT / "conformance/results.schema.json").read_bytes()
    )
    (tmp_path / "packages/python").mkdir(parents=True)
    (tmp_path / "packages/python/rules.py").write_text("def predicate(): return True\n")
    for slug in ["first", "second"]:
        directory = tmp_path / "rules/oba" / slug
        directory.mkdir(parents=True)
        card = json.loads((ROOT / "rules/oba/sensor-flatline/card.yaml").read_text())
        card["id"] = "oba." + slug
        card["status"] = "draft"
        for language, implementation in card["implementations"].items():
            if language != "python":
                implementation.update(path=None, status="not_implemented")
        card["implementations"]["python"].update(
            path="packages/python/rules.py", status="implemented"
        )
        (directory / "card.yaml").write_text(json.dumps(card))
        for case_id, basis in [
            ("healthy", "hand-derived"),
            ("fault", "hand-derived"),
            ("captured", "regression"),
        ]:
            case = directory / "vectors" / case_id
            case.mkdir(parents=True)
            (case / "case.json").write_text(json.dumps({"id": case_id, "basis": {"kind": basis}}))
    return tmp_path


def report(root) -> dict[str, Any]:
    return {
        "language": "python",
        "corpusDigest": corpus_digest(root, "python"),
        "results": [
            {
                "ruleId": rule,
                "caseId": case,
                "level": 2,
                "pass": True,
                "differences": [],
                "implementationVersion": "test",
                "runtimeVersion": "test",
            }
            for rule in ["oba.first", "oba.second"]
            for case in ["healthy", "fault"]
        ],
    }


def matrix_for(root, data):
    path = root / "report.json"
    path.write_text(json.dumps(data))
    return build_matrix(load_reports([path], root), root)


def statuses(matrix):
    return [row["languages"]["python"]["status"] for row in matrix["rules"]]


def test_independent_cases_verify_without_regression_capture(corpus):
    matrix = matrix_for(corpus, report(corpus))
    assert statuses(matrix) == ["verified", "verified"]
    assert matrix["rules"][0]["languages"]["python"]["casesRequired"] == 2
    assert matrix["rules"][0]["status"] == "draft"
    assert matrix["rules"][0]["languages"]["rust"]["status"] == "not implemented"


def test_missing_and_mutated_case_only_fail_affected_rule(corpus):
    data = report(corpus)
    data["results"][0].update({"pass": False, "differences": ["flipped comparison"]})
    assert statuses(matrix_for(corpus, data)) == ["failing", "verified"]
    data = report(corpus)
    data["results"].pop(0)
    assert statuses(matrix_for(corpus, data)) == ["failing", "verified"]


def test_level_one_cannot_verify_series_implementation(corpus):
    data = report(corpus)
    data["results"][0]["level"] = 1
    assert statuses(matrix_for(corpus, data)) == ["failing", "verified"]


@pytest.mark.parametrize("path", ["packages/python/rules.py", "spec/semantics.md"])
def test_stale_source_or_spec_report_never_verifies(corpus, path):
    data = report(corpus)
    changed = corpus / path
    changed.write_text(changed.read_text() + "\nchanged\n")
    assert statuses(matrix_for(corpus, data)) == ["failing", "failing"]


def test_duplicate_and_contradictory_results_rejected(corpus):
    data = report(corpus)
    data["results"].append(copy.deepcopy(data["results"][0]))
    with pytest.raises(ValueError, match="duplicate"):
        matrix_for(corpus, data)
    data = report(corpus)
    data["results"][0]["differences"] = ["failure despite pass"]
    with pytest.raises(ValueError, match="passing result"):
        matrix_for(corpus, data)


def test_card_logic_dimension_checks():
    card = json.loads((ROOT / "rules/g36.mzvav/fc01/card.yaml").read_text())
    schema = validator("rule-card.schema.json")
    assert not list(schema.iter_errors(card))
    invalid = copy.deepcopy(card)
    invalid["logic"]["expression"]["args"][0]["args"][1] = {"parameter": "missing"}
    assert any("undeclared parameter: missing" in e for e in analyse(invalid)["errors"])
    invalid = copy.deepcopy(card)
    invalid["parameters"][0]["unit"] = "K"
    assert any("incompatible dimensions" in e for e in analyse(invalid)["errors"])
    with pytest.raises(jsonschema.ValidationError):
        schema.validate({**card, "revision": 0})


def test_source_mutation_invalidates_exactly_its_language(corpus):
    rust = corpus / "packages/rust/kernel.rs"
    rust.parent.mkdir()
    rust.write_text("pub fn predicate() -> bool { true }\n")
    for path in (corpus / "rules").rglob("card.yaml"):
        card = json.loads(path.read_text())
        card["implementations"]["rust"].update(path="packages/rust/kernel.rs", status="implemented")
        path.write_text(json.dumps(card))
    python_data = report(corpus)
    rust_data = copy.deepcopy(python_data)
    rust_data.update(language="rust", corpusDigest=corpus_digest(corpus, "rust"))
    paths = [corpus / "python.json", corpus / "rust.json"]
    for path, data in zip(paths, [python_data, rust_data]):
        path.write_text(json.dumps(data))
    (corpus / "packages/python/rules.py").write_text("def predicate(): return False\n")
    matrix = build_matrix(load_reports(paths, corpus), corpus)
    for row in matrix["rules"]:
        assert row["languages"]["python"]["status"] == "failing"
        assert row["languages"]["rust"]["status"] == "verified"
