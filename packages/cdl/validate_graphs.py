"""Independent published CLI structural check of semantic and elaborated CXF."""

import argparse
import json
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("directory", type=Path)
parser.add_argument("--cli", default="cdl")
parser.add_argument(
    "--out",
    type=Path,
    default=Path(__file__).resolve().parent / "build/generated/cli-validation.json",
)
args = parser.parse_args()
records = []
for path in sorted(args.directory.glob("*.jsonld")):
    result = subprocess.run(
        [args.cli, "validate", "--format", "json", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    records.append(
        {
            "path": str(path),
            "exitCode": result.returncode,
            "diagnostics": json.loads(result.stdout),
            "stderr": result.stderr,
        }
    )
args.out.parent.mkdir(parents=True, exist_ok=True)
args.out.write_text(json.dumps(records, indent=2) + "\n")
assert records and all(row["exitCode"] == 0 and row["diagnostics"] == [] for row in records)
print(f"{len(records)} semantic/execution CXF graphs validate with the published CLI")
