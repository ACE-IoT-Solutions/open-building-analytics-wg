"""Publication must promote this run's tested bytes without repeating verification."""

import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]


def workflows():
    return [
        yaml.load((ROOT / ".github/workflows" / name).read_text(), Loader=yaml.BaseLoader)
        for name in ("ci.yml", "deploy.yml")
    ]


def test_publisher_only_promotes_tested_artifacts_without_a_second_ci_run_on_merge():
    ci, publisher = workflows()
    assert ci["on"]["push"]["branches"] == ["main"]
    assert publisher["on"]["push"]["branches"] == ["deploy"]
    deploy = publisher["jobs"]["deploy"]
    for guard in (deploy["if"],):
        assert "github.ref == 'refs/heads/deploy'" in guard
        assert "github.repository == 'ACE-IoT-Solutions/open-building-analytics-wg'" in guard
        assert "github.event_name == 'push'" in guard
        assert "github.event_name == 'workflow_dispatch'" in guard
    assert [step["uses"] for step in deploy["steps"] if "uses" in step] == [
        "actions/github-script@v7",
        "actions/download-artifact@v4",
        "actions/upload-artifact@v4",
        "actions/configure-pages@v5",
        "actions/deploy-pages@v4",
    ]
    assert deploy["steps"][-1]["with"]["artifact_name"] == "github-pages"
    download = deploy["steps"][1]["with"]
    assert download["run-id"] == "${{ steps.tested.outputs.run }}"
    assert download["name"] == "github-pages"
    assert deploy["steps"][3]["with"]["path"].endswith("/tested-pages/artifact.tar")
    assert deploy["steps"][3]["with"]["overwrite"] == "true"


def test_portal_uses_current_evidence_and_is_tested_before_artifact_upload():
    ci, _ = workflows()
    jobs = ci["jobs"]
    assert "web" not in jobs["conformance"]["needs"]  # No circular dependency.
    assert "conformance" in jobs["web"]["needs"]
    steps = jobs["web"]["steps"]
    receipt = next(
        i for i, step in enumerate(steps) if step.get("uses") == "actions/download-artifact@v4"
    )
    tests = next(i for i, step in enumerate(steps) if step.get("run") == "make web")
    upload = next(
        i for i, step in enumerate(steps) if step.get("uses") == "actions/upload-pages-artifact@v3"
    )
    assert steps[receipt]["with"] == {"name": "conformance", "path": "."}
    assert receipt < tests < upload
    assert "if" not in steps[upload]
    assert steps[upload]["with"]["path"] == "web/dist"
    assert not any(step.get("run", "").startswith("make") for step in steps[tests + 1 :])


def test_sql_campaigns_are_qualified_from_installed_artifacts_before_report_transfer():
    ci, _ = workflows()
    sql = ci["jobs"]["sql"]
    assert sql["services"]["postgres"]["image"] == "postgres:17.12"
    assert (
        sql["services"]["postgres"]["env"]["POSTGRES_INITDB_ARGS"] == "--encoding=UTF8 --locale=C"
    )
    steps = sql["steps"]
    controls = next(i for i, s in enumerate(steps) if s.get("run", "").startswith("uv run pytest"))
    build = next(
        i for i, s in enumerate(steps) if '--out "$RUNNER_TEMP/oba-native-sql"' in s.get("run", "")
    )
    verify = next(i for i, s in enumerate(steps) if "--verify-env" in s.get("run", ""))
    upload = next(
        i for i, s in enumerate(steps) if s.get("with", {}).get("name") == "sql-conformance"
    )
    assert controls < build < verify < upload


@pytest.mark.parametrize(
    "mutation", [None, "run", "sourceHead", "sourceTree", "missing", "duplicate", "symlink"]
)
def test_artifact_identity_is_checked_without_extraction_or_changing_tested_bytes(
    tmp_path, mutation
):
    _, publisher = workflows()
    script = next(step["run"] for step in publisher["jobs"]["deploy"]["steps"] if "run" in step)
    body = script.split("\n", 1)[1].rsplit("\nPY", 1)[0]
    release = {"run": "42", "sourceHead": "head", "sourceTree": "tree", "commit": "tested-merge"}
    if mutation in release:
        release[mutation] = "different"
    artifact = tmp_path / "tested-pages/artifact.tar"
    artifact.parent.mkdir()
    with tarfile.open(artifact, "w") as archive:
        for _ in range(2 if mutation == "duplicate" else 1):
            member = tarfile.TarInfo("./other.json" if mutation == "missing" else "./release.json")
            raw = json.dumps(release).encode()
            member.size = len(raw)
            if mutation == "symlink":
                member.type, member.linkname = tarfile.SYMTYPE, "/outside"
            archive.addfile(member, io.BytesIO(raw))
    before = hashlib.sha256(artifact.read_bytes()).hexdigest()
    result = subprocess.run(
        [sys.executable, "-c", body],
        env={
            **os.environ,
            "RUNNER_TEMP": str(tmp_path),
            "TESTED_RUN": "42",
            "TESTED_HEAD": "head",
            "TESTED_TREE": "tree",
        },
        capture_output=True,
    )
    assert result.returncode == (0 if mutation is None else 1), result.stderr
    assert hashlib.sha256(artifact.read_bytes()).hexdigest() == before
    assert sorted(tmp_path.iterdir()) == [artifact.parent]
