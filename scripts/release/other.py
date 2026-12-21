"""Actual R source-install check and public Axon/Fantom build, without publication."""

import json
from pathlib import Path
import shutil
import subprocess
import uuid

from scripts.release.common import ROOT, run, sha, write, zip_files
from scripts.r_runtime import runtime_image


def r_artifacts(out: Path, image: str | None) -> list[Path]:
    logs = out / "logs"
    if image is None:
        image = "localhost/oba-release-r-" + uuid.uuid4().hex[:10]
        lock = json.loads((ROOT / "packages/r/container/runtime-lock.json").read_text())
        run(
            [
                "podman",
                "build",
                "--layers",
                "--cpu-period=100000",
                "--cpu-quota=200000",
                "--memory=3g",
                "--build-arg",
                "R_IMAGE=" + runtime_image(lock, lock["current"]["version"]),
                "-t",
                image,
                "-f",
                "packages/r/container/Containerfile",
                "packages/r/container",
            ],
            ROOT,
            logs,
            "r-image-build",
        )
    name = "oba-release-r-" + uuid.uuid4().hex[:10]
    run(["podman", "image", "inspect", image], ROOT, logs, "r-image-inspect")
    context = out / "r-context"
    context.mkdir()
    for path in ("packages/r", "rules", "spec", "classifiers"):
        shutil.copytree(
            ROOT / path,
            context / path,
            ignore=shutil.ignore_patterns("__pycache__", "build", "*.Rcheck"),
        )
    (context / "conformance").mkdir()
    for path in (ROOT / "conformance").glob("*.py"):
        shutil.copy2(path, context / "conformance" / path.name)
    shutil.copy2(ROOT / "conformance/results.schema.json", context / "conformance")
    version = json.loads((out / "release.json").read_text())["versions"]["r"]["version"]
    artifact = f"openbuildinganalytics_{version}.tar.gz"
    expected = sorted(
        json.loads(p.read_text())["id"] for p in (ROOT / "rules").glob("*/*/card.yaml")
    )
    write(context / "expected-catalog.json", expected)
    smoke = context / "install-check.R"
    smoke.write_text("""library(openbuildinganalytics)
expected <- jsonlite::fromJSON("/oba/expected-catalog.json")
ns <- asNamespace("openbuildinganalytics")
get(".oba_assert_package", ns)("/oba")
files <- list.files(system.file("cards", package="openbuildinganalytics"), full.names=TRUE)
ids <- vapply(files, function(p) jsonlite::fromJSON(p)$id, "")
stopifnot(setequal(ids, expected))
for (id in expected) stopifnot(identical(oba_describe(id)$id, id))
cat("Installed archive: exact catalog and installed-source manifest verified\\n")
""")
    run(
        [
            "podman",
            "create",
            "--name",
            name,
            "--cpus=2",
            "--memory=3g",
            "--pids-limit=256",
            "--network=none",
            image,
            "sleep",
            "infinity",
        ],
        ROOT,
        logs,
        "r-create",
    )
    try:
        run(["podman", "start", name], ROOT, logs, "r-start")
        run(["podman", "cp", str(context) + "/.", name + ":/oba/"], ROOT, logs, "r-copy")
        steps = [
            ("r-sync", ["Rscript", "/oba/packages/r/tools/sync-cards.R", "/oba"]),
            ("r-build", ["R", "CMD", "build", "packages/r"]),
            ("r-check", ["R", "CMD", "check", "--no-manual", "--no-vignettes", artifact]),
            ("r-library", ["mkdir", "/release-library"]),
            ("r-install", ["R", "CMD", "INSTALL", "--library=/release-library", artifact]),
            (
                "r-installed",
                ["env", "R_LIBS_USER=/release-library", "Rscript", "/oba/install-check.R"],
            ),
        ]
        for label, command in steps:
            run(["podman", "exec", "--workdir", "/oba", name, *command], ROOT, logs, label)
        if "Status: OK" not in (logs / "r-check.log").read_text():
            raise ValueError("R source archive check was not clean")
        target = out / artifact
        run(["podman", "cp", name + ":/oba/" + artifact, str(target)], ROOT, logs, "r-export")
        write(
            out / "evidence/r-installed.json",
            {
                "artifactSha256": sha(target),
                "catalogDescriptionsChecked": len(expected),
                "sourceArchiveCheck": "OK",
                "installedFromArchive": True,
                "image": json.loads((logs / "r-image-inspect.log").read_text())[0]["Id"],
            },
        )
    finally:
        subprocess.run(["podman", "rm", "--force", name], check=False, capture_output=True)
    return [target]


def axon_artifacts(out: Path, runtime: Path | None) -> list[Path]:
    if runtime:
        destination = ROOT / "packages/axon/build/runtime"
        destination.mkdir(parents=True, exist_ok=True)
        shutil.copy2(runtime / "image-witness.json", destination / "image-witness.json")
    else:
        run(
            ["uv", "run", "python", "packages/axon/container/build.py"],
            ROOT,
            out / "logs",
            "axon-runtime",
        )
    for label, script in (
        ("metadata", "packages/axon/harness/generate_lib.py"),
        ("compile", "packages/axon/fantom/compile_library.py"),
        ("build", "packages/axon/fantom/build.py"),
        ("installed", "packages/axon/fantom/check.py"),
    ):
        extra = ["--check"] if label == "metadata" else []
        run(["uv", "run", "python", script, *extra], ROOT, out / "logs", "axon-" + label)
    package = ROOT / "packages/axon"
    built = package / "build/fantom"
    version = json.loads((out / "release.json").read_text())["versions"]["axon"]["version"]
    target = out / f"aceiot.oba-{version}.zip"
    files = [
        *sorted((package / "src/xeto/aceiot.oba").glob("*")),
        package / "lib/xeto/aceiot.oba.xetolib",
        package / "LICENSE",
        package / "NOTICE",
    ]
    zip_files(package, files, target)
    destination = out / "evidence/axon"
    destination.mkdir(parents=True)
    for name in ("pod-witness.json", "results.json"):
        shutil.copy2(built / name, destination / name)
    return [target, built / "work/lib/fan/aceiotOba.pod", built / f"aceiotOba-{version}.tar.gz"]
