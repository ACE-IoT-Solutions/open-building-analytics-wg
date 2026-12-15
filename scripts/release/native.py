"""Build or verify previously installed Python/Rust artifacts without publishing."""

import json
import fnmatch
from pathlib import Path
import shutil
import tomllib
import tarfile
import zipfile

from scripts.release.common import ROOT, run, sha, write


def python_artifacts(out: Path, reuse: Path | None) -> list[Path]:
    if reuse is None:
        reuse = out / "python-build"
        run(
            ["uv", "run", "python", "scripts/python_package/acceptance.py", "--out", str(reuse)],
            ROOT,
            out / "logs",
            "python-build",
        )
    receipt = json.loads((reuse / "receipt.json").read_text())
    wheel = next(reuse.glob("*.whl"))
    sdist = next(reuse.glob("*.tar.gz"))
    if not receipt["wheelBuiltFromSdist"] or receipt.get("temporaryCapabilityChanges"):
        raise ValueError("Python artifact was not built from the unmodified distribution")
    if sha(wheel) != receipt["wheelSha256"] or sha(sdist) != receipt["sdistSha256"]:
        raise ValueError("Python artifact checksum differs from installed receipt")
    checked = []
    with zipfile.ZipFile(wheel) as package:
        for path in (ROOT / "packages/python/src").rglob("*.py"):
            if "__pycache__" not in path.parts:
                name = path.relative_to(ROOT / "packages/python/src").as_posix()
                if package.read(name) != path.read_bytes():
                    raise ValueError(f"Stale wheel source: {name}")
                checked.append(name)
        cards = sorted((ROOT / "rules").glob("*/*/card.yaml"))
        for card in cards:
            name = "open_building_analytics/data/" + card.relative_to(ROOT / "rules").as_posix()
            if package.read(name) != card.read_bytes():
                raise ValueError(f"Stale wheel card: {card}")
        if receipt["bundledCardsRawByteExact"] != len(cards):
            raise ValueError("Installed Python catalog mismatch")
    if receipt["consumerSha256"] != sha(ROOT / "scripts/python_package/consumer.py"):
        raise ValueError("Installed Python consumer changed")
    destination = out / "evidence/python"
    destination.mkdir(parents=True)
    shutil.copy2(reuse / "receipt.json", destination / "installed.json")
    write(
        destination / "reuse.json",
        {
            "source": str(reuse),
            "sourceModulesChecked": checked,
            "wheelSha256": sha(wheel),
            "sdistSha256": sha(sdist),
        },
    )
    return [wheel, sdist]


def crate_sources(artifact: Path, name: str) -> None:
    """Compare every packaged authored source, including the exact bundled card bytes."""
    root = ROOT / "packages/rust/crates" / name
    with tarfile.open(artifact) as package:
        prefixes = artifact.name.removesuffix(".crate")
        members = {str(Path(m.name).relative_to(prefixes)): m for m in package.getmembers()}
        included = tomllib.loads((root / "Cargo.toml").read_text())["package"].get(
            "include", ["src/**"]
        )
        for source in root.rglob("*"):
            relative = source.relative_to(root).as_posix()
            if (
                source.is_file()
                and source.name != "Cargo.toml"
                and any(fnmatch.fnmatchcase(relative, pattern) for pattern in included)
                and relative not in members
            ):
                raise ValueError(f"Missing packaged source: {source}")
        for member in package.getmembers():
            relative = Path(member.name).relative_to(artifact.name.removesuffix(".crate"))
            if member.isfile() and relative.as_posix() not in {
                "Cargo.toml",
                "Cargo.lock",
                ".cargo_vcs_info.json",
            }:
                source = root / ("Cargo.toml" if str(relative) == "Cargo.toml.orig" else relative)
                stream = package.extractfile(member)
                if not source.is_file() or stream is None or stream.read() != source.read_bytes():
                    raise ValueError(f"Stale crate source: {member.name}")


def rust_artifacts(out: Path, reuse: Path | None) -> list[Path]:
    version = json.loads((out / "release.json").read_text())["versions"]["rust"]["version"]
    if reuse is None:
        stage = out / "rust-build"
        stage.mkdir()
        workspace = stage / "workspace"
        (workspace / "packages/rust").mkdir(parents=True)
        shutil.copytree(
            ROOT / "packages/rust/crates",
            workspace / "packages/rust/crates",
            ignore=shutil.ignore_patterns("target", "__pycache__"),
        )
        for source_name in ("Cargo.toml", "Cargo.lock"):
            shutil.copy2(ROOT / source_name, workspace / source_name)
        run(
            [
                "rustup",
                "run",
                "1.85.0",
                "cargo",
                "package",
                "-p",
                "oba-rules",
                "--locked",
                "--allow-dirty",
            ],
            workspace,
            out / "logs",
            "rust-core-package",
        )
        core = workspace / f"target/package/oba-rules-{version}.crate"
        run(
            [
                "uv",
                "run",
                "python",
                "scripts/rust_package/acceptance.py",
                "--archive",
                str(core),
                "--out",
                str(stage / "extracted-core"),
            ],
            ROOT,
            out / "logs",
            "rust-core-installed",
        )
        extracted = stage / "extracted-core" / f"oba-rules-{version}"
        patch = f'patch.crates-io.oba-rules.path="{extracted}"'
        for name in ("oba-cli",):
            run(
                [
                    "rustup",
                    "run",
                    "1.85.0",
                    "cargo",
                    "package",
                    "-p",
                    name,
                    "--no-verify",
                    "--allow-dirty",
                    "--config",
                    patch,
                ],
                workspace,
                out / "logs",
                name + "-package",
            )
        cli = workspace / f"target/package/oba-cli-{version}.crate"
        with tarfile.open(cli) as package:
            package.extractall(stage / "cli", filter="data")
        run(
            [
                "rustup",
                "run",
                "1.85.0",
                "cargo",
                "install",
                "--path",
                str(stage / "cli" / f"oba-cli-{version}"),
                "--root",
                str(stage / "installed"),
                "--locked",
                "--config",
                patch,
            ],
            stage,
            out / "logs",
            "rust-cli-install",
        )
        run(
            [
                "uv",
                "run",
                "python",
                "scripts/rust_package/cli_check.py",
                "--installed",
                str(stage / "installed/bin/oba-cli"),
                "--out",
                str(stage / "installed-acceptance"),
            ],
            ROOT,
            out / "logs",
            "rust-cli-installed",
        )
        reuse = stage
        (stage / "target/package").mkdir(parents=True)
        for name in ("oba-rules", "oba-cli"):
            shutil.copy2(
                workspace / f"target/package/{name}-{version}.crate", stage / "target/package"
            )
    core = reuse / "extracted-core" / f"oba-rules-{version}.crate"
    cli = reuse / "target/package" / f"oba-cli-{version}.crate"
    receipt = json.loads((reuse / "extracted-core/receipt.json").read_text())
    if receipt["crateSha256"] != sha(core) or not receipt["packagedCargoTestPassed"]:
        raise ValueError("Rust core does not match installed receipt")
    for artifact, name in ((core, "oba-rules"), (cli, "oba-cli")):
        crate_sources(artifact, name)
    binary = reuse / "installed/bin/oba-cli"
    installed = json.loads((reuse / "installed-acceptance/receipt.json").read_text())
    if installed["binarySha256"] != sha(binary):
        raise ValueError("Rust installed CLI changed")
    destination = out / "evidence/rust"
    destination.mkdir(parents=True)
    shutil.copy2(reuse / "extracted-core/receipt.json", destination / "core-installed.json")
    shutil.copy2(reuse / "installed-acceptance/receipt.json", destination / "cli-installed.json")
    run([str(binary), "list"], out, out / "logs", "rust-current-catalog")
    actual = json.loads((out / "logs/rust-current-catalog.log").read_text())
    expected = [json.loads(p.read_text()) for p in sorted((ROOT / "rules").glob("*/*/card.yaml"))]
    if actual != sorted(expected, key=lambda c: c["id"]):
        raise ValueError("Reused installed Rust catalog differs")
    write(
        destination / "reuse.json",
        {
            "source": str(reuse),
            "coreSha256": sha(core),
            "cliSha256": sha(cli),
            "binarySha256": sha(binary),
        },
    )
    from scripts.release.wasm import binding

    return [core, cli, *binding(out, reuse / "extracted-core" / f"oba-rules-{version}")]
