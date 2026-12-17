"""Review FIRST saved outputs/custody only; no original or candidate imports/calls."""

import hashlib
import json
from pathlib import Path

BASE = Path("/tmp/oba-cw3-pandas-original-first-20261217")
SOURCE = Path("/tmp/oba-cw3-pandas-original-source-final-20261217")
INSTALLED = Path("/tmp/oba-cw3-pandas-original-env-20261217/lib/python3.13/site-packages")
state = json.loads((BASE / "actual/state.json").read_bytes())
items = []
for path in sorted((BASE / "actual").glob("*.json")):
    if path.name == "state.json":
        continue
    body = json.loads(path.read_bytes())
    checks = body["declaredPropertyChecks"]
    stages = ("compute", "physicalGate", "holds", "parity", "productQuality")
    parity = body["parity"]
    fields = parity["value"]["values"][2]["fields"] if parity["kind"] == "return" else None
    summary = (
        None
        if fields is None
        else {
            name: fields[name]
            for name in (
                "status",
                "applicable",
                "fault_hours",
                "fault_pct",
                "sample_count",
                "fault_sample_count",
            )
        }
    )
    items.append(
        {
            "caseId": path.stem,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "bytes": path.stat().st_size,
            "declaredChecks": len(checks),
            "failedChecks": sum(not value["pass"] for value in checks),
            "parityKind": parity["kind"],
            "summary": summary,
            "sourceExceptions": {
                name: body[name]["class"]
                for name in stages
                if name in body and body[name]["kind"] == "exception"
            },
            "warningCount": sum(len(body[name]["warnings"]) for name in stages if name in body),
        }
    )
index = json.loads((SOURCE / "source-index-before.json").read_bytes())["files"]
for name, pin in index.items():
    path = SOURCE / "source" / name
    raw = path.readlink().as_posix().encode() if path.is_symlink() else path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == pin["sha256"], name
custody = json.loads((SOURCE / "installed-custody-before.json").read_bytes())
for name, pin in custody["wheelMembers"].items():
    # Installer-created RECORD has its own before/after hash, not the wheel preimage.
    if name == "open_fdd-4.6.0.dist-info/RECORD":
        continue
    assert hashlib.sha256((INSTALLED / name).read_bytes()).hexdigest() == pin["sha256"], name
records = json.loads((SOURCE / "dependency-record-before.json").read_bytes())["distributions"]
for dist in records:
    candidates = list(INSTALLED.glob("*.dist-info/RECORD"))
    assert any(
        hashlib.sha256(path.read_bytes()).hexdigest() == dist["recordSha256"] for path in candidates
    )
for module in state["loadedOriginalModules"].values():
    assert hashlib.sha256(Path(module["path"]).read_bytes()).hexdigest() == module["sha256"]
summary = {
    "cases": len(items),
    "declaredPropertyChecks": sum(v["declaredChecks"] for v in items),
    "failedChecks": sum(v["failedChecks"] for v in items),
    "originalStageCalls": len(state["calls"]),
    "loadedOriginalModules": len(state["loadedOriginalModules"]),
    "source397Unchanged": True,
    "installedWheelMembersUnchangedExceptInstallerRecord": len(custody["wheelMembers"]) - 1,
    "installedDistributionRecordsUnchanged": len(records),
    "items": items,
    "scope": "FIRST original-only source observations; no native primary/card qualification",
}
(BASE / "first-outcome.json").write_text(json.dumps(summary, indent=2) + "\n")
assert len(items) == 25 and summary["failedChecks"] == 0
print(json.dumps({key: value for key, value in summary.items() if key != "items"}))
print(json.dumps([value for value in items if value["sourceExceptions"] or value["warningCount"]]))
