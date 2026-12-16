#!/bin/sh
set -eu
export CARGO_HOME=/tmp/oba-fc06-cargo-cache
rust_bin=/Users/acedrew/.rustup/toolchains/1.85.0-aarch64-apple-darwin/bin
export RUSTC="$rust_bin/rustc"
export RUSTDOC="$rust_bin/rustdoc"
export PATH="$rust_bin:/usr/bin:/bin:/usr/sbin:/sbin"
"$rust_bin/cargo" fmt --check
"$rust_bin/cargo" clippy --offline --locked --all-targets -- -D warnings
"$rust_bin/cargo" test --offline --locked
"$rust_bin/cargo" build --offline --locked
