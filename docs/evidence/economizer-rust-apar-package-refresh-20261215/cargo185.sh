#!/bin/sh
set -eu
export CARGO_HOME=/tmp/oba-fc06-cargo-cache
export CARGO_NET_OFFLINE=true
export RUSTC="$(rustup which --toolchain 1.85.0 rustc)"
export PATH="$(dirname "$RUSTC"):$PATH"
export RUSTDOC="$(rustup which --toolchain 1.85.0 rustdoc)"
rustup run 1.85.0 cargo "$@"
