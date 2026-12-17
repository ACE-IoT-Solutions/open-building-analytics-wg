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


CW_PRIMARY_FIXTURES = {
    "docs/evidence/cw3-primary-native-private-20261217/_generated/numeric-dtype-controls.json": "9a78c640d7d670fde8cb211b82cab852de5d4effe712c39a2fcb5c980d692b59",
    "docs/evidence/cw3-primary-native-private-20261217/_generated/typed-composition36.json": "9b4ac3fafbcc85897811dff9205210516324f28b0684ad047a7d4fefb8227c8e",
    "docs/evidence/cw3-primary-native-private-20261217/_generated/cpython-unicode-source/decimal-data.json": "146eee5f96a54eab15bce7535053515a105076b6a6835ad44b4b4cc4fe327407",
    "docs/evidence/cw3-primary-native-private-20261217/_generated/cpython-unicode-source/Objects/unicodetype_db.h": "2fde2fb04f57e6ebb8d9391d6d1ccfc01c321f26156d9f95203ee660ef3a1373",
    "docs/evidence/cw3-primary-native-private-20261217/_generated/rust-raw74-stage-freeze.json": "9fa447748e1e0100870a601912c14af5d89f4b8321dd25509d8a25b6fb940999",
    "docs/evidence/cw3-primary-native-private-20261217/_generated/typed-raw-membership.json": "dca10caf464ee7c3dd38af170714cad04afea7c8c5fd77201a11afd5ebee5731",
    "docs/evidence/cw3-primary-native-private-20261217/_generated/rust-physical74-stage-freeze.json": "add31669c709d1b227613691b90881b27145e9d872049c2b01e05266a12cf267",
    "docs/evidence/cw3-primary-native-private-20261217/_generated/typed-physical-membership.json": "408d045a4fff70fa173c13b2d264cb1b3075183bfa1ded1c0bc8cc52938b3b35",
    "docs/evidence/cw3-primary-native-private-20261217/_generated/typed-quality-controls.json": "f9ecaac5b5e9f1dbdbe2b3b2389b873032b8ed61b76e14416c47b6e56dfaebe3",
    "docs/evidence/cw3-primary-native-private-20261217/_generated/typed-summary-controls.json": "c7bf607c9abdec176eb9dbd778862dc03ef3c297c28397cfcbe340074a843da8",
    "docs/evidence/cw3-primary-native-private-20261217/_generated/typed-asof-controls.json": "ee1bd49b85802d0fae2f133850fecac99ac62a9c3ab5a732625e116bb1b16d11",
    "docs/evidence/cw3-primary-native-private-20261217/_generated/typed-weather-math-controls.json": "ad09b32018746d76bf45984d1305315cf4c0f85f978dcaa29834e6799a937ae6",
    "docs/evidence/cw3-primary-substrate-20261217/_generated/controls.json": "2bddfdb8257e92fef53f110b1babfed7617cb5c129db298c858e33043413e939",
}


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
    for name, digest in CW_PRIMARY_FIXTURES.items():
        path = ROOT / name
        if path.is_symlink():
            raise ValueError("Primary test data must not borrow symlinks")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Frozen primary test-data pin differs: " + name)
        files[name] = raw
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
    reuse_path = "historical-chw-v3/docs/evidence/chw1-original-postgresql-probe-20261216/_generated/first-original-probes.tar.gz"
    reuse_source = "bundle/docs/evidence/chw1-original-postgresql-probe-20261216/_generated/first-original-probes.tar.gz"
    reuse_digest = "1a299ce6fa13a6b22798ac875826961aef9743d512746d040d340e2bf51f26a9"
    body = files[reuse_path]
    bundled = ROOT / "packages/rust/crates/oba-rules" / reuse_source
    if bundled.is_symlink() or bundled.read_bytes() != body:
        raise ValueError("Exact declared historical archive reuse differs")
    if len(body) != 372298 or hashlib.sha256(body).hexdigest() != reuse_digest:
        raise ValueError("Historical archive reuse pin differs")
    compressed_path = (
        "docs/evidence/cw3-primary-native-private-20261217/_generated/typed-composition36.json"
    )
    compressed_source = compressed_path + ".xz"
    compressed = (ROOT / compressed_source).read_bytes()
    if (
        len(compressed) != 34816
        or hashlib.sha256(compressed).hexdigest()
        != "568accb1b1d1d10ceaac35f6e582dc22331a1e030b071b14ef92d92c519cd14d"
    ):
        raise ValueError("Compressed primary fixture pin differs")
    if (
        len(files[compressed_path]) != 8770291
        or hashlib.sha256(files[compressed_path]).hexdigest()
        != "9b4ac3fafbcc85897811dff9205210516324f28b0684ad047a7d4fefb8227c8e"
    ):
        raise ValueError("Decoded primary fixture pin differs")
    if (ROOT / compressed_source).is_symlink():
        raise ValueError("Compressed fixture cannot borrow a symlink")
    files[compressed_source] = compressed
    files[
        "docs/evidence/cw3-primary-native-private-20261217/_generated/cpython-unicode-source/LICENSE"
    ] = (
        ROOT
        / "docs/evidence/cw3-primary-native-private-20261217/_generated/cpython-unicode-source/LICENSE"
    ).read_bytes()
    if (
        hashlib.sha256(
            files[
                "docs/evidence/cw3-primary-native-private-20261217/_generated/cpython-unicode-source/LICENSE"
            ]
        ).hexdigest()
        != "78b12c3a81360b357002334f0e70ea0e92eebf7a9b358805c03c48484945f3bb"
    ):
        raise ValueError("Pinned CPython license witness differs")
    records = [
        {"path": name, "sha256": hashlib.sha256(body).hexdigest()}
        for name, body in sorted(files.items())
    ]
    files["manifest.json"] = (
        json.dumps(
            {
                "formatVersion": 2,
                "compressed": [
                    {
                        "path": compressed_path,
                        "source": compressed_source,
                        "codec": "xz-lzma2-crc64",
                        "compressedBytes": 34816,
                        "compressedSha256": "568accb1b1d1d10ceaac35f6e582dc22331a1e030b071b14ef92d92c519cd14d",
                        "decodedBytes": 8770291,
                        "decodedSha256": "9b4ac3fafbcc85897811dff9205210516324f28b0684ad047a7d4fefb8227c8e",
                    }
                ],
                "files": records,
                "reuses": [
                    {
                        "path": reuse_path,
                        "source": reuse_source,
                        "bytes": 372298,
                        "sha256": reuse_digest,
                    }
                ],
            },
            separators=(",", ":"),
        )
        + "\n"
    ).encode()
    del files[reuse_path]  # Logical manifest member retained; one physical bundled owner.
    del files[compressed_path]  # Exact original remains a logical manifest member.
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
