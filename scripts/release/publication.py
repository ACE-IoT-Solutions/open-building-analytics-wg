"""Prepare verified publishing inputs; this module never contacts a registry."""

import argparse
import json
from pathlib import Path
import re
import shutil

from scripts.release.common import write
from scripts.release.verify import verify

REPOSITORY = "ACE-IoT-Solutions/open-building-analytics-wg"


def prepare(directory: Path, destination: Path, commit: str, ref: str, repository: str) -> dict:
    verify(directory)
    manifest = json.loads((directory / "release.json").read_text())
    if repository != REPOSITORY or not re.fullmatch(r"v[A-Za-z0-9][A-Za-z0-9._+-]*", ref):
        raise ValueError("Publishing requires this repository and an explicit version tag")
    if not re.fullmatch(r"[0-9a-f]{40}", commit) or manifest["sourceCommit"] != commit:
        raise ValueError("Publishing source commit differs from the verified build")
    if manifest.get("sourceWorktreeDirty") is not False:
        raise ValueError("Publishing requires a clean tagged source tree")
    versions = manifest["versions"]
    for language, package in versions.items():
        if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?", package["version"]):
            raise ValueError(f"Invalid package semantic version: {language}")
    destination.mkdir(parents=True, exist_ok=False)
    python = destination / "python"
    python.mkdir()
    receipt = json.loads((directory / "python-verification.json").read_text())
    for name in receipt["artifacts"]:
        if not name.endswith((".whl", ".tar.gz")):
            raise ValueError("Unexpected Python publication member")
        shutil.copy2(directory / name, python / name)
    if len(list(python.glob("*.whl"))) != 1 or len(list(python.glob("*.tar.gz"))) != 1:
        raise ValueError("Publishing requires the verified wheel and sdist")
    entry = {
        "package": versions["r"]["name"],
        "url": "https://github.com/" + repository,
        "branch": ref,
        "subdir": "packages/r",
    }
    write(destination / "r-universe-entry.json", entry)
    plan = {
        "sourceCommit": commit,
        "tag": ref,
        "versions": versions,
        "artifactDirectory": str(directory.resolve()),
        "publicationPerformed": False,
    }
    write(destination / "plan.json", plan)
    return plan


def registry_manifest(path: Path, entry: dict) -> None:
    entries = json.loads(path.read_text())
    if not isinstance(entries, list) or any(not isinstance(item, dict) for item in entries):
        raise ValueError("R-universe registry must be a JSON list of package entries")
    names = [item.get("package") for item in entries]
    if len(set(names)) != len(names):
        raise ValueError("Duplicate R-universe package entries")
    updated = [item for item in entries if item.get("package") != entry["package"]]
    write(path, [*updated, entry])


def protected_environment(document: dict, name: str) -> None:
    if document.get("name") != name or not any(
        rule.get("type") == "required_reviewers" and rule.get("reviewers")
        for rule in document.get("protection_rules", [])
    ):
        raise ValueError(f"Required reviewer protection is missing: {name}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    preflight = commands.add_parser("prepare")
    preflight.add_argument("--artifacts", required=True, type=Path)
    preflight.add_argument("--out", required=True, type=Path)
    preflight.add_argument("--commit", required=True)
    preflight.add_argument("--tag", required=True)
    preflight.add_argument("--repository", required=True)
    registry = commands.add_parser("registry-manifest")
    registry.add_argument("--path", required=True, type=Path)
    registry.add_argument("--entry", required=True, type=Path)
    environments = commands.add_parser("environments")
    environments.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.artifacts, args.out, args.commit, args.tag, args.repository)
    elif args.command == "registry-manifest":
        registry_manifest(args.path, json.loads(args.entry.read_text()))
    else:
        for name in ["release-approval", "pypi", "crates-io", "r-universe", "github-release"]:
            protected_environment(json.loads((args.directory / (name + ".json")).read_text()), name)


if __name__ == "__main__":
    main()
