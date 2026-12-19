"""Metadata-only actual-executable packet preparation. Never executes a binary."""

import ast
from importlib import util
import json
import os
from pathlib import Path
import shutil
import struct
import sys

ROOT = Path(__file__).resolve().parent
COMPILE = Path("/tmp/oba-sensor-fingerprint24-verification-precall-20261218")


def write(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2) + "\n")


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    ast.parse((ROOT / "run_reviewed.py").read_text())
    spec = util.spec_from_file_location("oba_fingerprint24_freeze_custody", ROOT / "custody.py")
    custody = util.module_from_spec(spec)
    spec.loader.exec_module(custody)
    compiler_pins = []
    for phase in ("lib-check", "test-no-run"):
        frozen = json.loads((COMPILE / phase / "launch-before.json").read_bytes())
        assert frozen["sourceHeadAtFreeze"] == "52f159fc15071738b0f0cfca5eeae7f4f2adb11a"
        for name, pin in frozen["pins"].items():
            assert custody.sha(COMPILE / name) == pin
        first = COMPILE / phase / "first"
        messages = [
            json.loads(line)
            for line in (first / "stdout").read_bytes().splitlines()
            if line.strip()
        ]
        assert json.loads((first / "exit.json").read_bytes()) == {"exitCode": 0}
        guards = json.loads((first / "post-custody.json").read_bytes())
        assert len(guards) == 7 and all(guards.values())
        assert [m for m in messages if m.get("reason") == "build-finished"] == [
            {"reason": "build-finished", "success": True}
        ]
        assert not any(
            m.get("reason") == "compiler-message" and m["message"]["level"] == "error"
            for m in messages
        )
        for name in (
            "launch-before.json",
            "first/stdout",
            "first/stderr",
            "first/process.json",
            "first/exit.json",
            "first/post-custody.json",
        ):
            compiler_pins.append(custody.file_entry(COMPILE / phase / name))
    executables = [
        m for m in messages if m.get("reason") == "compiler-artifact" and m.get("executable")
    ]
    assert len(executables) == 1 and executables[0]["profile"]["test"]
    capture = json.loads((ROOT / "binary-capture.json").read_bytes())
    assert executables[0]["executable"] == capture["emitted"]["path"]
    for pin in (capture["emitted"], capture["executionCopy"]):
        assert custody.file_entry(Path(pin["path"])) == pin
    assert capture["emitted"]["sha256"] == capture["executionCopy"]["sha256"]
    # Static artifact read only: no otool/version/list or executable is invoked.
    data = Path(capture["executionCopy"]["path"]).read_bytes()
    assert data[:4] == bytes.fromhex("cffaedfe")
    cpu, subtype = struct.unpack_from("<II", data, 4)
    count, size = struct.unpack_from("<II", data, 16)
    cursor, commands, libraries = 32, [], []
    for _ in range(count):
        command, length = struct.unpack_from("<II", data, cursor)
        assert length >= 8 and cursor + length <= 32 + size
        row = {"command": command, "bytes": length}
        if command in (0xC, 0x80000018, 0x8000001F, 0x80000023, 0x20):
            offset = struct.unpack_from("<I", data, cursor + 8)[0]
            assert 0 <= offset < length
            name = data[cursor + offset : cursor + length].split(b"\0", 1)[0].decode("utf8")
            row["library"] = name
            path = Path(name)
            libraries.append(
                {
                    "loadCommand": name,
                    "file": custody.file_entry(path) if path.is_file() else None,
                    "status": "FILESYSTEM_FILE"
                    if path.is_file()
                    else "SYSTEM_DYLD_REFERENCE_NOT_A_STANDALONE_FILE",
                }
            )
        commands.append(row)
        cursor += length
    assert cursor == 32 + size
    write(
        ROOT / "static-load-commands.json",
        {
            "scope": "read-only Mach-O; no binary/tool execution",
            "cpuType": cpu,
            "cpuSubtype": subtype,
            "commands": commands,
        },
    )
    system = Path("/System/Library/CoreServices/SystemVersion.plist")
    shutil.copyfile(system, ROOT / "SystemVersion.plist")
    write(
        ROOT / "binary-runtime.json",
        {
            **capture,
            "platform": list(os.uname()),
            "systemMetadata": [custody.file_entry(system)],
            "filesystemLibraries": libraries,
            "scope": "actual emitted/copy bytes and bounded OS/link metadata; not whole-OS/dyld filesystem qualification",
        },
    )
    snapshots = {
        "source-inputs.json": custody.source(),
        "dependency-inputs.json": custody.dependencies(),
        "protected-inputs.json": custody.protected(),
        "independent-inputs.json": custody.independent_inputs(),
        "runtime-inputs.json": custody.runtime_inventory(frozen["runtimeDescription"]),
        "historical-artifacts.json": custody.historical_artifacts(),
    }
    for name, value in snapshots.items():
        assert value == json.loads((COMPILE / "test-no-run" / name).read_bytes()), name
        write(ROOT / name, value)
    write(ROOT / "compile-runtime-description.json", frozen["runtimeDescription"])
    write(
        ROOT / "compiler-prerequisites.json",
        {"scope": "compiler metadata only; never body/science evidence", "files": compiler_pins},
    )
    parents = [
        (
            "source-review",
            Path("/tmp/oba-rust-json-safe-source-parent-review-20261218/receipt.json"),
        ),
        (
            "compiler-prereview",
            Path("/tmp/oba-sensor-fingerprint24-parent-prereview-20261218/receipt.json"),
        ),
        (
            "lib-actual",
            Path("/tmp/oba-sensor-fingerprint24-parent-prereview-20261218/lib-actual-receipt.json"),
        ),
    ]
    (ROOT / "parent-review").mkdir()
    for name, path in parents:
        shutil.copyfile(path, ROOT / "parent-review" / (name + ".json"))
    fixture = Path("/tmp/oba-sensor-fingerprint24-source-precall-20261218/MANIFEST.json")
    assert (
        custody.sha(fixture) == "2d4306cab138f11dc16bc475c0067b95543115c907e0437f9a8fde5e3525ed37"
    )
    shutil.copyfile(fixture, ROOT / "controls-membership.json")
    cases = json.loads(fixture.read_bytes())["cases"]
    assert len(cases) == 24
    phases = [[case["caseId"], phase] for case in cases for phase in case["phases"]]
    assert len(phases) == 260
    (ROOT / "tmp").mkdir()
    assert not (ROOT / "first").exists() and not list((ROOT / "tmp").iterdir())
    environment = dict(frozen["environment"])
    environment["TMPDIR"] = str(ROOT / "tmp") + "/"
    environment["OBA_SENSOR_FINGERPRINT24_ROOT"] = str(fixture.parent)
    test = "sensor_sweeps_candidate::parameters::fingerprint_controls::corrected_twenty_four_raw_before_compare"
    files = [p for p in sorted(ROOT.rglob("*")) if p.is_file()]
    launch = {
        "status": "UNEXECUTED; separate parent native24 review/GO required",
        "source": "52f159fc15071738b0f0cfca5eeae7f4f2adb11a",
        "scope": "focused24 key-preprocessing only; no original124/FDD/public/huge-int/NaN identity credit",
        "pins": {str(p.relative_to(ROOT)): custody.sha(p) for p in files},
        "compilerPrerequisites": compiler_pins,
        "steps": [
            {
                "id": "sensor-fingerprint-twenty-four",
                "testName": test,
                "argv": [
                    capture["executionCopy"]["path"],
                    "--exact",
                    test,
                    "--nocapture",
                    "--test-threads=1",
                ],
                "expectedCasePhases": phases,
            }
        ],
        "environment": environment,
        "launchCommand": [
            str(Path(sys.executable).resolve()),
            "-I",
            "-S",
            "-B",
            str(ROOT / "run_reviewed.py"),
        ],
        "limits": "No original98/SPIKE26 replay; original other2 escapes retained unchanged; full changed-artifact124/public/scientific domain remains unqualified",
    }
    write(ROOT / "launch-before.json", launch)
    print(
        json.dumps(
            {
                "launchSha256": custody.sha(ROOT / "launch-before.json"),
                "launchCommand": launch["launchCommand"],
                "binary": capture["executionCopy"],
                "cases": 24,
                "rawRecords": 260,
                "pins": len(launch["pins"]),
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
