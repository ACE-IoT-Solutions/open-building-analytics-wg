"""Metadata-only closure/command freezer. Never imports observer/Source targets."""

from pathlib import Path
import ast
import hashlib
import importlib.util
import json
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def write(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2) + "\n")


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    for path in ROOT.glob("*.py"):
        ast.parse(path.read_text())
    spec = importlib.util.spec_from_file_location(
        "oba_source40_freeze_custody", ROOT / "observer_custody.py"
    )
    custody = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(custody)
    assert not (ROOT / "first").exists() and not (ROOT / "launch-before.json").exists()
    source_head = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=custody.ROOT,
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    ).stdout.strip()
    assert source_head == "52f159fc15071738b0f0cfca5eeae7f4f2adb11a"
    snapshots = custody.observe_all()
    write(ROOT / "input-snapshots.json", snapshots)
    raw_plan = (ROOT / "PLAN.json").read_bytes()
    plan = json.loads(raw_plan)
    assert len(plan["cases"]) == 40
    assert (
        hashlib.sha256(Path(plan["controlsPath"]).read_bytes()).hexdigest()
        == plan["controlsSha256"]
    )
    original_command = Path(
        "/tmp/oba-openfdd-sensor-reference-first-20261217/pandas-source-plus-dynamic1-first-command.json"
    )
    environment = dict(json.loads(original_command.read_bytes())["env"])
    assert not any(k in environment for k in ("PYTHONINTMAXSTRDIGITS", "PYTHONPATH", "PYTHONHOME"))
    tmp = ROOT / "tmp"
    tmp.mkdir(exist_ok=False)
    environment["TMPDIR"] = str(tmp) + "/"
    argv = [
        str(custody.PYTHON_ROOT / "bin/python3.13"),
        "-P",
        "-S",
        "-B",
        str(ROOT / "actor.py"),
        "--go",
        "ROOT_REVIEWED_SOURCE_JSON_COMPONENT40_ONLY",
    ]
    paths = [p for p in sorted(ROOT.rglob("*")) if p.is_file()]
    pins = {p.relative_to(ROOT).as_posix(): custody.sha(p) for p in paths}
    launch = {
        "status": "UNEXECUTED; source/actor/closure review and separate Root GO required",
        "epoch": "NEW_PROSPECTIVE_SOURCE_JSON_COMPONENT40",
        "source52Unchanged": source_head,
        "planSha256": hashlib.sha256(raw_plan).hexdigest(),
        "argv": argv,
        "environment": environment,
        "pins": pins,
        "platform": list(os.uname()),
        "launchCommand": [
            str(Path(sys.executable).resolve()),
            "-I",
            "-S",
            "-B",
            str(ROOT / "launch.py"),
        ],
        "scope": "component observer only, no FDDengine/old124/candidate/native/compiler/probes in preparation",
        "runtimePolicy": "Actual future post-import getter selects conditional cases; no setter/disabled policy assumption/history restamp",
        "firstMustBeAbsent": str(ROOT / "first"),
        "ownedEmptyTmp": str(tmp),
    }
    write(ROOT / "launch-before.json", launch)
    counts = {
        name: len(value.get("inventory", value.get("interpreterTree", value)).get("files", []))
        for name, value in snapshots.items()
        if name
        in (
            "originalSourceUnchanged",
            "dependenciesUnchanged",
            "originalActorsUnchanged",
            "interpreterRuntimeUnchanged",
        )
    }
    result = {
        "status": "CLOSED_SOURCE_ONLY_NO_TARGET_EXECUTION",
        "launchSha256": custody.sha(ROOT / "launch-before.json"),
        "launchCommand": launch["launchCommand"],
        "cases": 40,
        "counts": counts,
        "pins": len(pins),
        "postGuardCount": 7,
        "sourceEdits": 0,
        "targetControlCalls": 0,
        "runtimeCopiesOrInstalls": 0,
        "currentSource52": source_head,
        "futureContextOnly": True,
    }
    write(ROOT / "preparation-receipt.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
