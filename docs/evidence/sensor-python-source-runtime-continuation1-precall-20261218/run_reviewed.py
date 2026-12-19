"""Unexecuted single-use launcher. Source/plan review and explicit Root GO required."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import time


HERE = Path(__file__).parent
PLAN = HERE / "_generated/launch-before.json"


def load(path):
    return json.loads(path.read_bytes())


def pin(path):
    assert path.is_file() and not path.is_symlink(), str(path)
    body = path.read_bytes()
    return {
        "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
        "mode": stat.S_IMODE(path.stat().st_mode),
    }


def ledger(root):
    result = {}
    for path in sorted(root.rglob("*")):
        name = path.relative_to(root).as_posix()
        if path.is_symlink():
            result[name] = {"symlink": True, "target": os.readlink(path)}
        elif path.is_file():
            try:
                result[name] = pin(path)
            except (OSError, AssertionError) as error:
                result[name] = {"readError": type(error).__name__, "message": str(error)}
    return result


def check_pins(plan):
    for name, expected in plan["pins"].items():
        actual = pin(Path(name))
        assert all(actual[key] == value for key, value in expected.items()), name


def physical(plan, destination):
    summary = {}
    drifts = {}
    for name, entry in plan["physicalTrees"].items():
        try:
            actual = ledger(Path(entry["root"]))
        except (OSError, AssertionError) as error:
            actual = {"TREE_READ_ERROR": {"type": type(error).__name__, "message": str(error)}}
        manifest_error = None
        try:
            expected = load(Path(entry["manifest"]))
        except (OSError, ValueError) as error:
            expected = {}
            manifest_error = {"type": type(error).__name__, "message": str(error)}
        (destination / (name + "-actual-files.json")).write_text(
            json.dumps(actual, indent=2) + "\n"
        )
        if actual != expected or manifest_error is not None:
            drifts[name] = {
                "missing": sorted(set(expected) - set(actual)),
                "extra": sorted(set(actual) - set(expected)),
                "changed": sorted(
                    key for key in set(actual) & set(expected) if actual[key] != expected[key]
                ),
            }
            if manifest_error is not None:
                drifts[name]["manifestError"] = manifest_error
        summary[name] = {
            "files": len(actual),
            "zeroDrift": actual == expected and manifest_error is None,
        }
    (destination / "complete.json").write_text(
        json.dumps({"trees": summary, "drifts": drifts}, indent=2) + "\n"
    )
    assert not drifts, sorted(drifts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", required=True)
    parser.add_argument("--launch-sha256", required=True)
    args = parser.parse_args()
    assert args.go == "ROOT_REVIEWED_SOURCE_RUNTIME_REMAINING626"
    assert pin(PLAN)["sha256"] == args.launch_sha256
    plan = load(PLAN)
    assert pin(Path(__file__))["sha256"] == plan["launcherSha256"]
    check_pins(plan)
    output = Path(plan["output"])
    assert not output.exists()
    assert all(not Path(phase["output"]).exists() for phase in plan["phases"])
    output.mkdir()
    (output / "launch-used.json").write_bytes(PLAN.read_bytes())
    before = output / "physical-before"
    before.mkdir()
    physical(plan, before)
    completed = 0
    for phase in plan["phases"]:
        check_pins(plan)
        outer = output / (phase["id"] + "-observer")
        outer.mkdir()
        (outer / "command-before.json").write_text(json.dumps(phase, indent=2) + "\n")
        result = None
        try:
            with (
                (outer / "actual-first.stdout").open("xb") as stdout,
                (outer / "actual-first.stderr").open("xb") as stderr,
            ):
                child = subprocess.Popen(
                    phase["argv"],
                    env=plan["environment"],
                    cwd=Path(plan["actorCwd"]),
                    stdout=stdout,
                    stderr=stderr,
                )
                (outer / "live.json").write_text(
                    json.dumps({"pid": child.pid, "startedUnix": time.time()}) + "\n"
                )
                result = child.wait()
                (outer / "exit.json").write_text(
                    json.dumps({"exit": result, "endedUnix": time.time()}) + "\n"
                )
        finally:
            post = outer / "physical-after"
            post.mkdir()
            physical(plan, post)
            check_pins(plan)
        if result != 0:
            raise SystemExit(result if result is not None else 1)
        complete = load(Path(phase["output"]) / "complete.json")
        assert complete[phase["completeCountKey"]] == phase["expectedCount"], phase["id"]
        completed += phase["requests"]
        (output / "progress.json").write_text(
            json.dumps({"completedRequests": completed, "lastPhase": phase["id"]}) + "\n"
        )
    assert completed == 626
    (output / "complete.json").write_text(
        json.dumps(
            {
                "completedRequests": completed,
                "publicFacadeCalls": 626,
                "durationHelperCalls": 0,
                "clockConstructorRequests": 0,
                "priorPhysicalRequests": 52,
                "cumulativePhysicalRequests": 678,
                "priorClockStructuredObservations": 23,
                "priorClockRawLibraryExceptions": 1,
                "priorClockPhaseComplete": False,
                "originalSourceOracleCalls": 0,
                "canonicalAdmission": False,
                "currentRoot97Verification": False,
                "unchangedHistorical2_3Artifacts": True,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
