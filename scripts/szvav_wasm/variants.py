"""Fresh physical metadata-only WASM negative variants; never change source cards."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]
PROFILE = "oba-unitary-szvav-json-v1"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(exist_ok=False)
    env = os.environ.copy()
    env.update(
        CARGO_HOME="/tmp/oba-fc06-cargo-cache",
        CARGO_TARGET_DIR=str(out / "target"),
        CARGO_INCREMENTAL="0",
        RUSTUP_TOOLCHAIN="1.85.0",
    )
    assert (
        subprocess.check_output(["wasm-pack", "--version"], text=True).strip() == "wasm-pack 0.15.1"
    )
    records = []
    for kind in ["actual-nim", "negative-card"]:
        assert shutil.disk_usage(out).free > 3 * 1024**3
        stage = out / kind
        stage.mkdir()
        shutil.copytree(ROOT / "packages/rust", stage / "packages/rust")
        for name in ["Cargo.toml", "Cargo.lock"]:
            shutil.copyfile(ROOT / name, stage / name)
        core = stage / "packages/rust/crates/oba-rules"
        cards = []
        for index in range(2, 16):
            card = core / f"bundle/rules/g36.szvav/fc{index:02}/card.yaml"
            before = card.read_bytes()
            value = json.loads(before)
            capability = value["implementations"]["rust"]["profiles"][PROFILE]
            if kind == "actual-nim":
                capability["status"] = "not_implemented"
            else:
                capability["authorityId"] = "independent-invalid"
            assert value["implementations"]["rust"]["status"] == "not_implemented"
            assert value["implementations"]["rust"]["path"] is None
            card.write_text(json.dumps(value, indent=2) + "\n")
            cards.append(
                dict(
                    path=str(card.relative_to(core)),
                    beforeSha256=hashlib.sha256(before).hexdigest(),
                    afterSha256=hashlib.sha256(card.read_bytes()).hexdigest(),
                )
            )
        manifest = core / "bundle/manifest.json"
        value = json.loads(manifest.read_bytes())
        for record in value["files"]:
            record["sha256"] = hashlib.sha256((core / record["path"]).read_bytes()).hexdigest()
        manifest.write_text(json.dumps(value) + "\n")
        browser = stage / "browser"
        with (stage / "build-first.log").open("w") as log:
            subprocess.run(
                [
                    "wasm-pack",
                    "build",
                    "packages/rust/crates/oba-wasm",
                    "--target",
                    "web",
                    "--out-dir",
                    str(browser),
                    "--",
                    "--locked",
                ],
                cwd=stage,
                env=env,
                stdout=log,
                stderr=log,
                check=True,
            )
        with (stage / "consumer-first.log").open("w") as log:
            subprocess.run(
                [
                    "node",
                    str(ROOT / "scripts/szvav_wasm/consumer.mjs"),
                    str(browser),
                    str(args.inputs.resolve()),
                    str(stage / "observed.json"),
                    kind,
                ],
                cwd=ROOT,
                stdout=log,
                stderr=log,
                check=True,
            )
        records.append(
            dict(
                variant=kind,
                physicalCards=cards,
                wasmSha256=hashlib.sha256((browser / "oba_wasm_bg.wasm").read_bytes()).hexdigest(),
            )
        )
    (out / "receipt.json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    main()
