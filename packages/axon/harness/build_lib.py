"""Compile the Xeto lib in a capped offline container and verify actual artifact contents."""

from pathlib import Path
import zipfile
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from packages.axon.harness.library_guard import write_library_witness, verify_image  # noqa: E402
from packages.axon.harness import process_capture  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "packages/axon"


def main():
    image_id = verify_image(PACKAGE)["imageId"]
    artifact = PACKAGE / "lib/xeto/aceiot.oba.xetolib"
    artifact.unlink(missing_ok=True)
    process_capture.run_container(
        [
            "podman",
            "run",
            "--rm",
            "--name",
            "oba-axon-ahus-20261214",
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
            image_id,
            "build",
            "-allWork",
        ],
        label="xeto-build",
        image=image_id,
        check=True,
    )
    artifact = PACKAGE / "lib/xeto/aceiot.oba.xetolib"
    if not artifact.exists():
        raise SystemExit("Xeto CLI produced no artifact")
    with zipfile.ZipFile(artifact) as archive:
        for name in ["lib.xeto", "meta.xeto", "funcs.xeto", "LICENSE", "NOTICE"]:
            if archive.read(name) != (PACKAGE / "src/xeto/aceiot.oba" / name).read_bytes():
                raise SystemExit("Compiled Xeto source mismatch: " + name)

    write_library_witness(PACKAGE)
    from packages.axon.harness.apar_metadata import write_card_witness

    write_card_witness(ROOT)


if __name__ == "__main__":
    main()
