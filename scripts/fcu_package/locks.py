"""Audit complete resolved dependency identities across offline package/install locks."""

import difflib
import hashlib
import json
from pathlib import Path
import tomllib


def inventory(path):
    rows = tomllib.loads(path.read_text())["package"]
    result = {}
    for row in rows:
        key = (row["name"], row["version"], row.get("source", "local"))
        if key in result:
            raise ValueError("Duplicate resolved dependency identity")
        result[key] = row.get("checksum")
    return result


def audit(baseline, locks, out):
    out.mkdir(parents=True, exist_ok=False)
    before = inventory(baseline)
    (out / "baseline.Cargo.lock").write_bytes(baseline.read_bytes())
    records = []
    for index, path in enumerate(locks):
        after = inventory(path)
        added = sorted(after.keys() - before.keys())
        changed = [key for key in after.keys() & before.keys() if after[key] != before[key]]
        if added or changed:
            raise ValueError(
                f"Resolved dependency versions/sources/checksums changed: {path}: {added}, {changed}"
            )
        # Every retained package has exactly its baseline name/version/source/checksum.
        saved = out / f"final-{index}.Cargo.lock"
        saved.write_bytes(path.read_bytes())
        (out / f"lock-{index}.diff").write_text(
            "".join(
                difflib.unified_diff(
                    baseline.read_text().splitlines(keepends=True),
                    path.read_text().splitlines(keepends=True),
                    fromfile="baseline.Cargo.lock",
                    tofile=str(path),
                )
            )
        )
        records.append(
            {
                "path": str(path),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "retainedPackages": len(after),
                "prunedUnusedPackages": sorted(before.keys() - after.keys()),
                "newOrChangedResolvedPackages": [],
                "inventory": [
                    {"name": key[0], "version": key[1], "source": key[2], "checksum": after[key]}
                    for key in sorted(after)
                ],
            }
        )
    receipt = {
        "baselineSha256": hashlib.sha256(baseline.read_bytes()).hexdigest(),
        "baselinePackages": len(before),
        "locks": records,
        "allowedChanges": "Unused pruning and local patch metadata normalization only",
        "registryVersionSourceChecksumChanges": 0,
    }
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


if __name__ == "__main__":
    import sys

    proof = Path(sys.argv[1])
    stage = proof / "extracted-cli-source-correct"
    audit(
        proof / "source-correct/fixture/Cargo.lock",
        [
            stage / "package-workspace/Cargo.lock",
            stage / "cli/oba-cli-0.1.0/Cargo.lock",
            stage / "actual-nim/core/oba-rules-0.1.0/Cargo.lock",
            stage / "negative-card/core/oba-rules-0.1.0/Cargo.lock",
        ],
        stage / "lock-audit",
    )
