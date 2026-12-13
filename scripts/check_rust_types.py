"""Generate or verify TypeScript output types from the native Rust declarations."""

import argparse
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
result = subprocess.check_output(
    ["cargo", "run", "--quiet", "-p", "oba-rules", "--example", "types"], cwd=root, text=True
)
path = root / "web/src/lib/generated/rust.ts"
formatter = root / "web/node_modules/.bin/prettier"
if not formatter.exists():
    raise SystemExit("Run npm ci --prefix web to install the pinned declaration formatter")
result = subprocess.check_output(
    [str(formatter), "--stdin-filepath", str(path)], input=result, text=True
)
if args.check:
    if not path.exists() or path.read_text() != result:
        raise SystemExit("Stale Rust TypeScript declarations; run scripts/check_rust_types.py")
else:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(result)
print(
    "Rust TypeScript declarations checked"
    if args.check
    else "Rust TypeScript declarations generated"
)
