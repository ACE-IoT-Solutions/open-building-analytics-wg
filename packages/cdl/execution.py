"""Execute only the locked Cargo-produced binary for canonical CDL evidence."""

import json
from pathlib import Path
import shutil
import subprocess
from typing import TypedDict
from packages.cdl.transport import InputError, read_json
from packages.cdl.provenance import PACKAGE, file_sha, runtime_sources
from packages.cdl.admission import validate_results


class ExecutionIdentity(TypedDict):
    mode: str
    binary: str
    sha256: str
    producedBinary: str
    producerSha256: str
    sources: dict[str, str]
    buildCommand: list[str]
    cargoLockSha256: str


def build(directory):
    if shutil.which("cargo") is None:
        raise InputError("runtime_unavailable", "/", "Locked Cargo execution requires cargo")
    command = [
        "cargo",
        "build",
        "--manifest-path",
        str(PACKAGE / "Cargo.toml"),
        "--locked",
        "--bin",
        "oba-cdl",
        "--message-format=json-render-diagnostics",
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    (directory / "cargo-build.log").write_text(result.stdout + result.stderr)
    artifacts = []
    for line in result.stdout.splitlines():
        try:
            item = json.loads(line)
        except ValueError:
            continue
        if (
            item.get("reason") == "compiler-artifact"
            and item.get("target", {}).get("name") == "oba-cdl"
        ):
            if Path(item["target"]["src_path"]).resolve() != (PACKAGE / "src/main.rs").resolve():
                raise InputError(
                    "unverifiable_runtime",
                    "/binary",
                    "Cargo artifact has a foreign entry point",
                )
            if item.get("executable"):
                artifacts.append(Path(item["executable"]).resolve())
    if result.returncode or len(artifacts) != 1 or not artifacts[0].is_file():
        raise InputError("runtime_failure", "/", "Locked Cargo did not produce the one main binary")
    return artifacts[0], command


def preserve_binary(produced, directory):
    """Keep the exact Cargo-produced bytes independently of future target rebuilds."""
    before = file_sha(produced)
    temporary, archived = (
        directory / ".executed-native.tmp",
        directory / "executed-native",
    )
    try:
        shutil.copy2(produced, temporary)
        if file_sha(temporary) != before or file_sha(produced) != before:
            raise InputError(
                "runtime_changed",
                "/binary",
                "Cargo-produced binary changed during custody copy",
            )
        temporary.replace(archived)
    finally:
        temporary.unlink(missing_ok=True)
    return archived, before


def verify_execution(value, canonical=True):
    identity = value.get("_execution")
    if not isinstance(identity, dict) or (canonical and identity.get("mode") != "locked-cargo"):
        raise InputError(
            "unverifiable_runtime",
            "/binary",
            "Canonical evidence needs a Cargo-produced binary",
        )
    if file_sha(identity["binary"]) != identity["sha256"]:
        raise InputError(
            "runtime_changed",
            "/binary",
            "Executed binary changed before evidence write",
        )
    if runtime_sources(PACKAGE) != identity["sources"]:
        raise InputError("source_changed", "/runtime", "Runtime source changed during execution")
    return identity


def execute(bundle, directory, binary=None):
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "bundle.json").write_text(json.dumps(bundle, indent=2, allow_nan=False) + "\n")
    output = directory / "results.json"
    output.unlink(missing_ok=True)
    (directory / "execution-identity.json").unlink(missing_ok=True)
    sources = runtime_sources(PACKAGE)
    if binary is None:
        produced, command = build(directory)
        mode = "locked-cargo"
    else:
        produced, command, mode = binary, ["explicit-debug-binary"], "debug"
        if not produced.is_file():
            raise InputError(
                "runtime_unavailable", "/binary", "Explicit debug binary is unavailable"
            )
    if runtime_sources(PACKAGE) != sources:
        raise InputError(
            "source_changed", "/runtime", "Source changed while Cargo built the binary"
        )
    archived, binary_sha = preserve_binary(produced, directory)
    identity: ExecutionIdentity = {
        "mode": mode,
        "binary": str(archived),
        "sha256": binary_sha,
        "producedBinary": str(produced),
        "producerSha256": binary_sha,
        "sources": sources,
        "buildCommand": command,
        "cargoLockSha256": file_sha(PACKAGE / "Cargo.lock"),
    }
    process = subprocess.run(
        [str(archived), str(directory / "bundle.json"), str(directory)],
        capture_output=True,
        text=True,
        check=False,
    )
    (directory / "runtime.log").write_text(process.stdout + process.stderr)
    if not output.is_file():
        raise InputError(
            "runtime_failure", "/", "Runtime did not write results; inspect runtime.log"
        )
    value = read_json(output)
    failed, unsupported = validate_results(bundle, value)
    if process.returncode != int(bool(failed or unsupported)):
        raise InputError(
            "invalid_runtime_results", "/", "Process exit and result counters disagree"
        )
    value["_execution"] = identity
    verify_execution(value, canonical=binary is None)
    (directory / "execution-identity.json").write_text(json.dumps(identity, indent=2) + "\n")
    value["runtimeVersion"] += "; binary sha256=" + identity["sha256"]
    return value
