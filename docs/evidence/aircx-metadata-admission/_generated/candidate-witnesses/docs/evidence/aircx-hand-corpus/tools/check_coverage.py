"""Verify audit identity, shapes and references only; no detector arithmetic."""

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

ROOT = Path("/tmp/oba-aircx-reviewed-hand-corpus-20261214")
B = ROOT / "docs/evidence/aircx-hand-corpus"
ledger = B / "coverage-ledger"
rows = []
for name in ["operational121", "source30", "clock23"]:
    rows.extend(json.loads((ledger / (name + ".json")).read_text())["records"])
assert len(rows) == 174
assert len({(r["authority"], r["id"]) for r in rows}) == 174
for row in rows:
    source = ROOT / row["sourcePath"]
    assert hashlib.sha256(source.read_bytes()).hexdigest() == row.get(
        "sourceSha256", row.get("sourceFileSha256")
    )
    for identifier in row["caseIds"]:
        case = json.loads((B / "cases" / identifier / "case.json").read_text())
        assert case["id"] == identifier
by_condition = defaultdict(list)
for folder in sorted((B / "cases").iterdir()):
    c = json.loads((folder / "case.json").read_text())
    by_condition[c["conditionId"]].append(c)
assert len(by_condition) == 17
minimum = {"fault", "healthy", "boundary", "missing", "gap", "irregular", "gate-off"}
assert all(
    minimum <= {case["kind"] for case in cases} for cases in by_condition.values()
)
# Current operative inputs/expectations from all previous layers are immutable.
prior = Path(
    "/tmp/oba-aircx-final-hand-corpus-20261214/docs/evidence/aircx-hand-corpus/cases"
)
old_count = 0
for source in prior.glob("*/*.json"):
    assert (
        source.read_bytes()
        == (B / "cases" / source.parent.name / source.name).read_bytes()
    ), source
    old_count += 1
assert old_count == 644
print(
    json.dumps(
        {
            "ledgerControls": 174,
            "wholeCases": sum(map(len, by_condition.values())),
            "conditions": 17,
            "allSevenKindsEach": True,
            "original322CasesInputExpectedExact": True,
            "ledgerStatusCounts": dict(Counter(r["status"] for r in rows)),
            "numericalEvaluation": False,
        }
    )
)
