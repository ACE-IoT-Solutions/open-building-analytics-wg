"""HELD corrected-context stage launcher; full post-custody before failure."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "sensor-current-root-runtime-qualification-precall-20261218"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["context", "preflight"], required=True)
    parser.add_argument("--plan-sha256", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    raw = (HERE / "_generated/plan.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == args.plan_sha256
    plan = json.loads(raw)
    for name, row in plan["inputs"].items():
        raw = Path(name).read_bytes()
        assert len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"]
    args.out.mkdir(exist_ok=False)
    sys.path.insert(0, str(OLD))
    from custody import collect, tree

    runtime, target = Path(plan["runtimeRoot"]), Path(plan["target"])

    def physical():
        return {"original": collect(runtime), "correctedContext": tree(target / "context")}

    before = physical()
    (args.out / "physical-before.json").write_text(json.dumps(before, indent=2) + "\n")
    assert before["original"] == json.loads((runtime / "physical-baseline.json").read_bytes())
    if args.phase == "context":
        assert not target.exists()
    else:
        assert (target / "context-complete.json").is_file()
        assert before["correctedContext"] == json.loads(
            (target / "context-after.json").read_bytes()
        )
    command = plan["commands"][args.phase]
    (args.out / "launch.json").write_text(
        json.dumps(
            {"argv": command, "environment": plan["environment"], "cwd": str(HERE)}, indent=2
        )
        + "\n"
    )
    result = None
    try:
        with (args.out / "stdout").open("xb") as stdout, (args.out / "stderr").open("xb") as stderr:
            result = subprocess.run(
                command, env=plan["environment"], cwd=HERE, stdout=stdout, stderr=stderr
            )
    finally:
        after = physical()
        (args.out / "physical-after.json").write_text(json.dumps(after, indent=2) + "\n")
        inventory_errors = [row["errors"] for row in after["original"].values() if row["errors"]]
        inventory_errors += after["correctedContext"]["errors"]
        input_drift = []
        for name, row in plan["inputs"].items():
            try:
                raw = Path(name).read_bytes()
                if len(raw) != row["bytes"] or hashlib.sha256(raw).hexdigest() != row["sha256"]:
                    input_drift.append(name)
            except OSError:
                input_drift.append(name)
        summary = {
            "exit": None if result is None else result.returncode,
            "originalFourTreesUnchanged": before["original"] == after["original"],
            "correctedContextUnchanged": before["correctedContext"] == after["correctedContext"],
            "inventoryErrors": inventory_errors,
            "inputDrift": input_drift,
        }
        (args.out / "terminal.json").write_text(json.dumps(summary, indent=2) + "\n")
    assert not inventory_errors and not input_drift and summary["originalFourTreesUnchanged"]
    assert result is not None and result.returncode == 0
    if args.phase == "preflight":
        assert summary["correctedContextUnchanged"]


if __name__ == "__main__":
    main()
