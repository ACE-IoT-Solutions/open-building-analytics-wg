"""Source-only namespace metadata and held profile successor freeze."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "sensor-current-root-consumer-precall-20261218"


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    plan = json.loads((OLD / "_generated/plan.json").read_bytes())
    for path in [
        OLD / "_generated/plan.json",
        OLD / "_generated/launch.json",
        *sorted(HERE.glob("*.py")),
    ]:
        plan["inputs"][str(path)] = pin(path)
    for name, row in plan["inputs"].items():
        assert pin(Path(name)) == row
    for path in HERE.glob("*.py"):
        compile(path.read_bytes(), str(path), "exec")
    python = plan["commands"]["normal"][0]
    plan["status"] = "SOURCE_ONLY_NAMESPACE_IMPORT_AND_PROFILES_ALL_HELD"
    plan["target"] = "/tmp/oba-current-root-authenticated-profiles-origin-fixed-first-20261218"
    plan["namespaceOutput"] = "/tmp/oba-current-root-namespace-origins-first-20261218"
    plan["commands"] = {
        name: [
            python,
            "-P",
            "-S",
            "-B",
            str(HERE / "consumer_observer.py"),
            "--selector",
            name,
            "--go",
            "ROOT_REVIEWED_NAMESPACE_FIXED_PROFILE",
        ]
        for name in ["szvav", "oa1", "chw1", "cw3"]
    }
    plan["commands"]["namespace"] = [
        python,
        "-P",
        "-S",
        "-B",
        str(HERE / "namespace_metadata.py"),
        "--go",
        "ROOT_REVIEWED_NAMESPACE_IMPORT_METADATA_ONLY",
    ]
    raw = (json.dumps(plan, indent=2) + "\n").encode()
    (HERE / "_generated/plan.json").write_bytes(raw)
    sha = hashlib.sha256(raw).hexdigest()
    launch = {
        "status": "ALL_UNEXECUTED_REQUIRES_ROOT_REVIEW_AND_GO",
        "planSha256": sha,
        "environment": plan["environment"],
        "commands": {
            name: [
                python,
                "-P",
                "-S",
                "-B",
                str(
                    HERE
                    / ("execute_namespace.py" if name == "namespace" else "execute_consumer.py")
                ),
                "--selector",
                name,
                "--plan-sha256",
                sha,
                "--out",
                f"/tmp/oba-current-root-origin-fixed-{name}-outer-first-20261218",
            ]
            for name in ["namespace", "szvav", "oa1", "chw1", "cw3"]
        },
    }
    (HERE / "_generated/launch.json").write_text(json.dumps(launch, indent=2) + "\n")
    print(json.dumps({"plan": sha, "launch": pin(HERE / "_generated/launch.json")}))


if __name__ == "__main__":
    main()
