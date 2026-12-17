"""Copy frozen test data into the standalone crate without running evaluators."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[2]
DESTINATION = ROOT / "packages/rust/crates/oba-rules/_generated/test-fixtures"
# Exact data readers used by the shipped tests; archive/source-intake scaffolding
# stays in docs and is not duplicated into a registry package.
PATTERNS = (
    "docs/evidence/aircx-input-priority-20261216/*.json",
    "docs/evidence/aircx-static-priority-20261217/*.json",
    "docs/evidence/aircx-known-proof-units-20261217/*.json",
    "docs/evidence/cw3-source-intake-20261216/hand-index.json",
    "docs/evidence/cw3-source-intake-20261216/hand/**/*.json",
    "docs/evidence/cw3-source-intake-20261216/_generated/source-observations/**/*.json",
    "docs/evidence/cw3-source-intake-20261216/supplement/**/*.json",
    "docs/evidence/chw1-private-native-20261216/_generated/source-fixtures-index.json",
    "docs/evidence/chw1-private-native-20261216/_generated/source-observations/**/*.json",
    "docs/evidence/chw1-public-contract-proposal-20261216/_generated/*-index.json",
    "docs/evidence/chw1-public-contract-proposal-20261216/_generated/conversion-hand.json",
    "docs/evidence/chw1-public-contract-proposal-20261216/_generated/projected-source-corpus/*/*.json",
    "docs/evidence/chw1-public-contract-proposal-20261216/_generated/public-controls/*/*.json",
    "docs/evidence/chw1-public-contract-proposal-20261216/_generated/public-controls/*/request.bin",
    "docs/evidence/chw1-public-contract-proposal-20261216/_generated/batch-controls/*/*.json",
    "docs/evidence/chw1-public-facade-development-20261216/_generated/history-v2/*.json",
    "docs/evidence/oa1-canonical-contract-draft-20261216/_generated/all-bound-index.json",
    "docs/evidence/oa1-canonical-contract-draft-20261216/_generated/all-bound/*/request.json",
    "docs/evidence/oa1-canonical-contract-draft-20261216/_generated/all-bound/*/expected.json",
    "docs/evidence/oa1-canonical-contract-draft-20261216/_generated/initial-seven/healthy/*.json",
    "docs/evidence/oa1-canonical-contract-draft-20261216/*-controls/_generated/hand.json",
    "docs/evidence/oa1-canonical-contract-draft-20261216/depth-v2-controls/_generated/*.json",
    "docs/evidence/oa1-alias-controls-20261216/_generated/hand.json",
    "docs/evidence/oa1-alias-controls-20261216/_generated/first-api/receipt.json",
    "docs/unitary-native/_generated/szvav-hand-v2/cases/*/request.json",
)


def expected() -> dict[str, bytes]:
    from scripts.chilled_water.historical_fixture import restore

    files = {}
    for pattern in PATTERNS:
        paths = sorted(ROOT.glob(pattern))
        if not paths:
            raise ValueError(f"Missing shipped test-fixture pattern: {pattern}")
        for path in paths:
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
    parser.add_argument("--prune-generated", action="store_true")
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
        obsolete = actual.keys() - desired.keys()
        if obsolete:
            if not args.prune_generated:
                raise ValueError("Preserve unexpected existing fixture files")
            prior = {
                row["path"]: row["sha256"] for row in json.loads(actual["manifest.json"])["files"]
            }
            for name in obsolete:
                if hashlib.sha256(actual[name]).hexdigest() != prior.get(name):
                    raise ValueError(f"Preserve changed or unowned generated fixture: {name}")
            for name in obsolete:
                (DESTINATION / name).unlink()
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
