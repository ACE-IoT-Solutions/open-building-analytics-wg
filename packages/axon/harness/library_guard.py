"""Verify local pinned image and compiled native bytes, without evaluating rule math."""

import hashlib
import json
from pathlib import Path
from packages.axon.harness import process_capture
import zipfile

IMAGE = "localhost/oba-axon-ahus:4.0.7"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def maintained_files(package):
    selected = {}
    for path in package.rglob("*"):
        relative = path.relative_to(package)
        if set(relative.parts) & {"build", "lib", "__pycache__"}:
            continue
        if path.is_file() and (
            path.suffix in {".py", ".axon", ".fan", ".xeto", ".props", ".json"}
            or path.name in {"Containerfile", "LICENSE", "NOTICE"}
        ):
            selected[relative.as_posix()] = path
    return selected


def source_files(package):
    return {name: digest(path) for name, path in sorted(maintained_files(package).items())}


def image_inputs(package):
    names = (
        "container/Containerfile",
        "container/runtime.json",
        "container/build.py",
        "container/cache.py",
    )
    hasher = hashlib.sha256()
    for name in names:
        hasher.update(name.encode() + b"\0" + (package / name).read_bytes() + b"\0")
    return hasher.hexdigest()


def verify_image(package):
    record = json.loads((package / "build/runtime/image-witness.json").read_text())
    expected = image_inputs(package)
    if record["inputsDigest"] != expected:
        raise ValueError("Stale Axon runtime image inputs; rebuild pinned runtime")
    expected_image = IMAGE
    if record["image"] != expected_image:
        raise ValueError("Unexpected Axon image name")
    state = process_capture.run(
        ["podman", "image", "inspect", expected_image],
        label="image-inspect",
        capture_output=True,
        text=True,
        check=True,
    )
    if json.loads(state.stdout)[0]["Id"] != record["imageId"]:
        raise ValueError("Axon runtime image identity changed")
    return record


def write_library_witness(package):
    artifact = package / "lib/xeto/aceiot.oba.xetolib"
    directory = package / "build"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "library-witness.json").write_text(
        json.dumps(
            {
                "sources": source_files(package),
                "librarySha256": digest(artifact),
                "image": verify_image(package),
            },
            indent=2,
        )
        + "\n"
    )


def verify_source_mirror(package, repository):
    peer = repository / "packages/axon"
    if not peer.is_dir():
        raise ValueError("Selected Axon runtime source is unavailable")
    executing, selected = maintained_files(package), maintained_files(peer)
    if executing.keys() != selected.keys():
        raise ValueError("Selected Axon runtime source file set differs")
    for name, path in executing.items():
        if selected[name].read_bytes() != path.read_bytes():
            raise ValueError("Selected Axon runtime source differs: " + name)
    return True


def verify_library(package, repository=None, isolated_inputs=False):
    record = json.loads((package / "build/library-witness.json").read_text())
    if record["sources"] != source_files(package):
        raise ValueError("Stale compiled Axon source/bootstrap; regenerate metadata and rebuild")
    artifact = package / "lib/xeto/aceiot.oba.xetolib"
    if digest(artifact) != record["librarySha256"]:
        raise ValueError("Compiled Axon library artifact changed")
    image = verify_image(package)
    if record["image"] != image:
        raise ValueError("Compiled Axon runtime image changed; rebuild library")
    with zipfile.ZipFile(artifact) as archive:
        for name in ("lib.xeto", "meta.xeto", "funcs.xeto", "LICENSE", "NOTICE"):
            if archive.read(name) != (package / "src/xeto/aceiot.oba" / name).read_bytes():
                raise ValueError("Compiled Axon source differs: " + name)
    if repository is not None:
        if not isolated_inputs:
            verify_source_mirror(package, Path(repository))
        from packages.axon.harness.generate_lib import ROOT, generated

        # Existing canonical input-only debug mode does not select APAR metadata.
        # APAR public/private proof routes always require the full selected mirror.
        context = ROOT if isolated_inputs else None
        for path, expected in generated(Path(repository), apar_repository=context).items():
            if not path.exists() or path.read_text() != expected:
                raise ValueError("Compiled Axon card/source metadata drift: " + str(path))

    return image
