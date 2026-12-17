"""Compare actual external SDK/CLI envelopes with frozen independent aggregate cases."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from conformance import chilled_water, minimum_oa  # noqa: E402
from conformance.profiles import validate_report  # noqa: E402


def sha(body):
    return hashlib.sha256(body).hexdigest()


def save(value, path):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def same(actual, expected):
    """JSON numeric literals compare in binary64; booleans and decimal strings keep kinds."""
    if isinstance(expected, dict):
        return (
            isinstance(actual, dict)
            and actual.keys() == expected.keys()
            and all(same(actual[key], value) for key, value in expected.items())
        )
    if isinstance(expected, list):
        return (
            isinstance(actual, list)
            and len(actual) == len(expected)
            and all(same(a, e) for a, e in zip(actual, expected, strict=True))
        )
    if type(expected) in (int, float):
        return type(actual) in (int, float) and struct.pack("!d", actual) == struct.pack(
            "!d", expected
        )
    return type(actual) is type(expected) and actual == expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--kind", choices=("sdk", "cli"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    binary, out = args.binary.resolve(), args.out.resolve()
    assert not binary.is_relative_to(ROOT), "Use an actual external artifact"
    out.mkdir(parents=True, exist_ok=False)
    before = {
        "binary": str(binary),
        "binarySha256": sha(binary.read_bytes()),
        "kind": args.kind,
        "sourceCommit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "observerSha256": sha(Path(__file__).read_bytes()),
        "rustc": subprocess.check_output(
            ["rustup", "run", "1.85.0", "rustc", "--version"], text=True
        ).strip(),
    }
    save(before, out / "before.json")
    completed = []
    for name, helper, count in (("oa1", minimum_oa, 101), ("chw1", chilled_water, 66)):
        folder = out / name
        folder.mkdir()
        manifest, reference = helper.membership(ROOT)
        assert len(manifest["cases"]) == count
        digest = helper.profile_digest(ROOT, "rust")
        save({"corpusDigest": digest, "membershipManifest": reference}, folder / "before.json")
        results = []
        for index, row in enumerate(manifest["cases"]):
            request_path = ROOT / row["request"]["path"]
            request = request_path.read_bytes()
            expected_bytes = (ROOT / row["expected"]["path"]).read_bytes()
            assert sha(request) == row["request"]["sha256"]
            assert sha(expected_bytes) == row["expected"]["sha256"]
            if args.kind == "sdk":
                command = [str(binary), name, helper.RULE]
            else:
                subcommand = "minimum-oa" if name == "oa1" else "chilled-water"
                command = [
                    str(binary),
                    subcommand,
                    "--rule",
                    helper.RULE,
                    "--request",
                    str(request_path),
                ]
            process = subprocess.run(
                command, input=request if args.kind == "sdk" else None, capture_output=True, cwd=out
            )
            stem = folder / f"{index:03d}"
            stem.with_suffix(".stdout.bin").write_bytes(process.stdout)
            stem.with_suffix(".stderr.bin").write_bytes(process.stderr)
            save(
                {
                    "command": command,
                    "returncode": process.returncode,
                    "caseId": row["caseId"],
                    "requestSha256": sha(request),
                    "expectedSha256": sha(expected_bytes),
                },
                stem.with_suffix(".execution.json"),
            )
            actual = helper.loads(process.stdout)
            expected = helper.loads(expected_bytes)
            assert process.returncode in (0, 1)
            if args.kind == "sdk":
                assert process.returncode == 0
            else:
                assert process.returncode == int(isinstance(actual, dict) and "error" in actual)
            passed = same(actual, expected)
            results.append(
                {
                    "ruleId": helper.RULE,
                    "caseId": row["caseId"],
                    "level": 1,
                    "pass": passed,
                    "differences": [] if passed else ["Full body differs"],
                    "implementationVersion": "0.1.0",
                    "runtimeVersion": before["rustc"],
                }
            )
            save(results, folder / "progress.json")
            assert passed, f"First complete {args.kind} mismatch: {name}/{row['caseId']}"
        assert helper.profile_digest(ROOT, "rust") == digest
        report = {
            "schemaVersion": "oba-profile-report-v1",
            "evaluationProfile": helper.PROFILE,
            "membershipManifest": reference,
            "language": "rust",
            "corpusDigest": digest,
            "results": results,
        }
        assert validate_report(report, ROOT)
        save(report, folder / "report.json")
        completed.append({"profile": name, "cases": count, "allPass": True})
    assert sha(binary.read_bytes()) == before["binarySha256"]
    save({**before, "completed": completed}, out / "complete.json")
    print(json.dumps(completed))


if __name__ == "__main__":
    main()
