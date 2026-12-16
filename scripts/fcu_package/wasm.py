"""Build extracted raw FCU bindings against exact previously verified extracted cores."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[2]


def main():
    sys.path.insert(0, str(ROOT))
    from conformance.unitary_fcu import IDS, native_cases, compare
    from conformance.unitary_fcu_scoped import cases, differences
    from scripts.fcu_package.extracted_cli import source_bytes
    from scripts.fcu_package.locks import audit

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    proof, out = args.proof_root.resolve(), args.out.resolve()
    out.mkdir(exist_ok=False)
    workspace = out / "workspace"
    (workspace / "packages/rust").mkdir(parents=True)
    shutil.copytree(ROOT / "packages/rust/crates", workspace / "packages/rust/crates")
    for name in ("Cargo.toml", "Cargo.lock"):
        shutil.copyfile(ROOT / name, workspace / name)
    env = os.environ.copy()
    env.update(
        PATH="/Users/acedrew/.rustup/toolchains/1.85.0-aarch64-apple-darwin/bin:" + env["PATH"],
        RUSTUP_TOOLCHAIN="1.85.0",
        CARGO_HOME="/tmp/oba-fc06-cargo-cache",
        CARGO_TARGET_DIR=str(out / "target"),
        CARGO_INCREMENTAL="0",
    )

    def run(name, command, cwd):
        with (out / (name + ".log")).open("w") as log:
            subprocess.run(command, cwd=cwd, env=env, stdout=log, stderr=log, check=True)

    core = proof / "source-correct/extracted/oba-rules-0.1.0"
    patch = f'patch.crates-io.oba-rules.path="{core}"'
    run(
        "package",
        [
            "cargo",
            "package",
            "-p",
            "oba-wasm",
            "--no-verify",
            "--allow-dirty",
            "--offline",
            "--config",
            patch,
        ],
        workspace,
    )
    crate = out / "target/package/oba-wasm-0.1.0.crate"
    source_count = source_bytes(crate, ROOT / "packages/rust/crates/oba-wasm")
    corpus = [c for rule in IDS for c in [*native_cases(ROOT, rule), *cases(ROOT, rule)]]
    (out / "inputs.json").write_text(json.dumps(corpus) + "\n")
    variants = [
        ("positive", core),
        ("actual-nim", proof / "extracted-cli-source-correct/actual-nim/core/oba-rules-0.1.0"),
        (
            "negative-card",
            proof / "extracted-cli-source-correct/negative-card/core/oba-rules-0.1.0",
        ),
    ]
    results = []
    lock_paths = [workspace / "Cargo.lock"]
    assert (
        subprocess.check_output(["wasm-pack", "--version"], env=env, text=True).strip()
        == "wasm-pack 0.15.1"
    )
    for kind, extracted_core in variants:
        stage = out / kind
        stage.mkdir()
        with tarfile.open(crate) as archive:
            archive.extractall(stage, filter="data")
        extracted = stage / "oba-wasm-0.1.0"
        config = extracted / ".cargo/config.toml"
        config.parent.mkdir()
        config.write_text(
            "[patch.crates-io]\noba-rules={path=" + json.dumps(str(extracted_core)) + "}\n"
        )
        browser = stage / "browser"
        run(
            kind + "-build",
            [
                "wasm-pack",
                "build",
                ".",
                "--target",
                "web",
                "--out-dir",
                str(browser),
                "--",
                "--locked",
            ],
            extracted,
        )
        lock_paths.append(extracted / "Cargo.lock")
        observed = stage / "observed.json"
        run(
            kind + "-consumer",
            [
                "node",
                str(ROOT / "scripts/fcu_package/wasm_consumer.mjs"),
                str(browser),
                str(out / "inputs.json"),
                str(observed),
                kind,
            ],
            out,
        )
        data = json.loads(observed.read_bytes())
        if kind == "positive":
            assert len(data["rows"]) == len(corpus) == 272
            for case, row in zip(corpus, data["rows"], strict=True):
                assert case["id"] == row["id"]
                actual = json.loads(row["raw"])
                errors = (
                    differences(actual, case)
                    if "scope" in case
                    else compare(actual, case["expected"])
                )
                assert not errors, (case["id"], errors)
        results.append(
            {
                "variant": kind,
                "wasmSha256": hashlib.sha256(
                    (browser / "oba_wasm_bg.wasm").read_bytes()
                ).hexdigest(),
                "cases": len(data["rows"]),
                "guards": data["guards"],
                "payloadGetterCalls": data["payloadGetterCalls"],
            }
        )
    run(
        "bridge-edge-supplement",
        ["node", str(ROOT / "scripts/fcu_package/wasm_bridge_edges.mjs"), str(out)],
        out,
    )
    audit(ROOT / "Cargo.lock", lock_paths, out / "lock-audit")
    (out / "receipt.json").write_text(
        json.dumps(
            {
                "sourceCommit": subprocess.check_output(
                    ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
                ).strip(),
                "crateSha256": hashlib.sha256(crate.read_bytes()).hexdigest(),
                "sourceMembersExact": source_count,
                "variants": results,
                "coreSource": "Previously verified exact extracted core variants; no checkout fallback",
                "strictLegacyConflictsRetained": 13,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
