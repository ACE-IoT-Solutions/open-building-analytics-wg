"""Saved/JSON-only continuation freeze; no actors or scientific libraries imported."""

import difflib
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).parent
OLD = HERE.parent / "sensor-python-source-runtime-campaign-precall-20261218"
PRIOR = Path("/tmp/oba-sensor-native-source-runtime-campaign-first-20261218")
OUTER = Path("/tmp/oba-sensor-native-source-runtime-campaign-outer-first-20261218")
OUTPUT = Path("/tmp/oba-sensor-native-source-runtime-campaign-continuation1-20261218")


def load(path):
    return json.loads(path.read_bytes())


def pin(path):
    assert path.is_file() and not path.is_symlink(), str(path)
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parent_path = OLD / "_generated/launch-before.json"
    assert (
        pin(parent_path)["sha256"]
        == "f6f16d285eb57089182621ca36516030329d0673b7bb54564eb21c1719a22dd2"
    )
    parent = load(parent_path)
    assert load(OUTER / "exit.json")["exit"] == 1
    assert load(PRIOR / "progress.json") == {"completedRequests": 28, "lastPhase": "duration"}
    clock = PRIOR / "clock"
    observations = [
        json.loads(line) for line in (clock / "actual-first.jsonl").read_text().splitlines()
    ]
    assert len(observations) == 23 and observations[-1]["id"] == "grammar-7"
    assert load(clock / "progress.json") == {"completed": 23}
    assert not (clock / "complete.json").exists()
    assert not (clock / "grammar-8/actual-first.json").exists()
    assert not (clock / "grammar-8/actual-storage.bin").exists()
    error = PRIOR / "clock-observer/actual-first.stderr"
    trace = error.read_text()
    assert "pandas._libs.tslibs.timezones.get_dst_info" in trace
    assert trace.rstrip().endswith(
        "AttributeError: 'NoneType' object has no attribute 'total_seconds'"
    )
    assert load(PRIOR / "clock-observer/exit.json")["exit"] == 1
    assert (
        load(clock / "grammar-8/request.json")["sourceTimezone"]
        == "dateutil/EST5EDT,M3.2.0,M11.1.0"
    )
    assert load(PRIOR / "metadata-unregistered-default/complete.json")["controls"] == 8
    assert load(PRIOR / "metadata-registered-positive/complete.json")["controls"] == 12
    assert load(PRIOR / "duration/complete.json")["observations"] == 160
    pins = dict(parent["pins"])
    references = [
        parent_path,
        OLD / "run_reviewed.py",
        OUTER / "launch-before.json",
        OUTER / "exit.json",
        PRIOR / "launch-used.json",
        PRIOR / "progress.json",
        clock / "actual-first.jsonl",
        clock / "progress.json",
        clock / "grammar-8/request.json",
        clock / "grammar-8/input.bin",
        error,
        PRIOR / "clock-observer/exit.json",
    ]
    for phase in parent["phases"][:4]:
        path = Path(phase["output"])
        references += [path / "actual-first.jsonl"]
        if phase["id"] != "clock":
            references += [path / "complete.json"]
        physical = PRIOR / (phase["id"] + "-observer/physical-after")
        summary = load(physical / "complete.json")
        assert not summary["drifts"] and len(summary["trees"]) == 7
        assert all(row["zeroDrift"] for row in summary["trees"].values())
        references += list(physical.glob("*.json"))
    for path in references:
        pins[str(path)] = pin(path)
    derivative = {
        "scope": "SAVED_ONLY_TRACEBACK_INDEX_NOT_A_FABRICATED_ACTOR_RESULT",
        "caseId": "grammar-8",
        "classification": "DISCOVERY_ONLY_LIBRARY_EXCEPTION",
        "rawTraceback": {"path": str(error), **pin(error)},
        "traceTypeName": "AttributeError",
        "traceMessage": "'NoneType' object has no attribute 'total_seconds'",
        "locationFromTrace": "pandas._libs.tslibs.timezones.get_dst_info",
        "structuredActorResultExists": False,
        "returnedConstructorStorageExists": False,
        "clockPhaseComplete": False,
        "clockAttempts": 24,
        "structuredClockObservations": 23,
        "priorTotalAttemptedRequests": 52,
        "priorStructuredRecords": 51,
        "sourceOracleCalls": 0,
        "scientificMismatchInferred": False,
    }
    generated = HERE / "_generated"
    derivative_path = generated / "prior-discovery-trace-index.json"
    derivative_path.write_text(json.dumps(derivative, indent=2) + "\n")
    pins[str(derivative_path)] = pin(derivative_path)
    pins[str(HERE / "freeze.py")] = pin(HERE / "freeze.py")
    phases = []
    for phase in parent["phases"][4:]:
        assert not Path(phase["output"]).exists(), phase["id"]
        selected = dict(phase)
        selected["argv"] = list(phase["argv"])
        selected["output"] = str(OUTPUT / phase["id"])
        selected["argv"][selected["argv"].index("--out") + 1] = selected["output"]
        phases.append(selected)
    assert [p["id"] for p in phases] == [
        "static",
        "atomic",
        "json-text",
        "json-bytes",
        "csv-text",
        "csv-bytes",
    ]
    assert sum(p["requests"] for p in phases) == 626
    assert not OUTPUT.exists()
    plan = {
        **parent,
        "scope": "UNEXECUTED_REMAINING626_ONLY_NO_PREFIX_OR_CLOCK_REPLAY",
        "output": str(OUTPUT),
        "actorCwd": str(OLD),
        "pins": pins,
        "phases": phases,
        "launcherSha256": pin(HERE / "run_reviewed.py")["sha256"],
        "totalPlannedRequests": 626,
        "priorAttemptedRequests": 52,
        "priorClockPhaseComplete": False,
    }
    launch = generated / "launch-before.json"
    launch.write_text(json.dumps(plan, indent=2) + "\n")
    (HERE / "run-command.json").write_text(
        json.dumps(
            {
                "status": "UNEXECUTED_REQUIRES_ROOT_GO",
                "argv": [
                    parent["phases"][0]["argv"][0],
                    "-P",
                    "-S",
                    "-B",
                    str(HERE / "run_reviewed.py"),
                    "--go",
                    "ROOT_REVIEWED_SOURCE_RUNTIME_REMAINING626",
                    "--launch-sha256",
                    pin(launch)["sha256"],
                ],
                "environment": parent["environment"],
            },
            indent=2,
        )
        + "\n"
    )
    (generated / "runner.patch").write_text(
        "".join(
            difflib.unified_diff(
                (OLD / "run_reviewed.py").read_text().splitlines(True),
                (HERE / "run_reviewed.py").read_text().splitlines(True),
                fromfile="reviewed678/run_reviewed.py",
                tofile="remaining626/run_reviewed.py",
            )
        )
    )
    print(
        json.dumps(
            {
                "remaining": 626,
                "priorAttempted": 52,
                "phases": len(phases),
                "inputPins": len(pins),
                "actorsChanged": False,
                "execution": "HELD",
            }
        )
    )


if __name__ == "__main__":
    main()
