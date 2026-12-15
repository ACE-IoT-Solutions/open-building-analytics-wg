"""Compare actual WASM with frozen literals and pre-extraction outputs; no detector math."""

import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "docs/evidence/aircx-rust-native-admission/tools"))
from literal_replay import differences, read_cases  # noqa: E402

cases = read_cases()
requests = "".join(
    json.dumps(
        {
            "id": row["conditionId"],
            "requestJSON": json.dumps(
                {key: value for key, value in row.items() if key != "conditionId"},
                allow_nan=False,
            ),
        }
    )
    + "\n"
    for _, row, _ in cases
)
script = r"""
import {readFileSync} from 'node:fs'; import {pathToFileURL} from 'node:url';
const root=process.argv[1], w=await import(pathToFileURL(root+'/web/pkg/oba_wasm.js'));
w.initSync({module:readFileSync(root+'/web/pkg/oba_wasm_bg.wasm')});
for(const line of readFileSync(0,'utf8').trimEnd().split('\n')) {
 const {id,requestJSON}=JSON.parse(line); console.log(w.run_aircx(id,requestJSON));
}
"""
run = subprocess.run(
    ["node", "--input-type=module", "-e", script, sys.argv[1]],
    input=requests,
    text=True,
    capture_output=True,
    check=True,
)
current = run.stdout.splitlines()
before_path = (
    ROOT / "docs/evidence/aircx-rust-native-admission/_generated/compiled-wasm-raw.jsonl.gz"
)
before = gzip.decompress(before_path.read_bytes()).decode().splitlines()
assert len(current) == len(before) == len(cases) == 454
for (case_id, _, expected), old, new in zip(cases, before, current, strict=True):
    for authority, reference in [("literal", expected), ("before", json.loads(old))]:
        result = differences(json.loads(new), reference)
        assert not result, (case_id, authority, result)
out = ROOT / "docs/evidence/aircx-csv-config-priority/_generated"
(out / "wasm-after.jsonl.gz").write_bytes(gzip.compress(run.stdout.encode(), mtime=0))
(out / "kernel-before-after.json").write_text(
    json.dumps(
        {
            "cases": 454,
            "literalPassed": 454,
            "beforePassed": 454,
            "comparison": "exact ten fields/types/F64bits/keys/arrayorder/NULL/strings",
            "beforeGzipSha256": hashlib.sha256(before_path.read_bytes()).hexdigest(),
            "afterRawSha256": hashlib.sha256(run.stdout.encode()).hexdigest(),
        },
        indent=2,
    )
    + "\n"
)
print("454 literal +454 pre-extraction outputs bit-exact")
