"""HELD one real installed consumer; record all five custody trees before failure."""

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
    parser.add_argument(
        "--selector", choices=["normal", "szvav", "oa1", "chw1", "cw3"], required=True
    )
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

    def physical():
        return {
            "original": collect(Path(plan["runtimeRoot"])),
            "correctedContext": tree(Path(plan["context"])),
        }

    before = physical()
    (args.out / "physical-before.json").write_text(json.dumps(before, indent=2) + "\n")
    assert before["original"] == json.loads(
        (Path(plan["runtimeRoot"]) / "physical-baseline.json").read_bytes()
    )
    assert before["correctedContext"] == json.loads(Path(plan["contextBaseline"]).read_bytes())
    assert json.loads(Path(plan["metadataComplete"]).read_bytes())["scientificEvaluations"] == 0
    target = Path(plan["target"])
    target.mkdir(exist_ok=True)
    assert not (target / ("actual-" + args.selector + "-first")).exists()
    command = plan["commands"][args.selector]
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
        errors = [row["errors"] for row in after["original"].values() if row["errors"]]
        errors += after["correctedContext"]["errors"]
        drift = []
        for name, row in plan["inputs"].items():
            try:
                raw = Path(name).read_bytes()
                if len(raw) != row["bytes"] or hashlib.sha256(raw).hexdigest() != row["sha256"]:
                    drift.append(name)
            except OSError:
                drift.append(name)
        summary = {
            "exit": None if result is None else result.returncode,
            "fiveTreesUnchanged": before == after,
            "inventoryErrors": errors,
            "inputDrift": drift,
        }
        (args.out / "terminal.json").write_text(json.dumps(summary, indent=2) + "\n")
    assert not errors and not drift and before == after
    assert result is not None and result.returncode == 0


if __name__ == "__main__":
    main()
