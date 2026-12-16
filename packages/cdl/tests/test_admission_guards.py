"""Preimplementation metadata controls; no fault oracle is calculated here."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any
import pytest
from packages.cdl import runner
from packages.cdl.generator import run as generated
from packages.cdl.transport import InputError

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture
def mirror(tmp_path):
    selected = tmp_path / "selected"
    package = selected / "packages/cdl"
    shutil.copytree(
        ROOT / "packages/cdl",
        package,
        ignore=shutil.ignore_patterns("target", "build", "__pycache__", ".pytest_cache"),
    )
    shutil.copytree(ROOT / "spec", selected / "spec")
    (selected / "conformance").mkdir()
    for name in ["provenance.py", "results.schema.json"]:
        shutil.copy2(ROOT / "conformance" / name, selected / "conformance" / name)
    from conformance.schedule_runtime import copy_context

    copy_context(ROOT, selected)
    directory = selected / "rules/fixture"
    directory.mkdir(parents=True)
    original = ROOT / "rules/g36.mzvav/fc01"
    shutil.copy2(original / "card.yaml", directory / "card.yaml")
    shutil.copytree(original / "vectors/below-fan", directory / "vectors/only")
    return selected


def fake_result(bundle) -> dict[str, Any]:
    return {
        "cases": [
            {
                "ruleId": c["ruleId"],
                "caseId": c["caseId"],
                "pass": True,
                "differences": [],
            }
            for c in bundle
        ],
        "failed": 0,
        "unsupported": 0,
        "implementationVersion": "test-fixture",
        "runtimeVersion": "metadata-only test; never a canonical execution",
    }


def arguments(root, output):
    return [
        "--root",
        str(root),
        "--artifacts",
        str(output.parent / "artifacts"),
        "conformance",
        "--candidate-generated",
        "--out",
        str(output),
    ]


def test_duplicate_card_id_is_rejected(mirror):
    other = mirror / "rules/duplicate"
    other.mkdir()
    shutil.copy2(mirror / "rules/fixture/card.yaml", other / "card.yaml")
    with pytest.raises(InputError) as error:
        generated.registry(mirror)
    assert error.value.record["code"] == "duplicate_card_id"


def test_duplicate_case_id_is_rejected(mirror):
    shutil.copytree(
        mirror / "rules/fixture/vectors/only",
        mirror / "rules/fixture/vectors/duplicate",
    )
    with pytest.raises(InputError) as error:
        generated.collect(mirror, "*", candidate=True)
    assert error.value.record["code"] == "duplicate_case_id"


@pytest.mark.parametrize("suffix", [".py", ".json"])
def test_extra_selected_runtime_file_is_rejected(mirror, suffix):
    runner.digest(mirror)
    (mirror / ("packages/cdl/unexecuted" + suffix)).write_text("{}\n")
    with pytest.raises(InputError) as error:
        runner.digest(mirror)
    assert error.value.record["code"] == "invalid_root_runtime"


@pytest.mark.parametrize(
    "relative",
    [
        "packages/cdl/generator/run.py",
        "rules/fixture/card.yaml",
        "rules/fixture/vectors/only/expected.json",
    ],
)
def test_post_execution_mutation_removes_stale_report(
    mirror, tmp_path, monkeypatch, capsys, relative
):
    output = tmp_path / "report.json"
    output.write_text('{"stale":true}')

    def execute(bundle, directory):
        target = mirror / relative
        target.write_bytes(target.read_bytes() + b"\n")
        return fake_result(bundle)

    monkeypatch.setattr(generated, "execute", execute)
    assert generated.main(arguments(mirror, output)) == 2
    assert json.loads(capsys.readouterr().err)["error"]["code"] == "source_changed"
    assert not output.exists()


@pytest.mark.parametrize(
    "mutation", ["missing", "duplicate", "unknown", "counter", "pass-differences"]
)
def test_result_identity_and_counter_completeness(mirror, tmp_path, monkeypatch, capsys, mutation):
    output = tmp_path / "report.json"
    output.write_text('{"stale":true}')

    def execute(bundle, directory):
        result = fake_result(bundle)
        if mutation == "missing":
            result["cases"] = []
        if mutation == "duplicate":
            result["cases"] *= 2
        if mutation == "unknown":
            result["cases"][0]["caseId"] = "not-requested"
        if mutation == "counter":
            result["failed"] = 1
        if mutation == "pass-differences":
            result["cases"][0]["differences"] = ["contradiction"]
        return result

    monkeypatch.setattr(generated, "execute", execute)
    assert generated.main(arguments(mirror, output)) == 2
    assert json.loads(capsys.readouterr().err)["error"]["code"] == "invalid_runtime_results"
    assert not output.exists()


def test_copied_altered_cli_importing_root_is_rejected(mirror, tmp_path):
    copied = tmp_path / "copied-driver.py"
    copied.write_bytes(
        (ROOT / "packages/cdl/generator/run.py").read_bytes() + b"\n# altered copy\n"
    )
    output = tmp_path / "report.json"
    process = subprocess.run(
        [sys.executable, str(copied), *arguments(mirror, output)],
        cwd=ROOT,
        env={**os.environ, "PYTHONPATH": str(ROOT)},
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert process.returncode == 2, process.stdout + process.stderr
    assert json.loads(process.stderr)["error"]["code"] == "invalid_entrypoint"
    assert not output.exists()


def test_legacy_wrapper_cannot_promote_debug_execution(mirror, tmp_path, monkeypatch, capsys):
    output = tmp_path / "report.json"

    def execute(bundle, directory, binary=None):
        value = fake_result(bundle)
        value["_execution"] = {"mode": "debug"}
        return value

    monkeypatch.setattr(runner, "execute", execute)
    args = [
        "--root",
        str(mirror),
        "--artifacts",
        str(tmp_path / "artifacts"),
        "conformance",
        "--candidate-handwritten",
        "--out",
        str(output),
    ]
    assert runner.main(args) == 2
    assert json.loads(capsys.readouterr().err)["error"]["code"] == "unverifiable_runtime"
    assert not output.exists()


def test_handwritten_candidate_scope_survives_full_capability_promotion(mirror):
    directory = mirror / "rules/another"
    directory.mkdir()
    source = ROOT / "rules/g36.mzvav/fc02"
    card = json.loads((source / "card.yaml").read_text())
    card["implementations"]["cdl"]["status"] = "implemented"
    (directory / "card.yaml").write_text(json.dumps(card))
    original = next(source.glob("vectors/*/case.json")).parent
    shutil.copytree(original, directory / "vectors/one")
    first = mirror / "rules/fixture/card.yaml"
    card = json.loads(first.read_text())
    card["implementations"]["cdl"]["status"] = "implemented"
    first.write_text(json.dumps(card))
    assert {r["ruleId"] for r in runner.collect(mirror, "*", candidate=True)} == {"g36.mzvav.fc01"}
    assert {r["ruleId"] for r in runner.collect(mirror, "*")} == {
        "g36.mzvav.fc01",
        "g36.mzvav.fc02",
    }
