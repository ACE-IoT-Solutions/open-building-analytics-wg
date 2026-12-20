"""Prepare a checksum-pinned distribution and build only the capped OBA runtime image."""

import argparse
import hashlib
import json
import shutil
from pathlib import Path
import subprocess
import tempfile
import urllib.request
import zipfile
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from packages.axon.container.cache import restore, save  # noqa: E402
from packages.axon.harness.library_guard import IMAGE, image_inputs  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "packages/axon"
PIN = PACKAGE / "container/runtime.json"


def record_image(input_digest, directory):
    result = subprocess.run(
        ["podman", "image", "inspect", IMAGE], capture_output=True, text=True, check=True
    )
    image = json.loads(result.stdout)[0]
    (directory / "image-witness.json").write_text(
        json.dumps(
            {
                "inputsDigest": input_digest,
                "image": IMAGE,
                "imageId": image["Id"],
                "imageDigest": image["Digest"],
                "architecture": image["Architecture"],
            },
            indent=2,
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--image-cache", type=Path)
    args = parser.parse_args()
    pin = json.loads(PIN.read_text())
    cache = PACKAGE / "build/runtime"
    cache.mkdir(parents=True, exist_ok=True)
    archive = cache / ("haxall-" + pin["version"] + ".zip")
    if not archive.exists():
        urllib.request.urlretrieve(pin["url"], archive)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != pin["sha256"]:
        raise SystemExit("Haxall distribution checksum mismatch")
    directory = cache / ("haxall-" + pin["version"])
    if directory.exists():
        shutil.rmtree(directory)
    with zipfile.ZipFile(archive) as source:
        for name in source.namelist():
            if not (cache / name).resolve().is_relative_to(cache.resolve()):
                raise SystemExit("Unsafe archive path")
        source.extractall(cache)
    recipe = PACKAGE / "container/Containerfile"
    if recipe.read_text().splitlines()[0] != "FROM " + pin["javaBase"]["image"]:
        raise SystemExit("Java base image pin drift")
    if args.prepare_only:
        return
    input_digest = image_inputs(PACKAGE)
    if args.image_cache and restore(IMAGE, args.image_cache, input_digest):
        record_image(input_digest, cache)
        print("Restored owned runtime image cache")
        return
    # The image consumes only the pinned runtime distribution. Never send the
    # repository's Git history, worktrees, evidence or build caches to Podman.
    with tempfile.TemporaryDirectory(prefix="oba-axon-image-context-") as temporary:
        context = Path(temporary)
        destination = context / directory.relative_to(ROOT)
        shutil.copytree(directory, destination)
        subprocess.run(
            [
                "podman",
                "build",
                "--cpu-period=100000",
                "--cpu-quota=100000",
                "--memory=768m",
                "--memory-swap=768m",
                "-t",
                IMAGE,
                "-f",
                str(recipe),
                str(context),
            ],
            check=True,
        )
    result = subprocess.run(
        ["podman", "image", "inspect", IMAGE],
        capture_output=True,
        text=True,
        check=True,
    )
    (cache / "image-inspect.json").write_text(result.stdout)
    record_image(input_digest, cache)
    if args.image_cache:
        save(IMAGE, args.image_cache, input_digest)


if __name__ == "__main__":
    main()
