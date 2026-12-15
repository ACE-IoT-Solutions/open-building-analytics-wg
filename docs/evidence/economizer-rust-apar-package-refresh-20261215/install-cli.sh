#!/bin/sh
set -eu
export CARGO_TARGET_DIR=/tmp/oba-economizer-rust-apar-refresh-proof-20261215/target
out=/tmp/oba-economizer-rust-apar-refresh-proof-20261215
core="$out/extracted-core/oba-rules-0.1.0"
patch="patch.crates-io.oba-rules.path=\"$core\""
/tmp/oba-economizer-rust-production-proof-20261215/cargo185.sh package -p oba-cli --offline --no-verify --allow-dirty --config "$patch" > "$out/_generated/cli-package.log" 2>&1
mkdir -p "$out/extracted-cli"
tar -xzf "$out/target/package/oba-cli-0.1.0.crate" -C "$out/extracted-cli"
/tmp/oba-economizer-rust-production-proof-20261215/cargo185.sh install --path "$out/extracted-cli/oba-cli-0.1.0" --root "$out/installed" --offline --locked --config "$patch" > "$out/_generated/cli-install.log" 2>&1
