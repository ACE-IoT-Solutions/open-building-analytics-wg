#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if command -v rustup >/dev/null; then
  oba_sysroot="$(rustup run stable rustc --print sysroot)"
  export PATH="$oba_sysroot/bin:$PATH"
  if [[ "$(uname -s)" == Darwin ]]; then
    export DYLD_LIBRARY_PATH="$oba_sysroot/lib${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
  fi
fi
expected='wasm-pack 0.15.1'
if [[ "$(wasm-pack --version)" != "$expected" ]]; then
  printf '%s\n' "Install pinned tool: cargo install wasm-pack --version 0.15.1 --locked" >&2
  exit 1
fi
wasm-pack build packages/rust/crates/oba-wasm --target web --out-dir ../../../../web/pkg -- --locked
python3 - <<'PY'
import gzip
from pathlib import Path
p=Path('web/pkg/oba_wasm_bg.wasm')
print(f'WASM: {p.stat().st_size} bytes; gzip: {len(gzip.compress(p.read_bytes(),mtime=0))} bytes')
PY
