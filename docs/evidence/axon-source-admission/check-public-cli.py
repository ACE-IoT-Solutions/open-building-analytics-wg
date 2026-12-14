"""Actual public Source CLI checks; frozen expected files remain read-only."""

from pathlib import Path
import json
import subprocess
import sys
import tempfile
import shutil

ROOT = Path("/tmp/oba-openfdd-axon-production-20261214")
POSITIVE = Path("/tmp/oba-openfdd-axon-positive-catalog-20261214")
sys.path.insert(0, str(ROOT))
from packages.axon.harness.source_conformance import compare  # noqa: E402

results = []
with tempfile.TemporaryDirectory(prefix="oba-source-axon-cli-", dir="/tmp") as scratch:
    scratch = Path(scratch)

    def call(name, root, extra, code=None):
        p = subprocess.run(
            [
                sys.executable,
                "-m",
                "packages.axon.harness.source_api",
                "--root",
                str(root),
                "--rule",
                "openfdd.fc1",
                *extra,
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        (scratch / (name + ".stdout")).write_text(p.stdout)
        (scratch / (name + ".stderr")).write_text(p.stderr)
        if code:
            assert p.returncode == 2 and "Traceback" not in p.stderr, (name, p.stderr)
            found = json.loads(p.stderr)["error"]
            assert found["code"] == code, (name, found, code)
            result = {"name": name, "pass": True, "exit": p.returncode, "error": found}
            output = None
        else:
            assert p.returncode == 0, (name, p.stderr)
            output = json.loads(p.stdout)
            result = {"name": name, "pass": True, "exit": 0}
        results.append(result)
        return output

    call(
        "real-absent-before-input-and-stream",
        ROOT,
        ["--input", str(scratch / "absent.csv"), "--streaming", "--params", "not-json"],
        "not_implemented",
    )
    call(
        "retrospective-stream-refusal",
        POSITIVE,
        ["--input", str(scratch / "absent.csv"), "--streaming", "--params", "not-json"],
        "unsupported_streaming",
    )
    for case_name in ["empty", "microsecond-intervals", "running-floor-below", "fault"]:
        folder = POSITIVE / "rules/openfdd/fc1/vectors" / case_name
        case = json.loads((folder / "case.json").read_text())
        expected = json.loads((folder / "expected.json").read_text())
        params = dict(case["params"])
        if case["pollSeconds"] is not None:
            params["pollSeconds"] = case["pollSeconds"]
        for capture in [False, True]:
            output = call(
                case_name + ("-capture" if capture else "-default"),
                POSITIVE,
                [
                    "--input",
                    str(folder / "input.csv"),
                    "--csv",
                    "--params",
                    json.dumps(params),
                    *(["--capture"] if capture else []),
                ],
            )
            assert not compare({key: output[key] for key in expected}, expected), (
                case_name,
                output,
            )
            if case_name == "empty":
                assert "sourceSummary" in output and output["sourceSummary"] is None
            if capture:
                assert output["sourceExecution"]["version"] == "oba-source-execution-v1"
    real_input = POSITIVE / "rules/openfdd/fc1/vectors/fault/input.csv"
    for label, value in [
        ("boolean", True),
        ("text", "2"),
        ("huge-positive", 10**400),
        ("huge-negative", -(10**400)),
    ]:
        call(
            label + "-parameter-refused",
            POSITIVE,
            ["--input", str(real_input), "--csv", "--params", json.dumps({"pressureError": value})],
            "invalid_parameter",
        )
    verified = scratch / "verified-catalog"
    (verified / "packages").mkdir(parents=True)
    (verified / "packages/axon").symlink_to(ROOT / "packages/axon", target_is_directory=True)
    for card_path in (POSITIVE / "rules").rglob("card.yaml"):
        target_card = verified / card_path.relative_to(POSITIVE)
        target_card.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(card_path, target_card)
    card_path = verified / "rules/openfdd/fc1/card.yaml"
    card = json.loads(card_path.read_text())
    card["implementations"]["axon"]["status"] = "verified"
    card_path.write_text(json.dumps(card))
    folder = POSITIVE / "rules/openfdd/fc1/vectors/empty"
    expected = json.loads((folder / "expected.json").read_text())
    for capture in [False, True]:
        output = call(
            "verified-capability-" + str(capture),
            verified,
            ["--input", str(folder / "input.csv"), "--csv", *(["--capture"] if capture else [])],
        )
        assert not compare({key: output[key] for key in expected}, expected)
    target = ROOT / "packages/axon/build/source-public-cli.json"
    target.write_text(
        json.dumps(
            {
                "checks": len(results),
                "results": results,
                "inputExpectedFilesWritten": 0,
                "temporaryPositiveCatalog": str(POSITIVE),
            },
            indent=2,
        )
        + "\n"
    )
    print("PublicSourceCLI", len(results), "PASS")
