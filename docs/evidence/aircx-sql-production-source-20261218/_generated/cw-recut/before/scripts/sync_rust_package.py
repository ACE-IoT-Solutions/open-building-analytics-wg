"""Copy/check authoritative metadata and notices for the standalone Rust crate."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CRATE = Path("packages/rust/crates/oba-rules")
EXTRA = (
    "spec/apar/registry.json",
    "LICENSE",
    "docs/THIRD_PARTY_NOTICES.md",
    "licenses/Open-FDD-MIT.txt",
    "docs/evidence/apar-intake/arithmetic-eligibility-oracles.json",
    "docs/evidence/apar-intake/review-supplement/temporal-oracles.json",
    "docs/evidence/apar-intake/raw-comparison-oracles.json",
    "docs/evidence/apar-intake/card-authoring-supplement.json",
    "docs/evidence/apar-intake/supplied-mode-oracles.json",
    "docs/evidence/apar-intake/review-supplement/binding-controls.json",
    "docs/evidence/apar-intake/temporal-oracles.json",
    "docs/evidence/apar-intake/default-timing-oracles.json",
    "docs/evidence/apar-intake/summary-precedence-oracles.json",
    "docs/evidence/apar-intake/transition-hour-oracles.json",
)


def expected(root: Path) -> dict[str, bytes]:
    sources = sorted(root.glob("rules/*/*/card.yaml"))
    sources.extend(root / name for name in EXTRA)
    # Full named closures are literal byte copies, never generated kernels.
    profiles = {
        "condenser_water": "8707d1b332c9666d8ace4e56dcac0db3ff8a3f63693e586c99473585ba78b57d",
        "minimum_oa": "51e1f8acd143cd7ab28ca70c1865225ce89be05a57493dbc15328691077a752e",
        "chilled_water": "aa13ed16f30428876a5c1e34401244f9c4e0080191f5cddcd3a47436f743bc85",
    }
    for module, pinned in profiles.items():
        native_source = root / CRATE / "src" / module / "source/_generated"
        contract_body = (native_source / "contract.json").read_bytes()
        if hashlib.sha256(contract_body).hexdigest() != pinned:
            raise ValueError(f"{module} package contract snapshot drift")
        contract = json.loads(contract_body)
        index_body = (native_source / "authority-index.json").read_bytes()
        if hashlib.sha256(index_body).hexdigest() != contract["authorityIndexSha256"]:
            raise ValueError(f"{module} authority index snapshot drift")
        historical = {ref["path"] for ref in contract.get("historicalAuthoringRefs", [])}
        historical.update(ref["path"] for ref in contract.get("historicalTestRefs", []))
        if "historicalAuthoringSchemaRef" in contract:
            historical.add(contract["historicalAuthoringSchemaRef"]["path"])
        for ref in json.loads(index_body)["files"]:
            path = Path(ref["path"])
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"Unsafe {module} authority path")
            if ref["path"] in historical:
                target = root.resolve()
                for part in path.parts:
                    target = target / part
                    if target.is_symlink():
                        raise ValueError("Historical OA witness must not borrow a symlink target")
            if hashlib.sha256((root / path).read_bytes()).hexdigest() != ref["sha256"]:
                raise ValueError(f"Stale {module} authority resource: {path}")
            sources.append(root / path)
        sources.extend(root / name for name in contract["mutableQualificationFiles"])
    sources = sorted(set(sources))
    result = {}
    records = []
    for source in sources:
        relative = source.relative_to(root).as_posix()
        target = f"bundle/{relative}"
        body = source.read_bytes()
        result[target] = body
        records.append(
            {"source": relative, "path": target, "sha256": hashlib.sha256(body).hexdigest()}
        )
    # Compact generated inventory: each record remains individually reviewable.
    result["bundle/manifest.json"] = (
        '{"formatVersion":1,"files":[\n'
        + ",\n".join(json.dumps(row, separators=(",", ":")) for row in records)
        + "\n]}\n"
    ).encode()
    return result


def synchronize(root: Path, *, check: bool) -> list[str]:
    crate = root / CRATE
    desired = expected(root)
    actual = {
        path.relative_to(crate).as_posix(): path.read_bytes()
        for path in (crate / "bundle").rglob("*")
        if path.is_file()
    }
    drift = sorted(
        path for path in desired.keys() | actual.keys() if desired.get(path) != actual.get(path)
    )
    cli_license = root / "packages/rust/crates/oba-cli/LICENSE"
    license_bytes = (root / "LICENSE").read_bytes()
    if not cli_license.is_file() or cli_license.read_bytes() != license_bytes:
        drift.append("../oba-cli/LICENSE")
        if not check:
            cli_license.parent.mkdir(parents=True, exist_ok=True)
            cli_license.write_bytes(license_bytes)
    if not check:
        for path in actual.keys() - desired.keys():
            (crate / path).unlink()
        for path, body in desired.items():
            target = crate / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(body)
    return drift


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    drift = synchronize(ROOT, check=args.check)
    if args.check and drift:
        raise SystemExit(
            "Rust package metadata drift; run scripts/sync_rust_package.py:\n" + "\n".join(drift)
        )
    print(f"Rust standalone bundle {'checked' if args.check else 'synchronized'}")


if __name__ == "__main__":
    main()
