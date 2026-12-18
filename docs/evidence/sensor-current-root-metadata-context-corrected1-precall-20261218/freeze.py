"""Metadata-only successor freeze; no context preparation or imports."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "sensor-current-root-runtime-qualification-precall-20261218"


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    prior = json.loads((OLD / "_generated/plan.json").read_bytes())
    inputs = dict(prior["inputs"])
    runtime = Path(prior["target"])
    for path in [
        OLD / "_generated/plan.json",
        OLD / "_generated/launches.json",
        runtime / "physical-baseline.json",
        runtime / "wheel-payload.json",
        runtime / "sdist-payload.json",
        runtime / "manufacture-complete.json",
        Path("/tmp/oba-current-root-source-runtime-preflight-outer-first-20261218/terminal.json"),
        Path("/tmp/oba-current-root-source-runtime-preflight-outer-first-20261218/stderr"),
        Path("/tmp/oba-current-root-preflight-preservation-source-review-20261218/receipt.json"),
        Path(
            "/tmp/oba-current-root-preflight-preservation-source-review-20261218/missing-preservation-pins.json"
        ),
        *sorted(HERE.glob("*.py")),
        *[
            HERE / "_generated" / name
            for name in [
                "additions.json",
                "metadata-read-closure.json",
                "build-input-paths.json",
                "closure-receipt.json",
            ]
        ],
    ]:
        inputs[str(path)] = pin(path)
    for name, row in inputs.items():
        assert pin(Path(name)) == row
    for path in HERE.glob("*.py"):
        compile(path.read_bytes(), str(path), "exec")
    plan = {
        "status": "SOURCE_ONLY_CONTEXT_AND_IMPORT_SEPARATELY_HELD",
        "rootHead": prior["rootHead"],
        "target": "/tmp/oba-current-root-source-runtime-metadata-corrected1-first-20261218",
        "runtimeRoot": str(runtime),
        "environment": prior["environment"],
        "consumers": prior["consumers"],
        "optional": prior["optional"],
        "inputs": inputs,
        "commands": {
            "context": [
                prior["python"],
                "-P",
                "-S",
                "-B",
                str(HERE / "prepare_context.py"),
                "--go",
                "ROOT_REVIEWED_CORRECTED_CONTEXT_PREPARATION_ONLY",
            ],
            "preflight": [
                prior["python"],
                "-P",
                "-S",
                "-B",
                str(HERE / "preflight.py"),
                "--go",
                "ROOT_REVIEWED_CORRECTED_IMPORT_METADATA_ONLY",
            ],
        },
        "installAttribution": "Literal copies of first manufacture's installed bytes/metadata, not new installs",
        "scientificCalls": "HOLD",
    }
    raw = (json.dumps(plan, indent=2) + "\n").encode()
    (HERE / "_generated/plan.json").write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    launches = {
        "status": "UNEXECUTED_REQUIRES_ROOT_REVIEW_AND_SEPARATE_GO",
        "planSha256": digest,
        "environment": prior["environment"],
        "commands": {
            phase: [
                prior["python"],
                "-P",
                "-S",
                "-B",
                str(HERE / "execute_phase.py"),
                "--phase",
                phase,
                "--plan-sha256",
                digest,
                "--out",
                f"/tmp/oba-current-root-source-runtime-corrected1-{phase}-outer-first-20261218",
            ]
            for phase in ["context", "preflight"]
        },
    }
    (HERE / "_generated/launches.json").write_text(json.dumps(launches, indent=2) + "\n")
    print(json.dumps({"plan": digest, "launches": pin(HERE / "_generated/launches.json")}))


if __name__ == "__main__":
    main()
