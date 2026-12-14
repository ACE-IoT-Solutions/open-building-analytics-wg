"""Build a real pod with the pinned Fantom toolchain; preserve all Axon numerical source."""

from pathlib import Path
import json
import shutil
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from packages.axon.fantom.runtime import PACKAGE, BUILD, run, verify_driver  # noqa: E402
from packages.axon.fantom.metadata import digest, metadata  # noqa: E402
from packages.axon.fantom.guard import ARTIFACT, WITNESS, archive_contents  # noqa: E402
from packages.axon.harness.library_guard import source_files, verify_library  # noqa: E402


def main():
    verify_driver(__file__, "build.py")
    image = verify_library(PACKAGE, ROOT)
    before = source_files(PACKAGE)
    work = BUILD / "work"
    if work.exists():
        shutil.rmtree(work)
    (work / "fan").mkdir(parents=True)
    (work / "test").mkdir()
    (work / "res").mkdir()
    (work / "fan.props").write_text("")
    shutil.copy2(PACKAGE / "fantom/build.fan", work / "build.fan")
    for path in (PACKAGE / "fantom/fan").glob("*.fan"):
        shutil.copy2(path, work / "fan" / path.name)
    for path in (PACKAGE / "fantom/test").glob("*.fan"):
        shutil.copy2(path, work / "test" / path.name)
    shutil.copy2(PACKAGE / "lib/xeto/aceiot.oba.xetolib", work / "res/aceiot.oba.xetolib")
    for name in ("LICENSE", "NOTICE"):
        shutil.copy2(PACKAGE / name, work / "res" / name)
    (work / "res/bindings.json").write_text(json.dumps(metadata(PACKAGE), indent=2) + "\n")
    run(work, ["/work/build.fan"], "build")
    archive_contents(ARTIFACT)
    if source_files(PACKAGE) != before or verify_library(PACKAGE, ROOT) != image:
        raise ValueError("Source changed during build")
    WITNESS.write_text(
        json.dumps(
            {
                "sources": before,
                "image": image,
                "podSha256": digest(ARTIFACT),
                "librarySha256": metadata(PACKAGE)["librarySha256"],
            },
            indent=2,
        )
        + "\n"
    )
    bundle = BUILD / "aceiotOba-0.1.0.tar.gz"
    with tarfile.open(bundle, "w:gz") as archive:
        archive.add(ARTIFACT, arcname="aceiotOba-0.1.0/lib/fan/aceiotOba.pod")
        archive.add(work / "fan.props", arcname="aceiotOba-0.1.0/fan.props")
        for name in ("LICENSE", "NOTICE"):
            archive.add(PACKAGE / name, arcname="aceiotOba-0.1.0/" + name)
    print(
        f"Fantom pod built and verified: {ARTIFACT.stat().st_size} bytes; SHA256 {digest(ARTIFACT)}"
    )


if __name__ == "__main__":
    main()
