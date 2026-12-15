"""Validate exact conformance evidence and derive versions/capabilities from source."""

import json
from pathlib import Path
import re
import subprocess
import tomllib

from conformance.provenance import corpus_digest
from scripts.release.common import inventory, tracked


def snapshot(root: Path) -> dict:
    matrix = json.loads((root / "web/public/conformance.json").read_text())
    shared = corpus_digest(root)
    if matrix["corpusDigest"] != shared:
        raise ValueError("Stale release matrix corpus")
    for language, expected in matrix["implementationDigests"].items():
        if corpus_digest(root, language) != expected:
            raise ValueError(f"Stale release implementation: {language}")
    reports = {}
    for path in sorted((root / "conformance/results").glob("*.json")):
        value = json.loads(path.read_text())
        if value.get("corpusDigest") != matrix["implementationDigests"].get(value.get("language")):
            raise ValueError(f"Stale report: {path.name}")
        if not value.get("results") or not all(r["pass"] for r in value["results"]):
            raise ValueError(f"Nonpassing/empty report: {path.name}")
        reports[path.name] = {"resultRows": len(value["results"])}
    required_reports = {
        name
        for rule in matrix["rules"]
        for cell in rule["languages"].values()
        for name in cell.get("reports", [])
    }
    if not required_reports.issubset(reports):
        raise ValueError("Missing release runtime reports")
    python = tomllib.loads((root / "packages/python/pyproject.toml").read_text())
    cargo = tomllib.loads((root / "Cargo.toml").read_text())
    cdl = tomllib.loads((root / "packages/cdl/Cargo.toml").read_text())
    r = dict(re.findall(r"^([^ :]+): (.+)$", (root / "packages/r/DESCRIPTION").read_text(), re.M))
    xeto = (root / "packages/axon/src/xeto/aceiot.oba/lib.xeto").read_text()
    sql = json.loads((root / "scripts/release/packages.json").read_text())["sql"]
    axon_version = re.search(r'version: "([^\"]+)"', xeto)
    if axon_version is None:
        raise ValueError("Missing Xeto package version")
    versions = {
        "python": {
            "name": python["project"]["name"],
            "version": python["project"]["version"],
            "metadata": python["tool"]["oba"],
        },
        "rust": {
            "names": ["oba-rules", "oba-cli", "oba-wasm"],
            "version": cargo["workspace"]["package"]["version"],
            "metadata": cargo["workspace"]["metadata"]["oba"],
        },
        "r": {
            "name": r["Package"],
            "version": r["Version"],
            "metadata": {k: v for k, v in r.items() if k.startswith("Config/oba/")},
        },
        "axon": {"name": "aceiot.oba", "version": axon_version[1]},
        "cdl": {
            "name": cdl["package"]["name"],
            "version": cdl["package"]["version"],
            "metadata": cdl["package"]["metadata"]["oba"],
        },
        "sql": sql,
    }
    cards = [json.loads(p.read_text()) for p in sorted((root / "rules").glob("*/*/card.yaml"))]
    if {c["id"] for c in cards} != {r["id"] for r in matrix["rules"]}:
        raise ValueError("Release catalog and matrix differ")
    return {
        "sourceCommit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip(),
        "sourceWorktreeDirty": bool(
            subprocess.check_output(["git", "status", "--porcelain"], cwd=root)
        ),
        "specVersion": (root / "spec/VERSION").read_text().strip(),
        "versions": versions,
        "corpusDigest": shared,
        "implementationDigests": matrix["implementationDigests"],
        "reports": reports,
        "capabilities": {c["id"]: c["implementations"] for c in cards},
        "sourceFiles": inventory(
            root,
            tracked(
                root,
                "packages",
                "spec",
                "rules",
                "classifiers",
                "conformance",
                "LICENSE",
                "licenses",
            ),
        ),
    }


def unchanged_package_sources(previous: dict, current: dict, language: str) -> None:
    """Runtime JSON and notices are authoritative even when a runner digest omits a suffix."""
    prefix = f"packages/{language}/"
    before = {p: digest for p, digest in previous["sourceFiles"].items() if p.startswith(prefix)}
    after = {p: digest for p, digest in current["sourceFiles"].items() if p.startswith(prefix)}
    if (
        not before
        or before != after
        or previous["versions"][language] != current["versions"][language]
    ):
        raise ValueError(f"Prior bundle package source/data/metadata differs: {language}")
