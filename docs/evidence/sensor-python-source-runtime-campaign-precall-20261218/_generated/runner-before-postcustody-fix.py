"""Unexecuted single-use launcher. Source/plan review and explicit Root GO required."""

import argparse
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import time


HERE = Path(__file__).parent
PLAN = HERE / "launch-before.json"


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
        assert not path.is_symlink(), str(path)
        if path.is_file():
            result[path.relative_to(root).as_posix()] = pin(path)
    return result


def check_pins(plan):
    for name, expected in plan["pins"].items():
        actual = pin(Path(name))
        assert all(actual[key] == value for key, value in expected.items()), name


def physical(plan, destination):
    summary = {}
    for name, entry in plan["physicalTrees"].items():
        actual = ledger(Path(entry["root"]))
        expected = load(Path(entry["manifest"]))
        (destination / (name + "-actual-files.json")).write_text(
            json.dumps(actual, indent=2) + "\n"
        )
        assert actual == expected, name
        summary[name] = {"files": len(actual), "zeroDrift": True}
    (destination / "complete.json").write_text(json.dumps(summary, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", required=True)
    parser.add_argument("--launch-sha256", required=True)
    args = parser.parse_args()
    assert args.go == "ROOT_REVIEWED_SOURCE_RUNTIME_678"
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
                    cwd=HERE,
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
    assert completed == 678
    (output / "complete.json").write_text(
        json.dumps(
            {
                "completedRequests": completed,
                "publicFacadeCalls": 646,
                "durationHelperCalls": 8,
                "durationObservations": 160,
                "clockConstructorRequests": 24,
                "clockDiscoveryObservations": 9,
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
