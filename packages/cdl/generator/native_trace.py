"""Independent native execution trace for comparison, never writes fixture expectations."""

import argparse
import hashlib
import json
from pathlib import Path
import sys
from packages.cdl.generator.trace_contract import identities

parser = argparse.ArgumentParser()
parser.add_argument("--native-root", type=Path, required=True)
parser.add_argument("--bundle", type=Path, required=True)
parser.add_argument("--out", type=Path, required=True)
args = parser.parse_args()
sys.path.insert(0, str(args.native_root / "packages/python/src"))
import pandas as pd  # noqa: E402
from open_building_analytics import run  # noqa: E402

if (
    not Path(run.__code__.co_filename)
    .resolve()
    .is_relative_to((args.native_root / "packages/python/src").resolve())
):
    raise ValueError("Native trace imported a different Python source tree")


def source_pins():
    return {
        p.relative_to(args.native_root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted((args.native_root / "packages/python/src").rglob("*.py"))
    }


before = source_pins()
bundle_sha = hashlib.sha256(args.bundle.read_bytes()).hexdigest()
bundle = json.loads(args.bundle.read_text())
identities(bundle)
records = []
for c in bundle:
    frame = pd.DataFrame(
        [row["roles"] for row in c["frames"]],
        columns=pd.Index([str(r["name"]) for r in c["card"]["roles"]["required"]]),
    )
    frame.index = pd.to_datetime([row["timestamp"] for row in c["frames"]], unit="s", utc=True)
    records.append(
        {
            "ruleId": c["ruleId"],
            "caseId": c["caseId"],
            "actual": run(c["ruleId"], frame, c["params"]).as_dict(),
        }
    )
sources = source_pins()
if sources != before or hashlib.sha256(args.bundle.read_bytes()).hexdigest() != bundle_sha:
    raise ValueError("Native source/bundle changed during trace execution")
args.out.parent.mkdir(parents=True, exist_ok=True)
args.out.write_text(
    json.dumps(
        {
            "nativeSourceRoot": str(args.native_root),
            "sourcePins": sources,
            "bundleSha256": bundle_sha,
            "cases": records,
        },
        indent=2,
        allow_nan=False,
    )
    + "\n"
)
print(f"Native independent trace: {len(records)} cases, {len(sources)} source pins")
