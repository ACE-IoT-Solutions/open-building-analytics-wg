"""Data-only current-package proposal freeze. No build/import/install/evaluation."""

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "sensor-python-source-runtime-prototype-20261218/_generated"
TARGET = Path("/tmp/oba-current-root-source-runtime-first-20261218")


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def load(path):
    return json.loads(path.read_bytes())


def main():
    inputs = {}

    def keep(path):
        path = Path(path)
        inputs[str(path)] = pin(path)
        return str(path)

    inventory = load(HERE / "_generated/inventory-receipt.json")
    distributions = load(BASE / "runtime-distributions.json")
    native = [row["name"] for row in distributions if row["origin"] == "retained-native"]
    assert len(native) == 15
    source = load(BASE / "construction-before.json")
    python = source["constructionCommand"][0]
    keep(python)
    uv = "/opt/homebrew/bin/uv"
    keep(Path(uv).resolve())
    acq = Path("/tmp/oba-sensor-source-runtime-wheel-acquisition-first-20261218")
    wheels = load(acq / "download-complete.json")["artifacts"]
    assert len(wheels) == 4
    for row in wheels:
        assert pin(Path(row["path"])) == {key: row[key] for key in ("bytes", "sha256")}
        keep(row["path"])
    keep(acq / "projection-complete.json")
    keep(acq / "post-custody.json")
    tools = Path("/tmp/oba-sensor-duration-default-artifact-corrected1-20261218")
    original_tools = tools / "tool-MANIFEST.json"
    keep(original_tools)
    flat_tools = {}
    for distribution, record in load(original_tools).items():
        for name, expected in record["files"].items():
            path = tools / "tools" / name
            assert path.is_file() and not path.is_symlink(), str(path)
            assert pin(path) == expected, str(path)
            assert name not in flat_tools
            flat_tools[name] = {
                **expected,
                "mode": path.stat().st_mode & 0o777,
                "distribution": distribution,
                "version": record["version"],
            }
    flat_path = HERE / "_generated/tools-flat.json"
    flat_path.write_text(json.dumps(flat_tools, indent=2) + "\n")
    for name in [
        "source-files.json",
        "optional-presence.json",
        "expected-membership.json",
        "inventory-receipt.json",
    ]:
        keep(HERE / "_generated" / name)
    for path in HERE.glob("*.py"):
        compile(path.read_bytes(), str(path), "exec")
        keep(path)
    members = load(HERE / "_generated/expected-membership.json")
    selectors = [
        ("normal", "conformance/results/python.json", None),
        ("szvav", "conformance/profile-results/szvav-python.json", "oba-unitary-szvav-json-v1"),
        (
            "oa1",
            "conformance/profile-results/oa1-python.json",
            "openfdd-minimum-oa-postgres-16b34032-v1",
        ),
        (
            "chw1",
            "conformance/profile-results/chw1-python.json",
            "openfdd-chw-low-dt-postgres-16b34032-v1",
        ),
        (
            "cw3",
            "conformance/profile-results/cw3-python.json",
            "openfdd-condenser-water-pandas-16b34032-v1",
        ),
    ]
    consumers = {
        name: {
            "profileId": profile,
            "membership": members[path]["membership"],
            "priorDigest": members[path]["corpusDigest"],
            "cases": members[path]["count"],
            "rules": members[path]["rules"],
        }
        for name, path, profile in selectors
    }
    env = {
        **source["environmentForLaterFreshProcesses"],
        "PYTHONTZPATH": str(TARGET / "owned-tzif"),
        "TMPDIR": str(TARGET / "tmp"),
        "UV_CACHE_DIR": str(TARGET / "uv-cache"),
    }
    plan = {
        "status": "SOURCE_ONLY_ALL_BUILD_IMPORT_INSTALL_EVALUATION_HELD",
        "target": str(TARGET),
        "rootHead": inventory["rootHead"],
        "contextInventoryScope": "PHYSICAL_CONTEXT_CUSTODY_NOT_SCIENTIFIC_INPUT_IDENTITY",
        "scientificIdentity": "Unchanged canonical corpus_digest/profile_digest only",
        "python": python,
        "uv": str(Path(uv).resolve()),
        "environment": env,
        "native15": native,
        "wheels": wheels,
        "runtimeFiles": keep(BASE / "runtime-files.json"),
        "tools": str(tools / "tools"),
        "toolsManifest": keep(flat_path),
        "originalToolsManifest": str(original_tools),
        "data": "/tmp/oba-sensor-native-source-runtime-prototype-first-20261218/owned-tzif",
        "dataManifest": keep(
            Path(
                "/tmp/oba-sensor-native-source-runtime-construction-observer-first-20261218/data-files-after.json"
            )
        ),
        "optional": ["pytz", "pyarrow", "bottleneck", "numexpr", "numba"],
        "consumers": consumers,
        "inputs": inputs,
        "noSharedEnvironmentOrLockMutation": True,
        "reportContext": "Prospective Source4 runtime on current code/current unchanged lock; not production adoption or report promotion",
    }
    commands = {
        "manufacture": [
            python,
            "-P",
            "-S",
            "-B",
            str(HERE / "manufacture.py"),
            "--go",
            "ROOT_REVIEWED_CURRENT_ROOT_BUILD_INSTALL_ONLY",
        ],
        "preflight": [
            python,
            "-P",
            "-S",
            "-B",
            str(HERE / "preflight.py"),
            "--go",
            "ROOT_REVIEWED_CURRENT_ROOT_IMPORT_METADATA_ONLY",
        ],
        "consumers": [
            [
                python,
                "-P",
                "-S",
                "-B",
                str(HERE / "consumer_observer.py"),
                "--selector",
                name,
                "--go",
                "ROOT_REVIEWED_CURRENT_ROOT_CONSUMER",
            ]
            for name, _, _ in selectors
        ],
    }
    plan["stageCommands"] = {key: commands[key] for key in ["manufacture", "preflight"]}
    (HERE / "_generated/plan.json").write_text(json.dumps(plan, indent=2) + "\n")
    (HERE / "_generated/commands.json").write_text(
        json.dumps(
            {
                "environment": env,
                "commands": commands,
                "allUnexecuted": True,
                "evaluationRequests": 3846,
            },
            indent=2,
        )
        + "\n"
    )
    print(
        json.dumps(
            {
                "rootHead": inventory["rootHead"],
                "normal": 3405,
                "profiles": 441,
                "optionalDifference": "pytz2025.2 present only in proposed context",
                "execution": "HELD",
            }
        )
    )


if __name__ == "__main__":
    main()
