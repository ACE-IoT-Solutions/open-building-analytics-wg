"""Early SQL verification must not contaminate missing-artifact unit controls."""

import os
from pathlib import Path
import sys

import pytest

from scripts import prepare_sql_ci


@pytest.fixture
def environment_file(tmp_path):
    values = {
        "OBA_" + family + "_SQL_PYTHON": "/fixture/installed/bin/python"
        for family in ("APAR", "VPACC", "AIRCX", "SOURCE")
    }
    values.update(
        OBA_SOURCE_SQL_PROJECTION="/fixture/source-projection.json",
        OBA_SOURCE_SQL_PROJECTION_SHA256="a" * 64,
    )
    path = tmp_path / "sql.env"
    path.write_text("".join(f"{key}={value}\n" for key, value in values.items()))
    return path, values


def test_early_verification_scopes_installed_artifacts_to_the_child(environment_file, monkeypatch):
    path, values = environment_file
    monkeypatch.setenv("OBA_APAR_SQL_PYTHON", "outer-environment")
    before = dict(os.environ)
    calls = []
    monkeypatch.setattr(prepare_sql_ci.subprocess, "run", lambda *a, **kw: calls.append((a, kw)))
    prepare_sql_ci.verify(Path("/fixture/repository"), path)
    assert dict(os.environ) == before
    assert len(calls) == 1
    args, options = calls[0]
    assert args[0] == [sys.executable, "scripts/check_sql_portability.py"]
    assert options["check"] is True
    assert options["cwd"] == Path("/fixture/repository")
    assert all(options["env"][key] == value for key, value in values.items())


@pytest.mark.parametrize("mutation", ["missing", "extra", "empty", "duplicate", "malformed"])
def test_incomplete_or_ambiguous_artifact_environment_is_not_executed(
    environment_file, monkeypatch, mutation
):
    path, values = environment_file
    if mutation == "missing":
        del values["OBA_AIRCX_SQL_PYTHON"]
    elif mutation == "extra":
        values["UNEXPECTED"] = "value"
    elif mutation == "empty":
        values["OBA_SOURCE_SQL_PYTHON"] = ""
    text = "".join(f"{key}={value}\n" for key, value in values.items())
    if mutation == "duplicate":
        text += "OBA_APAR_SQL_PYTHON=/fixture/other-python\n"
    if mutation == "malformed":
        text += "not-an-environment-assignment\n"
    path.write_text(text)

    def forbidden(*args, **kwargs):
        raise AssertionError("Must reject configuration before native execution")

    monkeypatch.setattr(prepare_sql_ci.subprocess, "run", forbidden)
    with pytest.raises(ValueError):
        prepare_sql_ci.verify(Path("/fixture/repository"), path)


def test_rule_scope_is_explicitly_forwarded_only_to_the_qualification_child(
    environment_file, monkeypatch
):
    path, _ = environment_file
    calls = []
    monkeypatch.setattr(prepare_sql_ci.subprocess, "run", lambda *a, **kw: calls.append((a, kw)))
    prepare_sql_ci.verify(Path("/fixture/repository"), path, change_plan=Path("/fixture/plan.json"))
    assert calls[0][0][0] == [
        sys.executable,
        "scripts/check_sql_portability.py",
        "--change-plan",
        "/fixture/plan.json",
    ]
