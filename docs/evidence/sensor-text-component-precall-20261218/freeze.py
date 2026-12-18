"""Source/control/runtime metadata freeze only; never load or call the components."""

import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRIMARY = HERE.parents[2]
WIRING = HERE.parent / "sensor-integer-owner-wiring-source-20261218"
COMPONENTS = PRIMARY / "packages/python/src/open_building_analytics/sensor_sweeps"
HELD = {"datetime-huge-tick-parse-before-bound", "tag-leading-zero"}
AUXILIARY = {"finite-wrong-list", "invalid-series-id-integer"}


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    generated = HERE / "_generated"
    generated.mkdir(exist_ok=True)
    inputs = {}

    def keep(path):
        path = Path(path)
        inputs[str(path)] = pin(path)
        return str(path)

    controls = [
        WIRING / "_generated/metadata-hand-controls.json",
        WIRING / "_generated/static-message-hand-controls.json",
    ]
    partition = []
    for path in controls:
        keep(path)
        for row in json.loads(path.read_bytes())["cases"]:
            scope = (
                "HELD_WIRE_CARRIER_CLOCK"
                if row["id"] in HELD
                else "AUXILIARY_MESSAGE_SPELLING_NOT_VALIDATOR"
                if row["id"] in AUXILIARY
                else "ACTUAL_TEXT_OWNER"
            )
            partition.append({"id": row["id"], "scope": scope, "originalControlFile": str(path)})
    assert len(partition) == len({row["id"] for row in partition}) == 13
    assert sum(row["scope"] == "ACTUAL_TEXT_OWNER" for row in partition) == 9
    portable = Path("/tmp/oba-current-root-authenticated-runtime-portable-first-20261218")
    manifest = json.loads((portable / "MANIFEST.json").read_bytes())
    assert (
        pin(portable / "MANIFEST.json")["sha256"]
        == "6768e33acd88cd3d14b83c45630e461decdeaabe92c39f6a9daeb12bb3a81455"
    )
    runtime = {
        name.removeprefix("python-runtime/"): row
        for name, row in manifest["members"].items()
        if name.startswith("python-runtime/")
    }
    runtime_path = generated / "runtime-files.json"
    runtime_path.write_text(json.dumps(runtime, indent=2) + "\n")
    previous = json.loads(
        (
            HERE.parent
            / "sensor-current-root-namespace-origin-precall-20261218/_generated/plan.json"
        ).read_bytes()
    )
    env = previous["environment"]
    components = {name: keep(COMPONENTS / (name + ".py")) for name in ["integers", "text"]}
    for path in [
        *sorted(HERE.glob("*.py")),
        WIRING / "_generated/before.json",
        WIRING / "_generated/source-receipt.json",
        portable / "receipt.json",
        runtime_path,
    ]:
        keep(path)
    for path in HERE.glob("*.py"):
        compile(path.read_bytes(), str(path), "exec")
    # Confirm global resource setters are absent from exact component source ASTs.
    for path in components.values():
        tree = ast.parse(Path(path).read_bytes())
        assert not any(
            isinstance(node, ast.Call)
            and ast.unparse(node.func).endswith(("set_int_max_str_digits", "setrecursionlimit"))
            for node in ast.walk(tree)
        )
    plan = {
        "status": "UNEXECUTED_COMPONENT_ONLY_REQUIRES_ROOT_REVIEW_GO",
        "sourceCheckpoint": "7dec86729",
        "components": components,
        "controls": list(map(str, controls)),
        "partition": partition,
        "inputs": inputs,
        "python": "/Users/acedrew/.local/share/uv/python/cpython-3.13.14-macos-aarch64-none/bin/python3.13",
        "runtimeRoot": "/Users/acedrew/.local/share/uv/python/cpython-3.13.14-macos-aarch64-none",
        "runtimeLedger": str(runtime_path),
        "runtimeScope": "Complete retained stdlib interpreter distribution physical custody, not a scientific-input digest",
        "environment": env,
        "integerLimit": 4300,
        "output": "/tmp/oba-sensor-text-components-first-20261218",
        "outerOutput": "/tmp/oba-sensor-text-components-outer-first-20261218",
        "depthParity": "UNRESOLVED_NO_RECURSION_PROBES_OR_NEW_DEPTH_POLICY",
        "executionScopes": {
            "actualText": 9,
            "auxiliarySpelling": 2,
            "heldCarrierClock": 2,
            "sdkOrScientificCalls": 0,
        },
    }
    raw = (json.dumps(plan, indent=2) + "\n").encode()
    (generated / "plan.json").write_bytes(raw)
    sha = hashlib.sha256(raw).hexdigest()
    launch = {
        "status": "UNEXECUTED",
        "planSha256": sha,
        "environment": env,
        "argv": [
            plan["python"],
            "-P",
            "-S",
            "-B",
            str(HERE / "run_reviewed.py"),
            "--go",
            "ROOT_REVIEWED_TEXT_COMPONENT_ONLY",
            "--plan-sha256",
            sha,
        ],
    }
    (generated / "launch.json").write_text(json.dumps(launch, indent=2) + "\n")
    print(
        json.dumps(
            {"plan": sha, "launch": pin(generated / "launch.json"), "runtimeMembers": len(runtime)}
        )
    )


if __name__ == "__main__":
    main()
