from pathlib import Path
import tarfile
import hashlib
import shutil
import subprocess
import json

root = Path("/tmp/oba-economizer-worker-performance-20261215")
p = Path("/tmp/oba-econ-worker-proof-20261215")
a = Path("/tmp/oba-f7-current-artifacts-20261215/artifacts/oba-rules-0.1.0.crate")
dest = p / "package-proof"
dest.mkdir()
shutil.copyfile(a, dest / a.name)
with tarfile.open(dest / a.name) as t:
    t.extractall(dest / "core-unpacked", filter="data")
core = dest / "core-unpacked/oba-rules-0.1.0"
compared = []
for f in core.rglob("*"):
    if not f.is_file() or f.name in [
        "Cargo.toml",
        "Cargo.toml.orig",
        "Cargo.lock",
        ".cargo_vcs_info.json",
    ]:
        continue
    rel = f.relative_to(core)
    original = root / "packages/rust/crates/oba-rules" / rel
    assert original.read_bytes() == f.read_bytes(), rel
    compared.append(str(rel))
ws = dest / "staging"
(ws / "packages/rust/crates").mkdir(parents=True)
shutil.copytree(root / "packages/rust/crates/oba-wasm", ws / "packages/rust/crates/oba-wasm")
shutil.copytree(core, ws / "packages/rust/crates/oba-rules")
for f in ["Cargo.toml", "Cargo.lock"]:
    shutil.copyfile(root / f, ws / f)
for f in ["Cargo.toml", "LICENSE", "NOTICE"]:
    data = subprocess.check_output(
        ["git", "show", "ea4dc007:packages/rust/crates/oba-wasm/" + f], cwd=root
    )
    (ws / "packages/rust/crates/oba-wasm" / f).write_bytes(data)
receipt = {
    "coreCratePath": str(a),
    "coreCrateSha256": hashlib.sha256(a.read_bytes()).hexdigest(),
    "allPackagedAuthoredCoreFilesMatchCandidateCheckout": len(compared),
    "candidateCoreTreeDiffAgainstBase": subprocess.check_output(
        ["git", "diff", "59a1723b", "--", "packages/rust/crates/oba-rules"], cwd=root, text=True
    ),
    "temporaryPackagingOverlay": "Exact F7 ea4dc007 Cargo.toml (versioned path dependency and complete license), LICENSE and NOTICE; candidate source files untouched. No F7 branch edits.",
}
(dest / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
