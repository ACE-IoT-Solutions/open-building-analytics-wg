"""HELD one component process; exact source/runtime custody and true terminal exit."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def runtime(root, expected):
    actual, drift = {}, []
    for name, row in expected.items():
        path = root / name
        try:
            value = {"mode": path.lstat().st_mode & 0o777}
            if row["kind"] == "symlink":
                value.update(kind="symlink", linkTarget=str(path.readlink()))
                target = (path.parent / path.readlink()).resolve()
                assert target.is_relative_to(root.resolve())
                wanted = {key: row[key] for key in ["mode", "kind", "linkTarget"]}
            else:
                assert path.is_file() and not path.is_symlink()
                value.update(kind="file", **pin(path))
                wanted = {key: row[key] for key in ["mode", "kind", "bytes", "sha256"]}
            actual[name] = value
            if value != wanted:
                drift.append(name)
        except (OSError, AssertionError) as error:
            actual[name] = {"error": type(error).__name__}
            drift.append(name)
    return actual, drift


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", required=True)
    parser.add_argument("--plan-sha256", required=True)
    args = parser.parse_args()
    assert args.go == "ROOT_REVIEWED_TEXT_COMPONENT_ONLY"
    raw = (HERE / "_generated/plan.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == args.plan_sha256
    plan = json.loads(raw)
    out = Path(plan["outerOutput"])
    out.mkdir(exist_ok=False)
    assert not Path(plan["output"]).exists()
    for name, row in plan["inputs"].items():
        assert pin(Path(name)) == row
    ledger = json.loads(Path(plan["runtimeLedger"]).read_bytes())
    before, drift = runtime(Path(plan["runtimeRoot"]), ledger)
    (out / "runtime-before.json").write_text(json.dumps(before, indent=2) + "\n")
    assert not drift
    command = [
        plan["python"],
        "-P",
        "-S",
        "-B",
        str(HERE / "actor.py"),
        "--go",
        "ROOT_REVIEWED_TEXT_COMPONENT_9_PLUS_2_ONLY",
        "--plan-sha256",
        args.plan_sha256,
    ]
    (out / "launch.json").write_text(
        json.dumps(
            {"argv": command, "environment": plan["environment"], "cwd": str(HERE)}, indent=2
        )
        + "\n"
    )
    result = None
    try:
        with (out / "stdout").open("xb") as stdout, (out / "stderr").open("xb") as stderr:
            result = subprocess.run(
                command, env=plan["environment"], cwd=HERE, stdout=stdout, stderr=stderr
            )
    finally:
        after, drift = runtime(Path(plan["runtimeRoot"]), ledger)
        (out / "runtime-after.json").write_text(json.dumps(after, indent=2) + "\n")
        input_drift = []
        for name, row in plan["inputs"].items():
            try:
                if pin(Path(name)) != row:
                    input_drift.append(name)
            except OSError:
                input_drift.append(name)
        (out / "terminal.json").write_text(
            json.dumps(
                {
                    "exit": None if result is None else result.returncode,
                    "runtimeDrift": drift,
                    "inputDrift": input_drift,
                },
                indent=2,
            )
            + "\n"
        )
    assert not drift and not input_drift
    assert result is not None and result.returncode == 0


if __name__ == "__main__":
    main()
