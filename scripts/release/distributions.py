"""Same-source SQL/CDL distributions and checks executed from unpacked archives."""

import json
from pathlib import Path
import shutil
import sys

from scripts.release.common import ROOT, archive, extract, inventory, run, tracked, write


def distribution(language: str, out: Path) -> list[Path]:
    snapshot = json.loads((out / "release.json").read_text())
    version = snapshot["versions"][language]["version"]
    prefix = f"oba-{language}-{version}"
    files = tracked(
        ROOT,
        f"packages/{language}",
        "spec",
        "rules",
        "classifiers",
        "licenses",
        "LICENSE",
        "docs/THIRD_PARTY_NOTICES.md",
        "conformance/*.py",
        "conformance/*.json",
        "conformance/results",
        "conformance/README.md",
    )
    artifact = out / f"{prefix}.tar.gz"
    archive(ROOT, files, artifact, prefix)
    unpacked = extract(artifact, out / "unpacked")
    if inventory(ROOT, files) != inventory(
        unpacked, [unpacked / p.relative_to(ROOT) for p in files]
    ):
        raise ValueError(f"Unpacked {language} distribution differs from source")
    matrix = json.loads((ROOT / "web/public/conformance.json").read_text())
    # Select actual implemented canonical support; metadata-only rules never become examples.
    selected = next(
        r["id"]
        for r in matrix["rules"]
        if r["id"].startswith("g36.") and r["languages"][language]["status"] == "verified"
    )
    result = out / "installed-result.json"
    python = sys.executable
    if language == "sql":
        command = [
            python,
            str(unpacked / "packages/sql/harness/run.py"),
            "--rules",
            selected,
            "--out",
            str(result),
        ]
    else:
        command = [
            python,
            "-m",
            "packages.cdl.runner",
            "--root",
            str(unpacked),
            "--artifacts",
            str(out / "execution"),
            "conformance",
            "--rules",
            selected,
            "--out",
            str(result),
        ]
    run(command, unpacked, out / "logs", language + "-unpacked-native")
    report = json.loads(result.read_text())
    if not report["results"] or not all(row["pass"] for row in report["results"]):
        raise ValueError(f"Unpacked {language} independent vectors did not pass")
    write(
        out / "evidence" / f"{language}-unpacked.json",
        {
            "exactSourceFiles": inventory(ROOT, files),
            "selectedRule": selected,
            "independentResultsPassed": len(report["results"]),
            "scope": "Native implementation from unpacked distribution; no substituted outputs",
        },
    )
    # Runtime outputs are intentionally outside the downloadable source archive.
    shutil.copy2(result, out / "evidence" / f"{language}-result.json")
    return [artifact]
