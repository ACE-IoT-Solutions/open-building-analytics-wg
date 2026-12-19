"""Metadata-only packet preparation. Does not invoke any compiler/version tool."""

import ast
from importlib import util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

COMMON = Path(__file__).resolve().parent
PRIOR = Path("/tmp/oba-sensor-remaining98-verification-precall-20261218/lib-check")


def write(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2) + "\n")


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    for name in ("freeze.py", "launch.py", "custody.py"):
        ast.parse((COMMON / name).read_text())
    spec = util.spec_from_file_location("oba_fingerprint24_custody", COMMON / "custody.py")
    custody = util.module_from_spec(spec)
    spec.loader.exec_module(custody)
    assert custody.TARGET.is_dir() and shutil.disk_usage(custody.ROOT).free >= 3 * 1024**3
    prior_launch = json.loads((PRIOR / "launch-before.json").read_bytes())
    description = prior_launch["runtimeDescription"]
    old_runtime = json.loads((PRIOR / "runtime-inputs.json").read_bytes())
    assert custody.runtime_inventory(description) == old_runtime, (
        "Version metadata cannot be reused after binary/runtime drift"
    )
    versions = json.loads((COMMON / "prior-version-observations.json").read_bytes())
    assert versions["rustc"]["stdout"].startswith("rustc 1.85.0 ")
    assert versions["cargo"]["stdout"].startswith("cargo 1.85.0 ")
    for ancestor in (custody.ROOT.resolve().parent, *custody.ROOT.resolve().parents[1:]):
        for name in ("config", "config.toml"):
            path = str(ancestor / ".cargo" / name)
            if path not in description["optionalConfiguration"]:
                description["optionalConfiguration"].append(path)
    source = custody.source()
    deps = custody.dependencies()
    assert not deps["notCachedLockPackages"]
    protected = custody.protected()
    independent = custody.independent_inputs()
    historical = custody.historical_artifacts()
    runtime = custody.runtime_inventory(description)
    head = subprocess.check_output(
        ["git", "-C", str(custody.ROOT), "rev-parse", "HEAD"], text=True
    ).strip()
    assert head == "52f159fc15071738b0f0cfca5eeae7f4f2adb11a"
    write(
        COMMON / "runtime-version-custody.json",
        {
            "scope": "Earlier actual version observations retained verbatim; all binaries/Rust libraries/config modes+bytes revalidated now",
            "priorVersionSha256": custody.sha(COMMON / "prior-version-observations.json"),
            "priorRuntimeInventorySha256": custody.sha(PRIOR / "runtime-inputs.json"),
            "allPriorRuntimeBytesModesEqual": True,
            "compilerInvocationsDuringPreparation": 0,
            "platform": list(os.uname()),
            "limits": "Listed14 tools/settings + full Rust sysroot/lib + optional configs; not whole OS/SDK/Python standard library",
        },
    )
    for phase in ("lib-check", "test-no-run"):
        packet = COMMON / phase
        packet.mkdir(exist_ok=False)
        (packet / "tmp").mkdir()
        for name, value in [
            ("source-inputs.json", source),
            ("dependency-inputs.json", deps),
            ("runtime-inputs.json", runtime),
            ("protected-inputs.json", protected),
            ("independent-inputs.json", independent),
            ("historical-artifacts.json", historical),
        ]:
            write(packet / name, value)
        argv = [
            "/opt/homebrew/opt/rustup/bin/cargo",
            "+1.85.0",
            "check" if phase == "lib-check" else "test",
            "--locked",
            "--offline",
            "-p",
            "oba-rules",
            "--lib",
            "--features",
            "sensor-sweeps-private",
            "--message-format=json",
        ]
        if phase == "test-no-run":
            argv.append("--no-run")
        environment = dict(prior_launch["environment"])
        environment["TMPDIR"] = str(packet / "tmp") + "/"
        names = [
            "freeze.py",
            "launch.py",
            "custody.py",
            "prior-version-observations.json",
            "runtime-version-custody.json",
        ]
        names += [
            phase + "/" + name
            for name in (
                "source-inputs.json",
                "dependency-inputs.json",
                "runtime-inputs.json",
                "protected-inputs.json",
                "independent-inputs.json",
                "historical-artifacts.json",
            )
        ]
        frozen = {
            "status": "UNEXECUTED; independent parent review and phase-specific GO required",
            "phase": phase,
            "sourceHeadAtFreeze": head,
            "platform": list(os.uname()),
            "scope": "Library check only"
            if phase == "lib-check"
            else "Compile cfg(test) only; never execute/list tests",
            "argv": argv,
            "environment": environment,
            "runtimeDescription": description,
            "pins": {name: custody.sha(COMMON / name) for name in names},
            "newOutputPaths": [str(packet / "first")],
            "launcher": [
                str(Path(sys.executable).resolve()),
                "-I",
                "-S",
                "-B",
                str(COMMON / "launch.py"),
                "--packet",
                str(packet),
            ],
            "focused24Status": "HOLD focused24/260 records: actual emitted test binary and separately reviewed launch required; no original98/124 replay",
        }
        write(packet / "launch-before.json", frozen)
        print(
            json.dumps(
                {
                    "phase": phase,
                    "launchSha256": custody.sha(packet / "launch-before.json"),
                    "launchCommand": frozen["launcher"],
                }
            ),
            flush=True,
        )
    print(
        json.dumps(
            {
                "sourceFiles": len(source["files"]),
                "dependencyPackages": len(deps["packages"]),
                "dependencyFiles": sum(len(p["members"]) for p in deps["packages"]),
                "independentFiles": len(independent["files"]),
                "focusedCases": len(independent["membership"]),
                "expectedRawRecords": 260,
                "protectedTrees": len(protected),
                "compilerCalls": 0,
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
