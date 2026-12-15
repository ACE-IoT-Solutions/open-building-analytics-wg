"""Build sdist, rebuild its wheel, and test a noneditable external Python 3.13 install."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(command, cwd, log):
    with log.open("w") as output:
        subprocess.run(command, cwd=cwd, stdout=output, stderr=subprocess.STDOUT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--temporary-economizer",
        action="store_true",
        help="Build an external six-card Python-only positive capability overlay",
    )
    args = parser.parse_args()
    out = args.out.resolve()
    assert not out.is_relative_to(ROOT)
    out.mkdir(parents=True, exist_ok=False)
    root = ROOT
    changed = []
    if args.temporary_economizer:
        root = out / "fixture-checkout"
        for name in ("spec", "rules", "conformance", "packages/python", "scripts"):
            shutil.copytree(
                ROOT / name,
                root / name,
                ignore=shutil.ignore_patterns("__pycache__", ".venv", "dist", "*.pyc"),
            )
        for name in ("pyproject.toml", "uv.lock", "LICENSE"):
            shutil.copyfile(ROOT / name, root / name)
        for path in sorted((root / "rules/openfdd").glob("econ-*/card.yaml")):
            original = json.loads(path.read_text())
            card = json.loads(path.read_text())
            capability = card["implementations"]["python"]
            assert capability["status"] == "not_implemented" and capability["path"] is None
            capability["status"] = "implemented"
            capability["path"] = "packages/python/src/open_building_analytics/economizer_screening"
            restored = json.loads(json.dumps(card))
            restored["implementations"]["python"] = original["implementations"]["python"]
            assert restored == original
            path.write_text(json.dumps(card, indent=2) + "\n")
            changed.append(str(path.relative_to(root)))
        assert len(changed) == 6
    package = root / "packages/python"
    run(
        ["uv", "build", "--sdist", "--out-dir", str(out), str(package)],
        out,
        out / "sdist-build.log",
    )
    sdist = next(out.glob("*.tar.gz"))
    unpacked = out / "unpacked"
    unpacked.mkdir()
    with tarfile.open(sdist) as archive:
        archive.extractall(unpacked, filter="data")
    extracted = next(unpacked.iterdir())
    run(
        ["uv", "build", "--wheel", "--out-dir", str(out), str(extracted)],
        out,
        out / "wheel-from-sdist.log",
    )
    wheel = next(out.glob("*.whl"))
    venv = out / "venv"
    run(["uv", "venv", "--python", "3.13", str(venv)], out, out / "venv.log")
    python = venv / "bin/python"
    run(["uv", "pip", "install", "--python", str(python), str(wheel)], out, out / "install.log")
    consumer = out / "consumer.py"
    shutil.copyfile(Path(__file__).with_name("consumer.py"), consumer)
    run(
        [
            str(python),
            "-I",
            str(consumer),
            "--root",
            str(root),
            "--wheel",
            str(wheel),
            "--out",
            str(out / "installed-receipt.json"),
        ],
        out,
        out / "consumer.log",
    )
    receipt = json.loads((out / "installed-receipt.json").read_text())
    if args.temporary_economizer:
        run(
            [
                "uv",
                "run",
                "--frozen",
                "python",
                "-m",
                "open_building_analytics.conformance",
                "--rules",
                "openfdd.econ-*",
                "--out",
                str(out / "temporary-conformance.json"),
            ],
            root,
            out / "temporary-conformance.log",
        )
        run(
            [
                "uv",
                "run",
                "--frozen",
                "pytest",
                "-q",
                "packages/python/tests/core/test_vectors.py",
                "-k",
                "openfdd/econ-",
            ],
            root,
            out / "temporary-core-tests.log",
        )
    receipt.update(
        {
            "wheelBuiltFromSdist": True,
            "sdistSha256": sha(sdist),
            "wheelSha256": sha(wheel),
            "temporaryCapabilityChanges": changed,
            "productionCardsChanged": False,
            "consumerSha256": sha(consumer),
        }
    )
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(
        json.dumps(
            {
                key: value
                for key, value in receipt.items()
                if key not in {"perRule", "installedModules"}
            }
        )
    )


if __name__ == "__main__":
    main()
