"""Held build/import-only launcher with true exits and full physical post-custody."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["manufacture", "preflight"], required=True)
    parser.add_argument("--plan-sha256", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    raw = (HERE / "_generated/plan.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == args.plan_sha256
    plan = json.loads(raw)
    args.out.mkdir(exist_ok=False)
    sys.path.insert(0, str(HERE))
    from custody import collect

    for filename, expected in plan["inputs"].items():
        data = Path(filename).read_bytes()
        assert len(data) == expected["bytes"]
        assert hashlib.sha256(data).hexdigest() == expected["sha256"], filename
    target = Path(plan["target"])
    before = collect(target)
    (args.out / "physical-before.json").write_text(json.dumps(before, indent=2) + "\n")
    if args.phase == "manufacture":
        assert not target.exists()
    else:
        assert (target / "manufacture-complete.json").is_file()
        baseline = json.loads((target / "physical-baseline.json").read_bytes())
        assert before == baseline
    command = plan["stageCommands"][args.phase]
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
        # Read ALL trees before any drift assertion, including on child failure.
        after = collect(target)
        (args.out / "physical-after.json").write_text(json.dumps(after, indent=2) + "\n")
        drift = [name for name in before if before[name] != after[name]]
        summary = {
            "exit": None if result is None else result.returncode,
            "phase": args.phase,
            "allFourTreesCollected": True,
            "changedTrees": drift,
            "expectedConstructionChanges": args.phase == "manufacture",
            "inventoryErrors": {
                name: row["errors"] for name, row in after.items() if row["errors"]
            },
        }
        (args.out / "terminal.json").write_text(json.dumps(summary, indent=2) + "\n")
    assert not summary["inventoryErrors"]
    assert result is not None and result.returncode == 0
    if args.phase == "preflight":
        assert not drift
    for filename, expected in plan["inputs"].items():
        data = Path(filename).read_bytes()
        assert len(data) == expected["bytes"]
        assert hashlib.sha256(data).hexdigest() == expected["sha256"], filename


if __name__ == "__main__":
    main()
