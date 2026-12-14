"""Exact independent trace comparison, including original and authorized hidden timer events."""

import argparse
import hashlib
import json
from pathlib import Path
from packages.cdl.generator.trace_contract import aligned

parser = argparse.ArgumentParser()
parser.add_argument("results", type=Path)
parser.add_argument("native", type=Path)
parser.add_argument("--bundle", type=Path, required=True)
parser.add_argument("--out", type=Path, required=True)
args = parser.parse_args()
args.out.unlink(missing_ok=True)
inputs = [args.results, args.native, args.bundle]
before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
rows = json.loads(args.results.read_text())["cases"]
native = json.loads(args.native.read_text())
aligned(json.loads(args.bundle.read_text()), rows, native["cases"])
lookup = {(r["ruleId"], r["caseId"]): r["actual"] for r in native["cases"]}
records = []
for row in rows:
    key = (row["ruleId"], row["caseId"])
    expected = lookup[key]
    actual = row.get("actual")
    differences = []
    if actual is None:
        differences.append(row.get("unsupported", "No actual output"))
    else:
        differences.extend(
            field
            for field in ["raw", "confirmed", "summary", "diagnostics"]
            if actual[field] != expected[field]
        )
        timeline = actual["timeline"]
        for name, source in [
            ("timestamps", "timestamp"),
            ("raw", "raw"),
            ("confirmed", "confirmed"),
        ]:
            if [r[source] for r in timeline] != expected["timeline"][name]:
                differences.append("timeline." + name)
    records.append(
        {
            "ruleId": key[0],
            "caseId": key[1],
            "pass": not differences,
            "differences": differences,
        }
    )
if before != {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}:
    raise ValueError("Trace inputs changed during comparison")
args.out.parent.mkdir(parents=True, exist_ok=True)
args.out.write_text(
    json.dumps({"nativeSourcePins": native["sourcePins"], "cases": records}, indent=2) + "\n"
)
failures = [r for r in records if not r["pass"]]
print(f"Exact native comparison: {len(records) - len(failures)}/{len(records)}")
for row in failures:
    print(row["ruleId"], row["caseId"], row["differences"])
raise SystemExit(bool(failures))
