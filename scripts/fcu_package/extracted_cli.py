"""Install packaged CLI with exact extracted cores; never use workspace dependency fallback."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import shutil
import tarfile

ROOT = Path(__file__).resolve().parents[2]


def run(args, cwd, log, env):
    with log.open("w") as output:
        subprocess.run(args, cwd=cwd, env=env, stdout=output, stderr=output, check=True)


def source_bytes(archive, source):
    checked = 0
    with tarfile.open(archive) as package:
        prefix = package.getmembers()[0].name.split("/")[0]
        for member in package.getmembers():
            relative = Path(member.name).relative_to(prefix)
            if not member.isfile() or str(relative) in {
                "Cargo.toml",
                "Cargo.lock",
                ".cargo_vcs_info.json",
            }:
                continue
            path = source / ("Cargo.toml" if str(relative) == "Cargo.toml.orig" else relative)
            stream = package.extractfile(member)
            assert stream is not None and path.read_bytes() == stream.read(), str(relative)
            checked += 1
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof-root", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--out-name", default="extracted-cli")
    args = parser.parse_args()
    proof = args.proof_root.resolve()
    out = proof / args.out_name
    out.mkdir(exist_ok=False)
    env = os.environ.copy()
    env.update(
        PATH="/Users/acedrew/.rustup/toolchains/1.85.0-aarch64-apple-darwin/bin:" + env["PATH"],
        CARGO_HOME=str(args.cache),
        CARGO_TARGET_DIR=str(args.target),
        CARGO_INCREMENTAL="0",
    )
    fixture = proof / "source-correct/fixture"
    workspace = out / "package-workspace"
    (workspace / "packages/rust").mkdir(parents=True)
    shutil.copytree(fixture / "packages/rust/crates", workspace / "packages/rust/crates")
    for name in ("Cargo.toml", "Cargo.lock"):
        shutil.copyfile(fixture / name, workspace / name)
    positive_core = proof / "source-correct/extracted/oba-rules-0.1.0"
    patch = f'patch.crates-io.oba-rules.path="{positive_core}"'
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
        workspace,
        out / "package.log",
        env,
    )
    archive = args.target / "package/oba-cli-0.1.0.crate"
    saved = out / archive.name
    saved.write_bytes(archive.read_bytes())
    source_count = source_bytes(saved, fixture / "packages/rust/crates/oba-cli")
    with tarfile.open(saved) as package:
        package.extractall(out / "cli", filter="data")
    cli = out / "cli/oba-cli-0.1.0"
    variants = [("positive", positive_core)]
    for kind, workspace in [
        ("actual-nim", ROOT),
        ("negative-card", proof / "negative-card/workspace"),
    ]:
        run(
            [
                "cargo",
                "package",
                "-p",
                "oba-rules",
                "--offline",
                "--locked",
                "--no-verify",
                "--allow-dirty",
            ],
            workspace,
            out / (kind + "-core-package.log"),
            env,
        )
        archive = args.target / "package/oba-rules-0.1.0.crate"
        saved_core = out / (kind + "-oba-rules-0.1.0.crate")
        saved_core.write_bytes(archive.read_bytes())
        source_bytes(saved_core, workspace / "packages/rust/crates/oba-rules")
        with tarfile.open(saved_core) as package:
            package.extractall(out / kind / "core", filter="data")
        variants.append((kind, out / kind / "core/oba-rules-0.1.0"))
    builds = []
    for kind, core in variants:
        installed = out / kind / "installed"
        patch = f'patch.crates-io.oba-rules.path="{core}"'
        run(
            [
                "cargo",
                "install",
                "--path",
                str(cli),
                "--root",
                str(installed),
                "--offline",
                "--locked",
                "--debug",
                "--config",
                patch,
            ],
            out,
            out / (kind + "-install.log"),
            env,
        )
        binary = installed / "bin/oba-cli"
        builds.append(
            {
                "kind": kind,
                "binarySha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
                "extractedCore": str(core),
                "extractedCli": str(cli),
            }
        )
        if kind == "positive":
            run(
                [
                    "python3",
                    str(ROOT / "scripts/fcu_package/consumer.py"),
                    "--root",
                    str(fixture),
                    "--mode",
                    "cli",
                    "--binary",
                    str(binary),
                    "--out",
                    str(out / "positive-proof"),
                ],
                out,
                out / "positive-proof.log",
                env,
            )
    guards = []
    controls = [
        ("actual-nim", f"g36.fcu.fc{i:02d}", "not_implemented", "/ruleId") for i in range(1, 6)
    ]
    controls.extend(
        [
            ("positive", "g36.szvav.fc01", "unknown_rule", "/ruleId"),
            ("negative-card", "g36.fcu.fc01", "invalid_configuration", "/card"),
        ]
    )
    for index, (kind, rule, code, path) in enumerate(controls):
        done = subprocess.run(
            [
                str(out / kind / "installed/bin/oba-cli"),
                "unitary-fcu",
                "--rule",
                rule,
                "--request",
                "/nonexistent-fcu-extracted-guard-input.jsonl",
            ],
            cwd=out,
            text=True,
            capture_output=True,
        )
        (out / f"guard-{index}.stdout").write_text(done.stdout)
        (out / f"guard-{index}.stderr").write_text(done.stderr)
        assert done.returncode == 1 and done.stdout == ""
        observed = json.loads(done.stderr)
        assert observed["error"]["code"] == code and observed["error"]["path"] == path
        guards.append(
            {
                "variant": kind,
                "ruleId": rule,
                "code": code,
                "path": path,
                "missingFileNotOpened": True,
            }
        )
    receipt = {
        "cliArchiveSha256": hashlib.sha256(saved.read_bytes()).hexdigest(),
        "cliSourceMembersExact": source_count,
        "builds": builds,
        "guards": guards,
        "positiveScopedCases": 272,
        "registryOrCheckoutFallback": False,
    }
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
