"""Seal saved first outcomes and source custody; never execute native code."""

import gzip
import hashlib
import json
import re
import shutil
import subprocess
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOCS = Path(__file__).resolve().parent
PROOF = Path("/tmp/oba-prepared-streaming-first-20261217")
TARGET = Path("/tmp/oba-prepared-streaming-target-20261217/debug")
BASE = "c1909d619f7ad9dc7e26429a1cb0638450202a81"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": sha(data)}


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


def main():
    inputs = json.loads((DOCS / "_generated/inputs-v2.json").read_text())
    for entry in inputs["files"]:
        assert record(ROOT / entry["path"]) == {
            key: entry[key] for key in ("bytes", "sha256")
        }, entry["path"]
    dependencies = (PROOF / "normal-dependencies.txt").read_text()
    assert "allocation-counter" not in dependencies
    report = json.loads((PROOF / "rust-normal-first.json").read_text())
    assert report["language"] == "rust"
    assert len(report["results"]) == 3405
    assert all(row["pass"] is True for row in report["results"])
    assert len({(r["ruleId"], r["caseId"]) for r in report["results"]}) == 3405

    used = []
    for source in [TARGET / "oba-cli", TARGET / "deps/oba_rules-7155b1ce13d03408"]:
        destination = PROOF / "used-binaries" / source.name
        if destination.exists():
            assert record(destination) == record(source)
        else:
            shutil.copy2(source, destination)
        used.append({"source": str(source), "retained": str(destination), **record(source)})
    write(PROOF / "used-binaries-final.json", used)

    for path in sorted(DOCS.rglob("*")):
        if path.is_file() and path.name not in {"receipt.json", "archive.json", "manifest.json.gz"}:
            destination = PROOF / "frozen-docs" / path.relative_to(DOCS)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)

    changed = subprocess.check_output(
        ["git", "diff", "--name-only", BASE, "--", "Cargo.lock", "packages/rust"],
        cwd=ROOT, text=True,
    ).splitlines()
    source = []
    for name in changed:
        path = ROOT / name
        destination = PROOF / "source" / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
        source.append({"path": name, **record(path)})
    receipt = {
        "sourceBase": BASE,
        "sourceHead": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "originalFilesUnchanged": len(inputs["files"]),
        "originalCanonicalCases": sum(inputs["ruleCaseCounts"].values()),
        "ordinaryConformance": {"pass": 3405, "total": 3405,
                                "corpusDigest": report["corpusDigest"]},
        "uniqueNativeTestsComposite": sum(
            int(count)
            for name in ["workspace-tests-first.log", "workspace-remaining-first.log",
                         "catalog-corrected-first.log", "prepared-1005-first.log",
                         "wasm-native-tests-first.log"]
            for count in re.findall(r"test result: (?:ok|FAILED)\. (\d+) passed;",
                                    (PROOF / name).read_text())
        ) - 4,  # Four first-run catalog successes repeat in corrected catalog5.
        "workspaceFirstCommandAllGreen": False,
        "firstFailures": ["test-only E0382 before first execution",
                          "catalog APAR SQL availability assumption after 267 library passes"],
        "productionDependencyGraphExcludesProfiler": True,
        "scope": "Rust source build; no installed/extracted SDK or WASM/timing qualification",
        "source": source,
    }
    write(PROOF / "receipt.json", receipt)
    paths = sorted(p for p in PROOF.rglob("*") if p.is_file() and p.name != "MANIFEST.json")
    manifest = {str(p.relative_to(PROOF)): record(p) for p in paths}
    write(PROOF / "MANIFEST.json", manifest)
    archive = PROOF.with_name(PROOF.name + "-proof.tar.gz")
    assert not archive.exists(), "Never overwrite a sealed first proof"
    with tarfile.open(archive, "w:gz") as tar:
        for path in [*paths, PROOF / "MANIFEST.json"]:
            tar.add(path, arcname=str(path.relative_to(PROOF)), recursive=False)
    write(DOCS / "_generated/receipt.json", receipt)
    write(DOCS / "_generated/archive.json", {"path": str(archive), **record(archive),
                                           "payloadFiles": len(paths)})
    with gzip.open(DOCS / "_generated/manifest.json.gz", "wb") as output:
        output.write((PROOF / "MANIFEST.json").read_bytes())
    print(json.dumps({"archive": str(archive), **record(archive), "files": len(paths)}))


if __name__ == "__main__":
    main()
