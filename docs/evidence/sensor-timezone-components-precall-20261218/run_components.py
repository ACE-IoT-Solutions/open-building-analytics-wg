"""Owned data/import custody around the predeclared ten component observations."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_snapshot import capture, save  # noqa: E402 — owned observer helper only

PYTHON = Path(
    "/Users/acedrew/.local/share/uv/python/cpython-3.13.14-macos-aarch64-none/bin/python3.13"
)
ENV = dict(
    PATH="/usr/bin:/bin",
    TZ="UTC",
    LC_ALL="C",
    PYTHONHASHSEED="0",
    PYTHONNOUSERSITE="1",
    PYTHONDONTWRITEBYTECODE="1",
    OPENBLAS_NUM_THREADS="1",
    OMP_NUM_THREADS="1",
    MKL_NUM_THREADS="1",
    NUMEXPR_NUM_THREADS="1",
    VECLIB_MAXIMUM_THREADS="1",
)
CONTEXTS = [
    ("source", Path("/tmp/oba-openfdd-sensor-reference-first-20261217")),
    ("native", Path("/tmp/oba-sensor-python-native-stale-corrected1-20261217")),
]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dependencies(context):
    original = json.loads((context / "dependency-MANIFEST.json").read_bytes())
    members = original.get("members", original)
    found = {
        str(q.relative_to(context / "dependencies"))
        for q in (context / "dependencies").rglob("*")
        if q.is_file()
    }
    assert found == set(members)
    for name, ref in members.items():
        path = context / "dependencies" / name
        assert sha(path) == ref["sha256"] and path.stat().st_size == ref["bytes"], name
    return members


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    here = Path(__file__).resolve().parent
    controls = here / "controls.json"
    assert sha(controls) == "7f5f2488fb61c9afffaac46b4b7b0542268a0eaf21dc8f5d967f6cf6dd235aaf"
    save(
        args.out / "driver-source-pins.json",
        {
            p.name: sha(p)
            for p in [
                Path(__file__),
                here / "component_actor.py",
                here / "data_snapshot.py",
                controls,
            ]
        },
    )
    for label, context in CONTEXTS:
        phase = args.out / label
        phase.mkdir()
        members = dependencies(context)
        oldmeta = (
            Path("/tmp/oba-sensor-timezone-metadata-first-20261218")
            / label
            / "actual-first/metadata.json"
        )
        old = json.loads(oldmeta.read_bytes())
        roots = [("tzpath-" + str(n), name) for n, name in enumerate(old["zoneinfoTZPATH"])]
        roots += [
            (pkg, str(context / "dependencies" / pkg)) for pkg in ["tzdata", "pytz", "dateutil"]
        ]
        roots += [("system-localtime", "/etc/localtime")]
        snapshots = capture(roots, phase / "data-before")
        save(phase / "data-before.json", snapshots)
        # Already-observed actual provider/stdlib binaries and source files are
        # verified before this phase. All dependency files are independently pinned.
        provider_before = {rec["path"]: sha(rec["path"]) for rec in old["importedModuleFiles"]}
        assert all(
            provider_before[rec["path"]] == rec["sha256"] for rec in old["importedModuleFiles"]
        )
        command = [
            str(PYTHON),
            "-P",
            "-S",
            "-B",
            str(here / "component_actor.py"),
            "--context",
            str(context),
            "--controls",
            str(controls),
            "--out",
            str(phase / "actual-first"),
        ]
        before = dict(
            argv=command,
            environment=ENV,
            pythonBinarySha256=sha(PYTHON),
            dependencyManifestSha256=sha(context / "dependency-MANIFEST.json"),
            dependencyFiles=len(members),
            providerFiles=provider_before,
            dataInventorySha256=sha(phase / "data-before.json"),
            previousMetadataSha256=sha(oldmeta),
            scope="NEW_COMPONENTS_ONLY_NO_FDD",
        )
        save(phase / "before.json", before)
        with (phase / "first.stdout").open("xb") as out, (phase / "first.stderr").open("xb") as err:
            result = subprocess.run(command, env=ENV, cwd=phase, stdout=out, stderr=err)
        save(phase / "exit.json", {"exit": result.returncode})
        post = capture(roots)
        save(phase / "data-after.json", post)
        assert post == snapshots, "Timezone resource drift"
        assert dependencies(context) == members
        assert all(sha(path) == digest for path, digest in provider_before.items())
        assert sha(PYTHON) == before["pythonBinarySha256"]
        save(
            phase / "post.json",
            dict(
                dataRootsZeroDrift=len(roots),
                dependencyFilesZeroDrift=len(members),
                knownProviderFilesZeroDrift=len(provider_before),
                pythonBinaryUnchanged=True,
                exit=result.returncode,
                detectorCalls=0,
            ),
        )
        print(label, "exit", result.returncode, flush=True)
        print((phase / "first.stdout").read_text(), flush=True)
        if result.returncode:
            print((phase / "first.stderr").read_text(), flush=True)
            raise SystemExit(result.returncode)
    save(
        args.out / "complete.json",
        dict(
            sourceComponentObservations=10,
            nativeComponentObservations=10,
            detectorCalls=0,
            defaultProviderUnchanged=True,
            noResolverWiring=True,
        ),
    )


if __name__ == "__main__":
    main()
