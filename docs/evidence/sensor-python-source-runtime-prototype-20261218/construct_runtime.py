"""UNEXECUTED isolated runtime construction; explicit Root token required.

Copies authenticated installed distribution bytes, then installs the unchanged
actual default SDK wheel. It imports no pandas/numpy/OpenFDD or candidate kernel
and performs no scientific or clock calls. Shared sites/caches stay untouched.
"""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).parent
TARGET = Path("/tmp/oba-sensor-native-source-runtime-prototype-first-20261218")
PYTHON = Path(
    "/Users/acedrew/.local/share/uv/python/cpython-3.13.14-macos-aarch64-none/bin/python3.13"
)
ARTIFACT = Path("/tmp/oba-sensor-duration-default-artifact-corrected1-20261218")
WHEEL = ARTIFACT / "build-from-source-first/open_building_analytics-0.1.0-py3-none-any.whl"
TZ_SNAPSHOT = Path(
    "/tmp/oba-sensor-timezone-components-first-20261218/campaign-first/source/data-before/tzpath-0"
)
TZ_INVENTORY = TZ_SNAPSHOT.parent.parent / "data-before.json"


def pin(path):
    raw = path.read_bytes()
    return {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def exact(path, expected):
    assert not path.is_symlink(), str(path)
    assert pin(path) == {key: expected[key] for key in ("sha256", "bytes")}, str(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", required=True)
    args = parser.parse_args()
    assert args.go == "ROOT_REVIEWED_SOURCE_RUNTIME_CONSTRUCTION"
    plan_path = HERE / "_generated/construction-before.json"
    plan = json.loads(plan_path.read_bytes())
    assert (
        hashlib.sha256(Path(__file__).read_bytes()).hexdigest() == plan["constructionSourceSha256"]
    )
    for name, expected in plan["inputs"].items():
        exact(Path(name), expected)
    files = json.loads((HERE / "_generated/runtime-files.json").read_bytes())
    for value in files.values():
        exact(Path(value["origin"]), value)
    inventory = json.loads(TZ_INVENTORY.read_bytes())[0]
    assert inventory["label"] == "tzpath-0" and len(inventory["members"]) == 604
    for name, expected in inventory["members"].items():
        exact(TZ_SNAPSHOT / name, expected)
    assert not TARGET.exists()
    TARGET.mkdir()
    (TARGET / "construction-before.json").write_bytes(plan_path.read_bytes())
    deps = TARGET / "dependencies"
    for name, value in files.items():
        destination = deps / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(value["origin"], destination)
        destination.chmod(value["mode"])
        exact(destination, value)
    data = TARGET / "owned-tzif"
    for name, value in inventory["members"].items():
        destination = data / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(TZ_SNAPSHOT / name, destination)
        destination.chmod(0o444)
        exact(destination, value)
    uv = Path("/opt/homebrew/bin/uv").resolve()
    exact(uv, plan["uv"])
    environment = {
        "PATH": "/usr/bin:/bin",
        "TZ": "UTC",
        "LC_ALL": "C",
        "PYTHONHASHSEED": "0",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONNOUSERSITE": "1",
        "UV_CACHE_DIR": str(TARGET / "owned-uv-cache"),
    }
    expected = json.loads((ARTIFACT / "installed-package-ledger.json").read_bytes())
    rebuilt = ARTIFACT / "build-from-sdist-first" / WHEEL.name
    for label, wheel in [("default", WHEEL), ("sdist-default", rebuilt)]:
        command = [
            str(uv),
            "pip",
            "install",
            "--offline",
            "--no-index",
            "--no-deps",
            "--python",
            str(PYTHON),
            "--target",
            str(TARGET / ("site-" + label)),
            str(wheel),
        ]
        (TARGET / (label + "-install-command.json")).write_text(
            json.dumps({"argv": command, "environment": environment}, indent=2) + "\n"
        )
        with (
            (TARGET / (label + "-install.stdout")).open("xb") as out,
            (TARGET / (label + "-install.stderr")).open("xb") as error,
        ):
            result = subprocess.run(command, env=environment, stdout=out, stderr=error)
        (TARGET / (label + "-install-exit.json")).write_text(
            json.dumps({"exit": result.returncode}) + "\n"
        )
        if result.returncode:
            raise SystemExit(result.returncode)
        package = TARGET / ("site-" + label) / "open_building_analytics"
        actual = {p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file()}
        assert actual == set(expected)
        for name, value in expected.items():
            exact(package / name, value)
    donor = Path(plan["privateOverlayDonor"])
    changes = json.loads(Path(plan["privateOverlayLedger"]).read_bytes())["changes"]
    assert len(changes) == 521
    for label, default in [
        ("wheel-positive", "default"),
        ("sdist-positive", "sdist-default"),
        ("gate-positive", "default"),
    ]:
        site = TARGET / ("site-" + label)
        shutil.copytree(TARGET / ("site-" + default), site)
        package = site / "open_building_analytics"
        for name, change in changes.items():
            source = donor / name
            destination = package / name
            exact(source, change["after"])
            if change["before"] is None:
                assert not destination.exists()
            else:
                exact(destination, change["before"])
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
            destination.chmod(change["after"]["mode"] & 0o777)
            exact(destination, change["after"])
        assert len([p for p in package.rglob("*") if p.is_file()]) == 3097
        (site / "OWNED-DISPOSABLE-METADATA-CLONE.json").write_text(
            json.dumps(
                {"owner": "sensor-python-gate-metadata-controls", "immutableOriginal": False}
            )
            + "\n"
        )
    for value in files.values():
        exact(Path(value["origin"]), value)
    (TARGET / "construction-complete.json").write_text(
        json.dumps(
            {
                "scope": "AUTHENTICATED_SOURCE4_PLUS_RETAINED_NATIVE15_AND_UNCHANGED_SDK",
                "distributions": 19,
                "dependencyFiles": len(files),
                "tzifAssets": 604,
                "sdkFiles": len(expected),
                "sdkSourceHead": "7b701f48",
                "sourceOracleImports": 0,
                "kernelOrClockCalls": 0,
                "sharedRuntimeChanged": False,
                "currentRoot97Verification": False,
            },
            indent=2,
        )
        + "\n"
    )
    print("Isolated runtime manufactured; all imports/evaluation still separately held")


if __name__ == "__main__":
    main()
