"""A source-review label cannot manufacture two-language conformance evidence."""

import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from conformance.provenance import corpus_digest  # noqa: E402 - repository tooling bootstrap
from conformance.schedule_runtime import copy_context  # noqa: E402 - repository bootstrap
from scripts.validate_cards import validate  # noqa: E402 - repository tooling bootstrap


def fixture_root(tmp_path):
    shutil.copytree(ROOT / "spec", tmp_path / "spec")
    shutil.copytree(ROOT / "classifiers/unitary", tmp_path / "classifiers/unitary")
    shutil.copytree(ROOT / "rules/oba", tmp_path / "rules/oba")
    (tmp_path / "conformance/results").mkdir(parents=True)
    for name in ("results.schema.json", "provenance.py"):
        shutil.copyfile(ROOT / "conformance" / name, tmp_path / "conformance" / name)
    copy_context(ROOT, tmp_path)
    path = tmp_path / "rules/oba/sensor-flatline/card.yaml"
    card = json.loads(path.read_text())
    card["status"] = "verified"
    for language in ("python", "rust"):
        source = tmp_path / card["implementations"][language]["path"]
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text("// fixture native implementation\n")
    path.write_text(json.dumps(card))
    return card


def report(root, card, language, *, stale=False, failed=False):
    cases = sorted((root / "rules/oba/sensor-flatline/vectors").glob("*/case.json"))
    results = [
        {
            "ruleId": card["id"],
            "caseId": case.parent.name,
            "level": 2,
            "pass": not (failed and index == 0),
            "differences": ["deliberate predicate mismatch"] if failed and index == 0 else [],
            "implementationVersion": "test",
            "runtimeVersion": "test",
        }
        for index, case in enumerate(cases)
    ]
    content = {
        "language": language,
        "corpusDigest": "0" * 64 if stale else corpus_digest(root, language),
        "results": results,
    }
    (root / "conformance/results" / f"{language}.json").write_text(json.dumps(content))


def test_verified_requires_second_language(tmp_path):
    card = fixture_root(tmp_path)
    report(tmp_path, card, "python")
    _, errors = validate(tmp_path)
    assert any(
        "requires at least two fresh passing native language cells; got 1" in e for e in errors
    )


def test_stale_second_language_does_not_count(tmp_path):
    card = fixture_root(tmp_path)
    report(tmp_path, card, "python")
    report(tmp_path, card, "rust", stale=True)
    _, errors = validate(tmp_path)
    assert any(
        "requires at least two fresh passing native language cells; got 1" in e for e in errors
    )


def test_failed_second_language_does_not_count(tmp_path):
    card = fixture_root(tmp_path)
    report(tmp_path, card, "python")
    report(tmp_path, card, "rust", failed=True)
    _, errors = validate(tmp_path)
    assert any(
        "requires at least two fresh passing native language cells; got 1" in e for e in errors
    )


def test_two_complete_fresh_languages_support_verified_state(tmp_path):
    card = fixture_root(tmp_path)
    report(tmp_path, card, "python")
    report(tmp_path, card, "rust")
    _, errors = validate(tmp_path)
    assert not errors
