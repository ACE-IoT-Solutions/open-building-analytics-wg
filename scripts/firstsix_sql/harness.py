"""Normal SQL harness conformance under a physical six-card admission overlay."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[2]
SLUGS = ("ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dsn", required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    archive = out / "source.tar"
    subprocess.run(["git", "archive", "HEAD", "-o", str(archive)], cwd=ROOT, check=True)
    fixture = out / "fixture"
    fixture.mkdir()
    with tarfile.open(archive) as stream:
        stream.extractall(fixture, filter="data")
    for slug in SLUGS:
        path = fixture / "rules/openfdd" / slug / "card.yaml"
        card = json.loads(path.read_bytes())
        definition = json.loads(
            (fixture / "packages/sql/source_screening/bindings" / (slug + ".json")).read_bytes()
        )
        card["implementations"]["sql"].update(
            status="implemented",
            path="packages/sql/source_screening/upstream/" + definition["source"]["template"],
        )
        path.write_text(json.dumps(card, indent=2) + "\n")
    results, digest = [], None
    for slug in SLUGS:
        report = out / (slug + ".json")
        with (out / (slug + ".log")).open("w") as log:
            subprocess.run(
                [
                    sys.executable,
                    str(fixture / "packages/sql/harness/run.py"),
                    "--rules",
                    "openfdd." + slug,
                    "--engine",
                    "postgres",
                    "--dsn",
                    args.dsn,
                    "--out",
                    str(report),
                ],
                cwd=fixture,
                stdout=log,
                stderr=log,
                check=True,
                env=dict(os.environ, PYTHONPATH=str(fixture)),
            )
        payload = json.loads(report.read_bytes())
        if digest is None:
            digest = payload["corpusDigest"]
        assert digest == payload["corpusDigest"]
        assert all(r["pass"] and r["level"] == 2 for r in payload["results"])
        results.extend(payload["results"])
    assert len(results) == len({(r["ruleId"], r["caseId"]) for r in results}) == 159
    combined = dict(language="sql", engine="postgres", corpusDigest=digest, results=results)
    (out / "combined.json").write_text(json.dumps(combined, indent=2) + "\n")
    (out / "receipt.json").write_text(
        json.dumps(
            dict(
                cases=159,
                sourceArchiveSha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                capabilityOverlayOnly=True,
                actualReportsPromoted=False,
            ),
            indent=2,
        )
        + "\n"
    )
    print("Normal SQL harness159/159 Level2 PASS, physical overlay only")


if __name__ == "__main__":
    main()
