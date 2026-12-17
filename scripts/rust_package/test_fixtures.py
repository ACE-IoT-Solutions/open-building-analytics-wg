"""Copy frozen test data into the standalone crate without running evaluators."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[2]
DESTINATION = ROOT / "packages/rust/crates/oba-rules/_generated/test-fixtures"
DIRECTORIES = (
    "docs/evidence/aircx-input-priority-20261216",
    "docs/evidence/aircx-static-priority-20261217",
    "docs/evidence/aircx-known-proof-units-20261217",
    "docs/evidence/cw3-source-intake-20261216",
    "docs/evidence/chw1-private-native-20261216/_generated",
    "docs/evidence/chw1-public-contract-proposal-20261216/_generated",
    "docs/evidence/chw1-public-facade-development-20261216/_generated/history-v2",
    "docs/evidence/oa1-canonical-contract-draft-20261216",
    "docs/evidence/oa1-alias-controls-20261216/_generated",
    "docs/unitary-native/_generated/szvav-hand-v2/cases",
)


def expected() -> dict[str, bytes]:
    from scripts.chilled_water.historical_fixture import restore

    files = {}
    for directory in DIRECTORIES:
        for path in sorted((ROOT / directory).rglob("*")):
            if not path.is_file() or path.suffix not in {".json", ".bin"}:
                continue
            if path.is_symlink():
                raise ValueError(f"Fixture cannot be a symlink: {path}")
            files[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    name = "docs/evidence/chw1-public-facade-development-20261216/fixture-ledger-v2.json"
    files[name] = (ROOT / name).read_bytes()
    # Restore and verify the original source-data archive, never a new evaluation.
    with tempfile.TemporaryDirectory(prefix="oba-chw-historical-data-") as temporary:
        historical = Path(temporary) / "historical"
        restore(historical, ROOT)
        for path in sorted(historical.rglob("*")):
            if path.is_file():
                files["historical-chw-v3/" + path.relative_to(historical).as_posix()] = (
                    path.read_bytes()
                )
    records = [
        {"path": name, "sha256": hashlib.sha256(body).hexdigest()}
        for name, body in sorted(files.items())
    ]
    files["manifest.json"] = (
        json.dumps({"formatVersion": 1, "files": records}, separators=(",", ":")) + "\n"
    ).encode()
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    desired = expected()
    actual = {
        path.relative_to(DESTINATION).as_posix(): path.read_bytes()
        for path in DESTINATION.rglob("*")
        if path.is_file()
    }
    drift = sorted(
        name for name in desired.keys() | actual.keys() if desired.get(name) != actual.get(name)
    )
    if args.check:
        if drift:
            raise SystemExit(f"Crate test-fixture drift: {drift}")
    else:
        if actual.keys() - desired.keys():
            raise ValueError("Preserve unexpected existing fixture files")
        for name, body in desired.items():
            path = DESTINATION / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
    print(
        json.dumps(
            {
                "files": len(desired),
                "check": args.check,
                "manifestSha256": hashlib.sha256(desired["manifest.json"]).hexdigest(),
            }
        )
    )


if __name__ == "__main__":
    main()
