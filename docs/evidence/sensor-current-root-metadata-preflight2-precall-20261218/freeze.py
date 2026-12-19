"""Metadata-only path-spelling observer successor freeze."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "sensor-current-root-metadata-context-corrected1-precall-20261218"


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    plan = json.loads((OLD / "_generated/plan.json").read_bytes())
    for path in [
        OLD / "_generated/plan.json",
        OLD / "_generated/launches.json",
        *sorted(HERE.glob("*.py")),
    ]:
        plan["inputs"][str(path)] = pin(path)
    for name, expected in plan["inputs"].items():
        assert pin(Path(name)) == expected
    for path in HERE.glob("*.py"):
        compile(path.read_bytes(), str(path), "exec")
    python = plan["commands"]["preflight"][0]
    plan["commands"] = {
        "preflight": [
            python,
            "-P",
            "-S",
            "-B",
            str(HERE / "preflight.py"),
            "--go",
            "ROOT_REVIEWED_PREFLIGHT2_IMPORT_METADATA_ONLY",
        ]
    }
    plan["status"] = "FROZEN_OBSERVER_PATH_ONLY_SUCCESSOR_ONE_IMPORT_METADATA_GO"
    raw = (json.dumps(plan, indent=2) + "\n").encode()
    (HERE / "_generated/plan.json").write_bytes(raw)
    sha = hashlib.sha256(raw).hexdigest()
    launch = {
        "planSha256": sha,
        "environment": plan["environment"],
        "command": [
            python,
            "-P",
            "-S",
            "-B",
            str(HERE / "execute_phase.py"),
            "--phase",
            "preflight",
            "--plan-sha256",
            sha,
            "--out",
            "/tmp/oba-current-root-source-runtime-preflight2-outer-first-20261218",
        ],
    }
    (HERE / "_generated/launch.json").write_text(json.dumps(launch, indent=2) + "\n")
    print(
        json.dumps(
            {
                "plan": sha,
                "launch": pin(HERE / "_generated/launch.json"),
                "observer": pin(HERE / "preflight.py"),
            }
        )
    )


if __name__ == "__main__":
    main()
