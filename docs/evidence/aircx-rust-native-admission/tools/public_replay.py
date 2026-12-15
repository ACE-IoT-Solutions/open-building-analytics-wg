"""Strict replay through actual production APIs; immutable literals, no new expectations."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from literal_replay import read_cases, differences

CLI = (
    sys.argv[2]
    if len(sys.argv) > 2
    else "/tmp/oba-aircx-rust-validation-20261215/target/debug/oba-cli"
)
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=False)
cases = read_cases()
assert len(cases) == len({x[0] for x in cases}) == 454
requests = "".join(json.dumps(r, allow_nan=False) + "\n" for _, r, _ in cases)
(OUT / "requests.jsonl").write_text(requests)
node_requests = "".join(
    json.dumps(
        {
            "id": r["conditionId"],
            "requestJSON": json.dumps(
                {k: v for k, v in r.items() if k != "conditionId"}, allow_nan=False
            ),
        }
    )
    + "\n"
    for _, r, _ in cases
)
lanes = {
    "external-core": [
        "/tmp/oba-aircx-rust-external-20261215/target/debug/oba-aircx-external-proof"
    ],
    "compiled-wasm": ["node", str(Path(__file__).with_name("wasm_replay.cjs"))],
}
reports = {}
for name, command in lanes.items():
    run = subprocess.run(
        command,
        input=node_requests if name == "compiled-wasm" else requests,
        capture_output=True,
        text=True,
    )
    (OUT / f"{name}-raw.jsonl").write_text(run.stdout)
    (OUT / f"{name}-stderr.log").write_text(run.stderr)
    assert run.returncode == 0, (name, run.stderr)
    lines = run.stdout.splitlines()
    assert len(lines) == 454
    failures = []
    for (cid, _, expected), line in zip(cases, lines, strict=True):
        d = differences(json.loads(line), expected)
        if d:
            failures.append({"id": cid, "differences": d})
    reports[name] = {
        "cases": 454,
        "passed": 454 - len(failures),
        "failures": failures,
        "rawSha256": hashlib.sha256(run.stdout.encode()).hexdigest(),
    }
# The maintained CLI deliberately accepts one JSON request file, with availability before IO.
raw = []
errors = []
failures = []
request_file = OUT / "current-request.json"
for cid, r, expected in cases:
    request_file.write_text(
        json.dumps({k: v for k, v in r.items() if k != "conditionId"}, allow_nan=False)
    )
    run = subprocess.run(
        [
            CLI,
            "aircx",
            "--rule",
            r["conditionId"],
            "--request",
            str(request_file),
        ],
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, (cid, run.stderr, run.stdout)
    d = differences(json.loads(run.stdout), expected)
    raw.append(run.stdout)
    errors.append(run.stderr)
    if d:
        failures.append({"id": cid, "differences": d})
request_file.unlink()
(OUT / "cli-raw.jsonl").write_text("".join(raw))
(OUT / "cli-stderr.log").write_text("".join(errors))
reports["normal-cli"] = {
    "cases": 454,
    "passed": 454 - len(failures),
    "failures": failures,
    "rawSha256": hashlib.sha256("".join(raw).encode()).hexdigest(),
}
(OUT / "report.json").write_text(json.dumps(reports, indent=2) + "\n")
print(
    json.dumps(
        {
            k: {"cases": v["cases"], "passed": v["passed"], "rawSha256": v["rawSha256"]}
            for k, v in reports.items()
        },
        indent=2,
    )
)
assert all(x["passed"] == 454 for x in reports.values())
