"""Retain locked Rust dependency notices and assemble browser-distribution notices."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tomllib

ROOT = Path(__file__).resolve().parents[1]
GENERATED = ROOT / "licenses/generated/rust"
PUBLIC = ROOT / "web/public/licenses"


def rust_files() -> dict[Path, bytes]:
    """Read declarations from the exact resolved crates, without executing their code."""
    lock = tomllib.loads((ROOT / "Cargo.lock").read_text())
    checksums = {(p["name"], p["version"]): p.get("checksum") for p in lock["package"]}
    metadata = json.loads(
        subprocess.check_output(
            ["cargo", "metadata", "--format-version", "1", "--locked", "--offline"], cwd=ROOT
        )
    )
    files = {}
    entries = []
    for package in sorted(metadata["packages"], key=lambda p: (p["name"], p["version"])):
        if package["source"] is None:
            continue
        folder = Path(package["manifest_path"]).parent
        notices = [
            path
            for path in sorted(folder.iterdir())
            if path.is_file()
            and path.name.lower().startswith(("license", "copying", "notice", "unlicense"))
        ]
        if not notices and package["name"] in {"ts-rs", "ts-rs-macros"}:
            # These crate archives omit the workspace licence; retain its pinned tag declaration.
            notices = [ROOT / "licenses/ts-rs-11.1.0-MIT.txt"]
        if not notices:
            raise ValueError(
                f"No retained licence found for {package['name']} {package['version']}"
            )
        entry = {
            "name": package["name"],
            "version": package["version"],
            "licence": package["license"],
            "crateSha256": checksums[(package["name"], package["version"])],
            "files": [],
        }
        for source in notices:
            target = GENERATED / f"{package['name']}-{package['version']}" / source.name
            content = source.read_bytes()
            files[target] = content
            entry["files"].append(
                {
                    "path": target.relative_to(ROOT).as_posix(),
                    "sha256": hashlib.sha256(content).hexdigest(),
                }
            )
        entries.append(entry)
    manifest = {
        "generated": True,
        "scope": "Conservative complete locked Cargo graph, including build/target-only dependencies; not all link into each artifact.",
        "crates": entries,
    }
    files[GENERATED / "manifest.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    return files


def update(files: dict[Path, bytes], check: bool):
    stale = []
    for path, content in files.items():
        if check:
            if not path.is_file() or path.read_bytes() != content:
                stale.append(path.relative_to(ROOT).as_posix())
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    if stale:
        raise ValueError("Stale retained notices: " + ", ".join(stale))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument(
        "--web-only", action="store_true", help="Assemble already retained notices without cargo"
    )
    args = parser.parse_args()
    if not args.web_only:
        retained = rust_files()
        update(retained, args.check)
        obsolete = {path for path in GENERATED.rglob("*") if path.is_file()} - set(retained)
        if args.check and obsolete:
            raise SystemExit("Obsolete Rust dependency notices must be regenerated")
        if not args.check:
            for path in obsolete:
                path.unlink()
    files = {
        PUBLIC / "THIRD_PARTY_NOTICES.md": (ROOT / "docs/THIRD_PARTY_NOTICES.md").read_bytes(),
        PUBLIC / "OBA-MIT.txt": (ROOT / "LICENSE").read_bytes(),
    }
    for path in (ROOT / "licenses").rglob("*"):
        if path.is_file() and path.name != "README.md":
            files[PUBLIC / path.relative_to(ROOT / "licenses")] = path.read_bytes()
    update(files, args.check)
    obsolete = {p for p in PUBLIC.rglob("*") if p.is_file()} - set(files)
    if args.check and obsolete:
        raise SystemExit("Obsolete browser notice files must be regenerated")
    if not args.check:
        for path in obsolete:
            path.unlink()
    print(
        f"Browser distribution: {len(files)} retained notice files {'checked' if args.check else 'assembled'}"
    )


if __name__ == "__main__":
    main()
