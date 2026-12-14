"""Owned capped offline runtime calls for pod builds and standalone checks."""

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from packages.axon.harness.library_guard import verify_image, source_files  # noqa: E402

PACKAGE = ROOT / "packages/axon"
BUILD = PACKAGE / "build/fantom"


def run(work: Path, arguments: list[str], label: str, timeout: int = 180, launcher: str = "fan"):
    if launcher not in {"fan", "fant"}:
        raise ValueError("Unsupported pinned runtime launcher")
    if not work.resolve().is_relative_to((PACKAGE / "build").resolve()):
        raise ValueError("Runtime work must be under the owned build directory")
    image = verify_image(PACKAGE)
    before = source_files(PACKAGE)
    name = "oba-axon-ax3-" + label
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
        str(work.resolve()) + ":/work:rw",
        "--workdir",
        "/work",
        "--entrypoint",
        "/opt/haxall/bin/" + launcher,
        image["imageId"],
        *arguments,
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        subprocess.run(["podman", "stop", "-t", "1", name], capture_output=True, check=False)
        raise
    BUILD.mkdir(parents=True, exist_ok=True)
    (BUILD / (label + "-stdout.log")).write_text(result.stdout)
    (BUILD / (label + "-stderr.log")).write_text(result.stderr)
    if source_files(PACKAGE) != before or verify_image(PACKAGE) != image:
        raise ValueError("Source or runtime identity changed during pod execution")
    if result.returncode:
        raise RuntimeError(result.stdout[-2500:] + "\n" + result.stderr[-2500:])
    return result


def verify_driver(executing: str, name: str) -> None:
    if Path(executing).read_bytes() != (PACKAGE / "fantom" / name).read_bytes():
        raise ValueError("Executing Fantom driver differs from the guarded source")
