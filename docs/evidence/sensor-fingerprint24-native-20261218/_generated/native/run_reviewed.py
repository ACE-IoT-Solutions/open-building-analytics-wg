"""UNEXECUTED binary-bound fingerprint24 actor. Separate parent GO required."""

from importlib import util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    frozen = json.loads((ROOT / "launch-before.json").read_bytes())
    spec = util.spec_from_file_location("oba_fingerprint24_native_custody", ROOT / "custody.py")
    custody = util.module_from_spec(spec)
    spec.loader.exec_module(custody)

    def file_matches(pin):
        path = Path(pin["path"])
        return path.is_file() and not path.is_symlink() and custody.file_entry(path) == pin

    for name, pin in frozen["pins"].items():
        assert custody.sha(ROOT / name) == pin, name
    source = json.loads((ROOT / "source-inputs.json").read_bytes())
    deps = json.loads((ROOT / "dependency-inputs.json").read_bytes())
    protected = json.loads((ROOT / "protected-inputs.json").read_bytes())
    independent = json.loads((ROOT / "independent-inputs.json").read_bytes())
    description = json.loads((ROOT / "compile-runtime-description.json").read_bytes())
    runtime = json.loads((ROOT / "runtime-inputs.json").read_bytes())
    binary = json.loads((ROOT / "binary-runtime.json").read_bytes())
    historical = json.loads((ROOT / "historical-artifacts.json").read_bytes())

    def guards():
        return {
            "sourceUnchanged": custody.source() == source,
            "dependenciesUnchanged": custody.dependencies() == deps,
            "runtimeUnchanged": custody.runtime_inventory(description) == runtime,
            "protectedUntrackedUnchanged": custody.protected() == protected,
            "independentInputsUnchanged": custody.independent_inputs() == independent,
            "historicalArtifactsUnchanged": custody.historical_artifacts() == historical,
            "emittedBinaryUnchanged": file_matches(binary["emitted"]),
            "executionCopyUnchanged": file_matches(binary["executionCopy"]),
            "systemMetadataUnchanged": all(file_matches(p) for p in binary["systemMetadata"]),
            "filesystemLibrariesUnchanged": all(
                p["file"] is None or file_matches(p["file"]) for p in binary["filesystemLibraries"]
            ),
            "samePlatform": list(os.uname()) == binary["platform"],
            "compilerPrerequisitesUnchanged": all(
                file_matches(pin) for pin in frozen["compilerPrerequisites"]
            ),
            "frozenInputsUnchanged": all(
                custody.sha(ROOT / name) == pin for name, pin in frozen["pins"].items()
            ),
        }

    before = guards()
    assert all(before.values()), before
    assert shutil.disk_usage(ROOT).free >= 512 * 1024**2
    first = ROOT / "first"
    assert not first.exists() and not first.is_symlink()
    tmp = Path(frozen["environment"]["TMPDIR"])
    assert tmp == ROOT / "tmp" and tmp.is_dir() and not tmp.is_symlink()
    assert not list(tmp.iterdir()) and tmp.stat().st_uid == os.getuid()
    steps = frozen["steps"]
    assert len(steps) == 1
    step = steps[0]
    assert (
        step["testName"]
        == "sensor_sweeps_candidate::parameters::fingerprint_controls::corrected_twenty_four_raw_before_compare"
    )
    assert step["argv"] == [
        binary["executionCopy"]["path"],
        "--exact",
        step["testName"],
        "--nocapture",
        "--test-threads=1",
    ]
    assert "--list" not in step["argv"]
    assert (
        frozen["environment"]["OBA_SENSOR_FINGERPRINT24_ROOT"]
        == "/tmp/oba-sensor-fingerprint24-source-precall-20261218"
    )
    first.mkdir(exist_ok=False)
    output = first / step["id"]
    output.mkdir(exist_ok=False)
    (output / "before-custody.json").write_text(json.dumps(before, indent=2) + "\n")
    with (output / "stdout").open("xb") as stdout, (output / "stderr").open("xb") as stderr:
        child = subprocess.Popen(
            step["argv"], cwd=custody.ROOT, env=frozen["environment"], stdout=stdout, stderr=stderr
        )
        (output / "process.json").write_text(
            json.dumps({"pid": child.pid, "argv": step["argv"]}, indent=2) + "\n"
        )
        print(json.dumps({"step": step["id"], "pid": child.pid, "output": str(output)}), flush=True)
        code = child.wait()
    (output / "exit.json").write_text(json.dumps({"exitCode": code}) + "\n")
    post = guards()
    (output / "post-custody.json").write_text(json.dumps(post, indent=2) + "\n")
    raw = (output / "stdout").read_text()
    rows = [
        json.loads(line.split("\t", 1)[1])
        for line in raw.splitlines()
        if line.startswith("OBA_SENSOR_FINGERPRINT_ACTUAL\t")
    ]
    summary = {
        "rawRecords": len(rows),
        "casePhases": [[r["caseId"], r["phase"]] for r in rows],
        "stdoutSha256": custody.sha(output / "stdout"),
        "stderrSha256": custody.sha(output / "stderr"),
        "harnessOneTestPassed": bool(re.search(r"test result: ok\. 1 passed; 0 failed;", raw)),
        "scope": "focused24 key-preprocessing owner only; no full124/FDD/public/package, huge-int/NaN identity or broader domain credit",
    }
    (output / "saved-observation-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({"exitCode": code, "rawRecords": len(rows), "post": post}), flush=True)
    # Every returned body/private failure survives before success assertions.
    if code:
        raise SystemExit(code)
    assert all(post.values()), post
    assert summary["harnessOneTestPassed"]
    assert summary["casePhases"] == step["expectedCasePhases"]
    (first / "complete.json").write_text(
        json.dumps(
            {
                "steps": 1,
                "cases": 24,
                "rawRecords": 260,
                "source": "52f159fc1",
                "scope": summary["scope"],
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
