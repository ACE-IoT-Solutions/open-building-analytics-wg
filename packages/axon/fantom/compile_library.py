"""Refresh the unchanged Xeto archive/witness using an AX3-owned build container."""

from pathlib import Path
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from packages.axon.fantom.runtime import verify_driver  # noqa: E402
from packages.axon.harness.library_guard import (  # noqa: E402
    verify_image,
    source_files,
    write_library_witness,
)


def main():
    verify_driver(__file__, "compile_library.py")
    package = ROOT / "packages/axon"
    before = source_files(package)
    image = verify_image(package)
    artifact = package / "lib/xeto/aceiot.oba.xetolib"
    artifact.unlink(missing_ok=True)
    name = "oba-axon-ax3-xeto"
    command = [
        "podman",
        "run",
        "--rm",
        "--name",
        name,
        "--cpus=1",
        "--memory=768m",
        "--memory-swap=768m",
        "--pids-limit=128",
        "--network=none",
        "--read-only",
        "--tmpfs",
        "/tmp:rw,size=128m",
        "--tmpfs",
        "/opt/haxall/temp:rw,size=32m",
        "-v",
        str(ROOT) + ":/work:rw",
        "--workdir",
        "/work/packages/axon",
        "--entrypoint",
        "/opt/haxall/bin/xeto",
        image["imageId"],
        "build",
        "-allWork",
    ]
    try:
        subprocess.run(command, check=True, timeout=180)
    except subprocess.TimeoutExpired:
        subprocess.run(["podman", "stop", "-t", "1", name], capture_output=True, check=False)
        raise
    with zipfile.ZipFile(artifact) as archive:
        for item in ["lib.xeto", "meta.xeto", "funcs.xeto", "LICENSE", "NOTICE"]:
            if archive.read(item) != (package / "src/xeto/aceiot.oba" / item).read_bytes():
                raise ValueError("Compiled Xeto source/metadata mismatch")
    if source_files(package) != before or verify_image(package) != image:
        raise ValueError("Source or runtime changed during compilation")
    write_library_witness(package)


if __name__ == "__main__":
    main()
