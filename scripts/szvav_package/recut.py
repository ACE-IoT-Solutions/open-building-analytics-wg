"""Fresh actual-profile SDK artifacts; isolated metadata-only negative fixtures."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import sys

ROOT = Path(__file__).resolve().parents[2]
PROFILE = "oba-unitary-szvav-json-v1"


def metadata_changed(before, after):
    """JSON kinds matter: Python dict equality collapses integral floats and booleans."""
    return json.dumps(after, sort_keys=True) != json.dumps(before, sort_keys=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cache-seed", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--existing-cache", type=Path)
    parser.add_argument(
        "--variants",
        nargs="+",
        choices=["positive", "unavailable", "malformed"],
        default=["positive", "unavailable", "malformed"],
    )
    args = parser.parse_args()
    out: Path = args.out.resolve()
    out.mkdir(exist_ok=False)
    archive = out / "source.tar"
    commit = subprocess.check_output(["git", "rev-parse", args.commit], cwd=ROOT, text=True).strip()
    subprocess.run(["git", "archive", "--output", str(archive), commit], cwd=ROOT, check=True)
    cache = args.existing_cache.resolve() if args.existing_cache else out / "cargo-cache"
    if args.existing_cache:
        assert cache.is_dir() and cache.resolve() != args.cache_seed.resolve()
    else:
        shutil.copytree(args.cache_seed, cache)
    env = os.environ.copy()
    env.update(
        PATH="/Users/acedrew/.rustup/toolchains/1.85.0-aarch64-apple-darwin/bin:" + env["PATH"],
        RUSTUP_TOOLCHAIN="1.85.0",
        CARGO_HOME=str(cache),
        CARGO_INCREMENTAL="0",
    )
    sys.path.insert(0, str(ROOT))
    from scripts.fcu_package.extracted_cli import source_bytes

    receipts = []
    for kind in args.variants:
        stage: Path = out / kind
        stage.mkdir()
        fixture = stage / "fixture"
        fixture.mkdir()
        with tarfile.open(archive) as package:
            package.extractall(fixture, filter="data")
        changed = []
        for i in range(14):
            path = fixture / f"rules/g36.szvav/fc{i + 2:02}/card.yaml"
            before = json.loads(path.read_bytes())
            card = json.loads(path.read_bytes())
            for language in ["python", "rust"]:
                assert card["implementations"][language]["status"] == "not_implemented"
                record = card["implementations"][language]["profiles"][PROFILE]
                assert record["status"] == "implemented"
                if kind == "unavailable":
                    record["status"] = "not_implemented"
                if kind == "malformed":
                    if i < 5:
                        record[
                            ["path", "policyId", "classifierId", "stateScope", "authorityId"][i]
                        ] = "independent-invalid"
                    elif i == 5:
                        record["membershipManifest"]["path"] = "other.json"
                    elif i == 6:
                        record["membershipManifest"]["sha256"] = "0" * 64
                    elif i == 7:
                        record["unexpected"] = True
                    elif i == 8:
                        record["schemaVersion"] = "other"
                    elif i in [9, 10]:
                        card["pipeline"]["unitary"]["condition"] = True if i == 9 else float(i + 2)
                    elif i == 11:
                        record["status"] = True
                    elif i == 12:
                        del card["implementations"][language]["profiles"][PROFILE]
                    else:
                        card["implementations"][language]["profiles"][PROFILE] = None
            if metadata_changed(before, card):
                assert all(
                    card["implementations"][language]["status"] == "not_implemented"
                    and card["implementations"][language]["path"] is None
                    for language in ["python", "rust"]
                )
                path.write_text(json.dumps(card, indent=2) + "\n")
                changed.append(str(path.relative_to(fixture)))
        target = stage / "target"
        env.update(
            CARGO_TARGET_DIR=str(target), UV_PROJECT_ENVIRONMENT=str(stage / "authority-env")
        )

        def run(command, cwd, name):
            if shutil.disk_usage(out).free < 3 * 1024**3:
                raise RuntimeError("SDK stage paused: less than3GiB disk headroom")
            with (stage / (name + ".log")).open("w") as log:
                subprocess.run(command, cwd=cwd, env=env, stdout=log, stderr=log, check=True)

        run(["python3", str(fixture / "scripts/sync_rust_package.py")], fixture, "sync")
        pythonout = stage / "python"
        pythonout.mkdir()
        run(
            [
                "uv",
                "build",
                "--sdist",
                "--out-dir",
                str(pythonout),
                str(fixture / "packages/python"),
            ],
            stage,
            "sdist",
        )
        sdist: Path = next(pythonout.glob("*.tar.gz"))
        unpacked = pythonout / "unpacked"
        unpacked.mkdir()
        with tarfile.open(sdist) as package:
            package.extractall(unpacked, filter="data")
        run(
            ["uv", "build", "--wheel", "--out-dir", str(pythonout), str(next(unpacked.iterdir()))],
            stage,
            "wheel",
        )
        wheel: Path = next(pythonout.glob("*.whl"))
        venv = pythonout / "venv"
        run(["uv", "venv", "--python", "3.13", str(venv)], stage, "venv")
        python = venv / "bin/python"
        run(["uv", "pip", "install", "--python", str(python), str(wheel)], stage, "install")
        # Consumers need source-authority dependencies, never editable source packages.
        run(
            ["uv", "pip", "install", "--python", str(python), "jsonschema"],
            stage,
            "authority-dependency",
        )
        run(
            [
                str(python),
                "-I",
                str(ROOT / "scripts/szvav_package/consumer.py"),
                "--root",
                str(fixture),
                "--out",
                str(stage / "python-proof"),
                "--kind",
                kind,
                "--mode",
                "python",
                "--wheel",
                str(wheel),
            ],
            stage,
            "python-consumer",
        )
        run(
            [
                "cargo",
                "package",
                "-p",
                "oba-rules",
                "--locked",
                "--offline",
                "--no-verify",
                "--allow-dirty",
            ],
            fixture,
            "core-package",
        )
        crate = target / "package/oba-rules-0.1.0.crate"
        saved: Path = stage / "oba-rules-0.1.0.crate"
        shutil.copyfile(crate, saved)
        core_count = source_bytes(saved, fixture / "packages/rust/crates/oba-rules")
        extracted = stage / "extracted"
        extracted.mkdir()
        with tarfile.open(saved) as package:
            package.extractall(extracted, filter="data")
        core = extracted / "oba-rules-0.1.0"
        consumer = stage / "consumer"
        (consumer / "src").mkdir(parents=True)
        shutil.copyfile(ROOT / "scripts/szvav_package/consumer.rs", consumer / "src/main.rs")
        (consumer / "Cargo.toml").write_text(
            '[package]\nname="szvav-external-consumer"\nversion="0.0.0"\nedition="2021"\nrust-version="1.85"\n[workspace]\n[dependencies]\noba-rules={path="../extracted/oba-rules-0.1.0",version="=0.1.0"}\nserde_json={version="=1.0.145",features=["arbitrary_precision","float_roundtrip","raw_value"]}\n'
        )
        shutil.copyfile(ROOT / "Cargo.lock", consumer / "Cargo.lock")
        run(["cargo", "build", "--offline"], consumer, "core-consumer-build")
        patch = "patch.crates-io.oba-rules.path=" + json.dumps(str(core))
        run(
            [
                "cargo",
                "package",
                "-p",
                "oba-cli",
                "--offline",
                "--no-verify",
                "--allow-dirty",
                "--config",
                patch,
            ],
            fixture,
            "cli-package",
        )
        cli_archive = target / "package/oba-cli-0.1.0.crate"
        shutil.copyfile(cli_archive, stage / cli_archive.name)
        cli_count = source_bytes(cli_archive, fixture / "packages/rust/crates/oba-cli")
        with tarfile.open(cli_archive) as package:
            package.extractall(extracted, filter="data")
        run(
            [
                "cargo",
                "install",
                "--path",
                str(extracted / "oba-cli-0.1.0"),
                "--root",
                str(stage / "installed"),
                "--offline",
                "--locked",
                "--debug",
                "--config",
                patch,
            ],
            stage,
            "cli-install",
        )
        run(
            [
                str(python),
                "-I",
                str(ROOT / "scripts/szvav_package/consumer.py"),
                "--root",
                str(fixture),
                "--out",
                str(stage / "rust-proof"),
                "--kind",
                kind,
                "--mode",
                "rust",
                "--core",
                str(target / "debug/szvav-external-consumer"),
                "--cli",
                str(stage / "installed/bin/oba-cli"),
            ],
            stage,
            "rust-consumer",
        )
        receipt = dict(
            kind=kind,
            changedCards=changed,
            coreMembersExact=core_count,
            cliMembersExact=cli_count,
            artifacts={
                str(p.relative_to(stage)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in [
                    sdist,
                    wheel,
                    saved,
                    stage / cli_archive.name,
                    stage / "installed/bin/oba-cli",
                ]
            },
        )
        (stage / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
        receipts.append(receipt)
    (out / "receipt.json").write_text(
        json.dumps(
            dict(
                sourceCommit=commit,
                sourceArchiveSha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                variants=receipts,
                globalPromotion=False,
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
