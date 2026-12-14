"""Run the bounded external Modelica gate with pinned Linux container/tool identities."""

import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tarfile
from typing import Any
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SCRIPT_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
EVIDENCE = ROOT / "docs/evidence/cdl-final-compatibility"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def call(args, *, cwd=ROOT, env=None, log=None, timeout=900):
    command = [str(value) for value in args]
    result = subprocess.run(
        command, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout
    )
    output = result.stdout + result.stderr
    if log is not None:
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(output)
    if result.returncode:
        raise RuntimeError(f"External command failed ({result.returncode}): {command[0]}; {log}")
    return output


def source_files(tool: Path) -> dict[str, str]:
    paths = call(["git", "ls-files"], cwd=tool).splitlines()
    return {name: sha(tool / name) for name in paths if (tool / name).is_file()}


def archive(source: dict[str, Any], tools: Path, name: str) -> Path:
    target = tools / (name + ".tar.gz")
    with urllib.request.urlopen(source["url"], timeout=120) as response:
        target.write_bytes(response.read())
    if sha(target) != source["archiveSha256"]:
        raise RuntimeError(f"Pinned archive checksum differs: {name}")
    with tarfile.open(target, "r:gz") as handle:
        members = handle.getmembers()
        roots = {member.name.split("/", 1)[0] for member in members}
        if len(roots) != 1:
            raise RuntimeError("Archive does not have one owned root")
        handle.extractall(tools, filter="data")
    return tools / roots.pop()


def shim(path: Path, image: str, name: str, memory: str, pids: int) -> None:
    work = '"$OBA_MODEL_TOOL"' if name == "node" else '"$(pwd -P)"'
    path.write_text(
        "#!/bin/sh\nset -eu\n"
        + f'exec docker run --rm --name "oba-modelica-{name}-$$" --user 0 '
        + f"--cpus=1 --memory={memory} --memory-swap={memory} --pids-limit={pids} "
        + "--network=none --read-only --tmpfs /tmp:rw,size=256m "
        + "--tmpfs /root:rw,size=64m "
        + '-v "$OBA_MODEL_CONTEXT:$OBA_MODEL_CONTEXT:ro" '
        + '-v "$OBA_MODEL_OUTPUT:$OBA_MODEL_OUTPUT:rw" '
        + f"-w {work} -e MODELICAPATH --entrypoint {name} {shlex.quote(image)} "
        + '"$@"\n'
    )
    path.chmod(0o755)


def run(context: Path, cli: Path, exporter: Path):
    if not sys.platform.startswith("linux"):
        raise RuntimeError("This gate requires an actual Linux container host")
    context.mkdir(parents=True, exist_ok=False)
    tools, output, binaries = [context / name for name in ("tools", "output", "bin")]
    for directory in (tools, output, binaries):
        directory.mkdir()
    from conformance.provenance import corpus_digest

    native_identity = (corpus_digest(ROOT, "cdl"), sha(cli), sha(exporter), SCRIPT_SHA256)
    pin_path = EVIDENCE / "linux-toolchain.json"
    pins = json.loads(pin_path.read_text())
    lock_path = ROOT / pins["sources"]["modelicaJson"]["lockGzip"]
    pin_identity = {str(p.relative_to(ROOT)): sha(p) for p in (pin_path, lock_path)}
    images = {}
    identities = {}
    for key, name in (("compiler", "omc"), ("extractorRuntime", "node")):
        record = pins[key]
        image = record["repository"] + "@" + record["images"]["linux/amd64"]
        call(["docker", "pull", "--platform=linux/amd64", image], log=output / f"{name}-pull.log")
        images[name] = image
        identities[name] = {
            "reference": image,
            "imageId": call(["docker", "image", "inspect", image, "--format", "{{.Id}}"]).strip(),
        }
    source = pins["sources"]["modelicaJson"]
    tool = tools / "modelica-json"
    call(["git", "init", tool], log=output / "tool-init.log")
    call(
        ["git", "fetch", "--depth=1", source["repository"], source["commit"]],
        cwd=tool,
        log=output / "tool-fetch.log",
    )
    call(["git", "checkout", "--detach", "FETCH_HEAD"], cwd=tool, log=output / "tool-checkout.log")
    if call(["git", "rev-parse", "HEAD"], cwd=tool).strip() != source["commit"]:
        raise RuntimeError("Extractor source commit differs")
    before = source_files(tool)
    lock = tool / "package-lock.json"
    lock.write_bytes(gzip.decompress((ROOT / source["lockGzip"]).read_bytes()))
    if sha(lock) != source["resolvedPackageLockSha256"]:
        raise RuntimeError("Extractor dependency lock differs")
    call(
        [
            "docker",
            "run",
            "--rm",
            "--name",
            "oba-modelica-node-setup",
            "--user",
            "0",
            "--cpus=1",
            "--memory=768m",
            "--memory-swap=768m",
            "--pids-limit=128",
            "-v",
            f"{tool}:/work:rw",
            "-w",
            "/work",
            "--entrypoint",
            "npm",
            images["node"],
            "ci",
            "--include=dev",
        ],
        log=output / "node-setup.log",
    )
    if source_files(tool) != before or sha(lock) != source["resolvedPackageLockSha256"]:
        raise RuntimeError("Extractor setup changed tracked source or dependency lock")
    buildings = archive(pins["sources"]["Buildings"], tools, "buildings")
    msl = archive(pins["sources"]["ModelicaStandardLibrary"], tools, "msl")
    shim(binaries / "node", images["node"], "node", "768m", 128)
    shim(binaries / "omc", images["omc"], "omc", "2g", 256)
    env = {
        **os.environ,
        "PATH": str(binaries) + os.pathsep + os.environ["PATH"],
        "OBA_MODEL_CONTEXT": str(context),
        "OBA_MODEL_OUTPUT": str(output),
        "OBA_MODEL_TOOL": str(tool),
        "MODELICAPATH": str(buildings) + os.pathsep + str(msl),
    }
    for name in ("node", "omc"):
        identities[name]["version"] = call([binaries / name, "--version"], cwd=output, env=env)
    if "v26.13.1" not in identities["node"]["version"]:
        raise RuntimeError("Pinned Node runtime version differs")
    if "1.27.1" not in identities["omc"]["version"]:
        raise RuntimeError("Pinned Linux compiler version differs")
    expected = {
        card["id"]
        for path in (ROOT / "rules").glob("*/*/card.yaml")
        if (card := json.loads(path.read_text()))["implementations"]["cdl"]["status"]
        != "not_implemented"
        and card["implementations"]["cdl"]["expressible"]
    }
    minimum = {f"g36.mzvav.fc{n:02d}" for n in range(1, 16)} | {"oba.sensor.flatline"}
    if not minimum <= expected:
        raise RuntimeError("Required G36/flatline Modelica set is incomplete")
    call(
        [
            sys.executable,
            "-m",
            "packages.cdl.modelica.collect_defaults",
            "--root",
            ROOT,
            "--output",
            context / "graphs",
        ],
        env=env,
        log=output / "collect.log",
    )
    call(
        [
            sys.executable,
            "-m",
            "packages.cdl.modelica.check_raw_controls",
            "--modelica-json",
            tool,
            "--output",
            output / "raw-controls",
        ],
        env=env,
        log=output / "raw-controls.log",
    )
    call(
        [
            sys.executable,
            "-m",
            "packages.cdl.modelica.check_exports",
            "--exporter",
            exporter,
            "--cli",
            cli,
            "--modelica-json",
            tool,
            "--omc",
            binaries / "omc",
            "--buildings",
            buildings,
            "--msl",
            msl,
            "--graphs",
            context / "graphs/graphs",
            "--output",
            output / "verified",
            "--recover-final-from-ast",
        ],
        env=env,
        log=output / "roundtrip.log",
        timeout=1800,
    )
    raw_controls = json.loads((output / "raw-controls/receipt.json").read_text())
    raw_expected = json.loads(
        (ROOT / "packages/cdl/modelica/tests/fixtures/final_flags/expected.json").read_text()
    )["controls"]
    if (
        len(raw_controls["records"]) != len(raw_expected)
        or {r["id"] for r in raw_controls["records"]} != set(raw_expected)
        or not all(r["pass_"] is True for r in raw_controls["records"])
    ):
        raise RuntimeError("Actual raw-parser controls incomplete")
    roundtrip = json.loads((output / "verified/receipt.json").read_text())
    records = roundtrip["records"]
    if len(records) != len(expected) or {r["ruleId"] for r in records} != expected:
        raise RuntimeError("External verifier returned partial/duplicate/unknown rule membership")
    if roundtrip["passed"] != len(expected) or roundtrip["numericExecution"] is not False:
        raise RuntimeError("External structural verification is incomplete")
    call(
        [
            sys.executable,
            "-m",
            "packages.cdl.modelica.check_reexport_controls",
            "--exporter",
            exporter,
            "--compatible",
            output / "verified/g36_mzvav_fc01/compatibility.jsonld",
            "--output",
            output / "cli-controls",
        ],
        env=env,
        log=output / "cli-controls.log",
    )
    if source_files(tool) != before or sha(lock) != source["resolvedPackageLockSha256"]:
        raise RuntimeError("External execution changed extractor source/dependency lock")
    controls = json.loads((output / "cli-controls/receipt.json").read_text())
    if controls["total"] != 10 or controls["passed"] != 10:
        raise RuntimeError("Actual re-export CLI controls incomplete")
    if (
        corpus_digest(ROOT, "cdl"),
        sha(cli),
        sha(exporter),
        sha(Path(__file__)),
    ) != native_identity:
        raise RuntimeError("Native source or selected tool bytes changed during checks")
    if {str(p.relative_to(ROOT)): sha(p) for p in (pin_path, lock_path)} != pin_identity:
        raise RuntimeError("Selected Linux source pins/lock archive changed during checks")
    receipt = {
        "scope": "Actual pinned Linux/amd64 structural/final-constraint roundtrip; no simulation",
        "containerEngine": call(
            ["docker", "version", "--format", "{{.Client.Version}}/{{.Server.Version}}"]
        ),
        "images": identities,
        "selectedPinFiles": pin_identity,
        "gateScriptSha256": SCRIPT_SHA256,
        "libraries": {
            name: {
                "commit": pins["sources"][name]["commit"],
                "version": pins["sources"][name]["version"],
                "archiveSha256": sha(tools / filename),
            }
            for name, filename in (
                ("Buildings", "buildings.tar.gz"),
                ("ModelicaStandardLibrary", "msl.tar.gz"),
            )
        },
        "sourceCommit": source["commit"],
        "sourceTrackedFiles": before,
        "dependencyLockSha256": sha(lock),
        "exporterSha256": sha(exporter),
        "publishedCliSha256": sha(cli),
        "roundtrip": {k: v for k, v in roundtrip.items() if k != "records"},
        "rules": sorted(expected),
        "rawControls": len(raw_controls["records"]),
        "cliControls": controls["passed"],
        "network": "Provisioning only; parser/compiler run with --network=none",
    }
    (output / "linux-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"Linux structural gate: {len(expected)} complete rule roundtrips")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", type=Path, required=True)
    parser.add_argument("--cli", type=Path, required=True)
    parser.add_argument("--exporter", type=Path, required=True)
    args = parser.parse_args()
    run(args.context.resolve(), args.cli.resolve(), args.exporter.resolve())
