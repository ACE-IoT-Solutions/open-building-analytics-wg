"""Publishing preflight tests perform no registry, token, tag or remote operation."""

import json
from pathlib import Path

import pytest
import yaml

from scripts.release.common import write
from scripts.release.publication import (
    REPOSITORY,
    prepare,
    registry_manifest,
    protected_environment,
)
from scripts.release.test_release import checksums, complete

COMMIT = "a" * 40


def inputs(directory):
    complete(directory)
    manifest = json.loads((directory / "release.json").read_text())
    manifest.update(
        sourceCommit=COMMIT,
        sourceWorktreeDirty=False,
        versions={
            language: {"name": language, "version": "0.1.0"}
            for language in ["python", "rust", "r", "sql", "axon", "cdl"]
        },
    )
    write(directory / "release.json", manifest)
    # Explicit tiny gate-test fixtures; these are never used as real native artifacts.
    for name in ["test.whl", "test.tar.gz"]:
        (directory / name).write_text("publication gate fixture")
    from scripts.release.common import sha

    write(
        directory / "python-verification.json",
        {
            "nativeArtifactChecksPassed": True,
            "artifacts": {name: sha(directory / name) for name in ["test.whl", "test.tar.gz"]},
        },
    )
    checksums(directory)


@pytest.mark.parametrize("mutation", ["dirty", "missing-dirty", "commit", "ref", "repository"])
def test_preflight_rejects_unpublishable_inputs(tmp_path, mutation):
    directory = tmp_path / "inputs"
    inputs(directory)
    commit, tag, repository = COMMIT, "v0.1.0", REPOSITORY
    if mutation in ["dirty", "missing-dirty"]:
        manifest = json.loads((directory / "release.json").read_text())
        if mutation == "dirty":
            manifest["sourceWorktreeDirty"] = True
        else:
            manifest.pop("sourceWorktreeDirty")
        write(directory / "release.json", manifest)
        checksums(directory)
    elif mutation == "commit":
        commit = "b" * 40
    elif mutation == "ref":
        tag = "main"
    else:
        repository = "other/project"
    with pytest.raises(ValueError):
        prepare(directory, tmp_path / "staging", commit, tag, repository)
    assert not (tmp_path / "staging").exists()


def test_prepare_only_copies_verified_inputs_and_registry_entry(tmp_path):
    directory, stage = tmp_path / "inputs", tmp_path / "staging"
    inputs(directory)
    plan = prepare(directory, stage, COMMIT, "v0.1.0", REPOSITORY)
    assert plan["publicationPerformed"] is False
    assert {p.name for p in (stage / "python").iterdir()} == {"test.whl", "test.tar.gz"}
    entry = json.loads((stage / "r-universe-entry.json").read_text())
    registry = tmp_path / "packages.json"
    unrelated = {"package": "other", "url": "https://example.org/other"}
    write(registry, [unrelated, {"package": "r", "url": "old"}])
    registry_manifest(registry, entry)
    assert json.loads(registry.read_text()) == [unrelated, entry]
    assert entry["branch"] == "v0.1.0" and entry["subdir"] == "packages/r"


def test_workflow_keeps_publishing_permissions_out_of_build():
    root = Path(__file__).resolve().parents[2]
    document = yaml.load(
        (root / ".github/workflows/release.yml").read_text(), Loader=yaml.BaseLoader
    )
    assert document["on"]["workflow_dispatch"]["inputs"]["publish"]["default"] == "false"
    assert document["permissions"] == {"contents": "read"}
    jobs = document["jobs"]
    assert "environment" not in jobs["artifacts"]
    assert "id-token" not in jobs["artifacts"].get("permissions", {})
    guard = jobs["publication-preflight"]["if"]
    for requirement in [
        "inputs.publish",
        "refs/tags/v",
        "OBA_ENABLE_PUBLICATION",
        "OBA_PUBLICATION_PREREQUISITES_CONFIRMED",
        "workflow_dispatch",
    ]:
        assert requirement in guard
    for name in ["publish-python", "publish-rust", "register-r-universe"]:
        assert jobs[name]["needs"] == "publication-preflight"
        assert jobs[name]["environment"]
    assert jobs["publish-python"]["permissions"]["id-token"] == "write"
    assert jobs["publish-rust"]["permissions"] == {"contents": "read"}
    assert jobs["publish-release-archives"]["permissions"] == {"contents": "write"}


def test_automatically_created_unprotected_environment_is_rejected():
    with pytest.raises(ValueError, match="reviewer protection is missing"):
        protected_environment({"name": "pypi", "protection_rules": []}, "pypi")
    protected_environment(
        {
            "name": "pypi",
            "protection_rules": [
                {
                    "type": "required_reviewers",
                    "reviewers": [{"type": "User", "reviewer": {"id": 1}}],
                }
            ],
        },
        "pypi",
    )
