"""UNEXECUTED exact SPIKE alignment11 test actor; separate parent GO is required."""
import hashlib
from importlib import util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def file_matches(record):
    path = Path(record["path"])
    return path.is_file() and not path.is_symlink() and (
        sha(path), path.stat().st_size, path.stat().st_mode & 0o777
    ) == (record["sha256"], record["bytes"], record["mode"])


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    freeze = json.loads((ROOT / "launch-before.json").read_bytes())
    for name, pin in freeze["pins"].items():
        assert sha(ROOT / name) == pin, name
    spec = util.spec_from_file_location("oba_native_custody", ROOT / "custody.py")
    custody = util.module_from_spec(spec)
    spec.loader.exec_module(custody)
    source = json.loads((ROOT / "source-inputs.json").read_bytes())
    deps = json.loads((ROOT / "dependency-inputs.json").read_bytes())
    runtime = json.loads((ROOT / "runtime-inputs.json").read_bytes())
    protected = json.loads((ROOT / "protected-inputs.json").read_bytes())
    description = json.loads((ROOT / "compile-runtime-description.json").read_bytes())
    binary_runtime = json.loads((ROOT / "binary-runtime.json").read_bytes())

    def guards():
        return {
            "sourceUnchanged": custody.source() == source,
            "dependenciesUnchanged": custody.dependencies() == deps,
            "runtimeUnchanged": custody.runtime_inventory(description) == runtime,
            "protectedUntrackedUnchanged": custody.protected() == protected,
            "emittedBinaryUnchanged": file_matches(binary_runtime["emitted"]),
            "executionCopyUnchanged": file_matches(binary_runtime["executionCopy"]),
            "systemMetadataUnchanged": all(file_matches(row) for row in binary_runtime["systemMetadata"]),
            "filesystemLibrariesUnchanged": all(
                row["file"] is None or file_matches(row["file"])
                for row in binary_runtime["filesystemLibraries"]
            ),
            "samePlatform": list(os.uname()) == binary_runtime["platform"],
            "allFrozenPinsUnchanged": all(sha(ROOT / name) == pin for name, pin in freeze["pins"].items()),
        }

    assert all(guards().values())
    assert shutil.disk_usage(ROOT).free >= 3 * 1024**3
    first = ROOT / "first"
    assert not first.exists()
    tmp = Path(freeze["environment"]["TMPDIR"])
    assert tmp.is_dir() and not tmp.is_symlink() and tmp.resolve() == (ROOT / "tmp").resolve()
    assert not list(tmp.iterdir()) and tmp.stat().st_uid == os.getuid()
    first.mkdir(exist_ok=False)
    for step in freeze["steps"]:
        before = guards()
        assert all(before.values()), before
        argv = step["argv"]
        assert argv[0] == binary_runtime["executionCopy"]["path"]
        assert argv[1:] == ["--exact", step["testName"], "--nocapture", "--test-threads=1"]
        assert "--list" not in argv
        output = first / step["id"]
        output.mkdir(exist_ok=False)
        (output / "before-custody.json").write_text(json.dumps(before, indent=2) + "\n")
        with (output / "stdout").open("xb") as stdout, (output / "stderr").open("xb") as stderr:
            child = subprocess.Popen(argv, cwd=custody.ROOT, env=freeze["environment"], stdout=stdout, stderr=stderr)
            (output / "process.json").write_text(json.dumps({"pid": child.pid, "argv": argv}, indent=2) + "\n")
            print(json.dumps({"step": step["id"], "pid": child.pid}), flush=True)
            code = child.wait()
        (output / "exit.json").write_text(json.dumps({"exitCode": code}) + "\n")
        raw_stdout = (output / "stdout").read_text()
        rows = [json.loads(line.split("\t", 1)[1]) for line in raw_stdout.splitlines()
                if line.startswith("OBA_SENSOR_SPIKE_ALIGNMENT_ACTUAL\t")]
        post = guards()
        (output / "post-custody.json").write_text(json.dumps(post, indent=2) + "\n")
        summary = {
            "rawRecords": len(rows), "casePhases": [[row["caseId"], row["phase"]] for row in rows],
            "stdoutSha256": sha(output / "stdout"), "stderrSha256": sha(output / "stderr"),
            "harnessOneTestPassed": bool(re.search(r"test result: ok\. 1 passed; 0 failed;", raw_stdout)),
        }
        (output / "saved-observation-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        # All actual bytes and post custody precede any completeness assertion.
        if code:
            raise SystemExit(code)
        assert all(post.values()), post
        assert summary["harnessOneTestPassed"], summary
        assert summary["casePhases"] == step["expectedCasePhases"], summary
    (first / "complete.json").write_text(json.dumps({"steps": 1, "cases": 11, "rawResultRecords": 33,
                                                    "scope": "SPIKE same-owner datetime alignment11 only, including captured construction"}) + "\n")


if __name__ == "__main__":
    main()
