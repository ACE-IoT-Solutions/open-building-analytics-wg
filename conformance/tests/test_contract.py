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
    assert statuses(matrix_for(corpus, data)) == ["stale", "stale"]


@pytest.mark.parametrize("failed", [False, True])
def test_mixed_fresh_and_stale_reports_preserve_current_failures(corpus, failed):
    current = report(corpus)
    if failed:
        current["results"][0].update({"pass": False, "differences": ["current failure"]})
    stale = copy.deepcopy(current)
    stale["corpusDigest"] = "0" * 64
    paths = [corpus / "current.json", corpus / "stale.json"]
    for path, data in zip(paths, [current, stale], strict=True):
        path.write_text(json.dumps(data))
    matrix = build_matrix(load_reports(paths, corpus), corpus)
    assert statuses(matrix) == (["failing", "stale"] if failed else ["stale", "stale"])


def test_stale_report_does_not_hide_missing_implementation(corpus):
    data = report(corpus)
    (corpus / "packages/python/rules.py").unlink()
    matrix = matrix_for(corpus, data)
    assert statuses(matrix) == ["failing", "failing"]
    assert "implementation path is missing" in matrix["rules"][0]["languages"]["python"]["reason"]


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
        assert row["languages"]["python"]["status"] == "stale"
        assert row["languages"]["rust"]["status"] == "verified"


@pytest.mark.parametrize(
    "scenario, expected_code",
    [
        ("fresh", 0),
        ("not-expressible", 0),
        ("no-reports", 1),
        ("missing-case", 1),
        ("stale", 1),
        ("failed", 1),
        ("claimed-without-report", 1),
    ],
)
def test_matrix_cli_exit_status_and_written_artifact(corpus, scenario, expected_code):
    """Invoke the actual CLI in its own fixture root, rather than testing an exit helper."""
    import shutil
    import subprocess

    for name in [
        "build_matrix.py",
        "case_inventory.py",
        "provenance.py",
        "profiles.py",
        "profile_matrix.py",
        "unitary_fcu.py",
    ]:
        shutil.copyfile(ROOT / "conformance" / name, corpus / "conformance" / name)
    # The real strict JSON loader shares the frozen FCU authority module. Give this
    # isolated CLI fixture its actual pinned inputs before computing report digests.
    inventory_name = "conformance/_generated/unitary_fcu_authority.json"
    inventory = json.loads((ROOT / inventory_name).read_bytes())
    for relative in [inventory_name, *inventory["pins"]]:
        target = corpus / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    if scenario in {"not-expressible", "claimed-without-report"}:
        path = corpus / "rules/oba/first/card.yaml"
        card = json.loads(path.read_text())
        if scenario == "not-expressible":
            card["implementations"]["cdl"].update(
                expressible=False, reason="Procedural test fixture is outside the CDL subset."
            )
        else:
            (corpus / "packages/rust").mkdir()
            (corpus / "packages/rust/kernel.rs").write_text("pub fn predicate() -> bool { true }\n")
            card["implementations"]["rust"].update(
                path="packages/rust/kernel.rs", status="implemented"
            )
        path.write_text(json.dumps(card))
    data = report(corpus)
    if scenario == "missing-case":
        data["results"].pop(0)
    elif scenario == "stale":
        data["corpusDigest"] = "0" * 64
    elif scenario == "failed":
        data["results"][0].update({"pass": False, "differences": ["deliberate comparison failure"]})
    arguments = []
    if scenario != "no-reports":
        path = corpus / "report.json"
        path.write_text(json.dumps(data))
        arguments.append(str(path))
    out = corpus / "matrix.json"
    markdown_path = corpus / "matrix.md"
    result = subprocess.run(
        [
            sys.executable,
            str(corpus / "conformance/build_matrix.py"),
            *arguments,
            "--out",
            str(out),
            "--markdown",
            str(markdown_path),
        ],
        cwd=corpus,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == expected_code, result.stdout + result.stderr
    assert out.is_file() and markdown_path.is_file()
    matrix = json.loads(out.read_text())
    blocking = [
        cell
        for row in matrix["rules"]
        for cell in row["languages"].values()
        if cell["status"] in {"failing", "stale", "unverified"}
    ]
    assert bool(blocking) is bool(expected_code)
    if scenario == "stale":
        assert matrix["rules"][0]["languages"]["python"]["status"] == "stale"
    if scenario in {"no-reports", "claimed-without-report"}:
        target = "python" if scenario == "no-reports" else "rust"
        assert matrix["rules"][0]["languages"][target]["status"] == "unverified"
    if scenario == "not-expressible":
        cell = matrix["rules"][0]["languages"]["cdl"]
        assert cell["status"] == "not applicable"
        assert cell["casesRequired"] == 0
        assert cell["reports"] == []
        assert cell["reason"] == "Procedural test fixture is outside the CDL subset."


def test_cdl_not_applicable_excludes_failed_evidence_without_changing_other_cells(corpus):
    path = corpus / "rules/oba/first/card.yaml"
    card = json.loads(path.read_text())
    card["implementations"]["cdl"].update(expressible=False, reason="Outside CDL/CXF scope.")
    path.write_text(json.dumps(card))
    python_report = report(corpus)
    python_report.update(_stale=False, _path="python.json")
    cdl_report = copy.deepcopy(python_report)
    cdl_report.update(language="cdl", _stale=False, _path="historical-cdl.json")
    for row in cdl_report["results"]:
        row.update({"pass": False, "differences": ["Historical result is outside support scope."]})
    matrix = build_matrix([python_report, cdl_report], corpus)
    first, second = matrix["rules"]
    assert first["languages"]["cdl"] == {
        "status": "not applicable",
        "reason": "Outside CDL/CXF scope.",
        "casesPassed": 0,
        "casesRequired": 0,
        "reports": [],
    }
    assert second["languages"]["cdl"]["status"] == "failing"
    assert second["languages"]["cdl"]["casesRequired"] == 2
    assert statuses(matrix) == ["verified", "verified"]


@pytest.mark.parametrize(
    ("profile_id", "engines", "expected"),
    [
        ("openfdd-postgres-16b34032-v1", ["postgres"], "verified"),
        ("openfdd-postgres-16b34032-v1", ["duckdb"], "failing"),
        (None, ["postgres"], "failing"),
        ("unknown-profile", ["postgres"], "failing"),
        (None, ["duckdb", "postgres"], "verified"),
    ],
)
def test_postgres_only_evidence_is_specific_to_frozen_source_profile(
    corpus, profile_id, engines, expected
):
    implementation = corpus / "packages/sql/native.sql"
    implementation.parent.mkdir(parents=True, exist_ok=True)
    implementation.write_text("-- native witness")
    for path in (corpus / "rules").rglob("card.yaml"):
        card = json.loads(path.read_text())
        card["implementations"]["sql"].update(path="packages/sql/native.sql", status="implemented")
        if profile_id:
            card["pipeline"] = {"profile": {"id": profile_id}}
        path.write_text(json.dumps(card))
    reports = []
    for engine in engines:
        data = report(corpus)
        data.update(language="sql", engine=engine, corpusDigest=corpus_digest(corpus, "sql"))
        path = corpus / f"{engine}.json"
        path.write_text(json.dumps(data))
        reports.append(path)
    matrix = build_matrix(load_reports(reports, corpus), corpus)
    assert [r["languages"]["sql"]["status"] for r in matrix["rules"]] == [expected] * 2


def test_source_comparisons_never_accept_duration_or_decimal_scale_drift():
    from open_building_analytics.conformance import compare as python_compare
    from packages.sql.harness.run import compare as sql_compare

    expected: dict[str, Any] = {
        "profileId": "openfdd-postgres-16b34032-v1",
        "raw": [False],
        "confirmed": [False],
        "summary": {"faultSeconds": 0, "coveredSeconds": 1, "activeSeconds": 1},
        "sourceSummary": {"faultHours": "0.00000000000000000000"},
    }
    for compare in (python_compare, sql_compare):
        assert compare(copy.deepcopy(expected), expected, 100) == []
        actual = copy.deepcopy(expected)
        actual["summary"]["coveredSeconds"] = 1.000001
        assert compare(actual, expected, 100)
        actual = copy.deepcopy(expected)
        actual["sourceSummary"]["faultHours"] = "0"
        assert compare(actual, expected, 100)
