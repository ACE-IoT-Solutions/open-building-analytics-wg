"""Independent typed lexical projection checks; no detector or source execution."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import hashlib
import json
import tarfile

ROOT = Path(__file__).parent
DATA = ROOT / "docs/plans/cw3-public-profile-proposal-20261217/wire-freeze/_generated"


class Numeric(str):
    pass


def load(raw):
    return json.loads(raw, parse_int=Numeric, parse_float=Numeric)


def equal(left, right):
    assert type(left) is type(right), (type(left), type(right))
    if isinstance(left, dict):
        assert set(left) == set(right)
        for key in left:
            equal(left[key], right[key])
    elif isinstance(left, list):
        assert len(left) == len(right)
        for a, b in zip(left, right):
            equal(a, b)
    else:
        assert left == right


def original(ref):
    if "path" in ref:
        raw = (ROOT / ref["path"]).read_bytes()
    else:
        archive = ROOT / ref["archive"]
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == ref["archiveSha256"]
        with tarfile.open(archive) as stream:
            raw = stream.extractfile(ref["member"]).read()
    assert hashlib.sha256(raw).hexdigest() == ref["sha256"]
    return load(raw)


ledger = json.loads((DATA / "source-wire-ledger.json").read_bytes())
assert len(ledger) == len({(r["ruleId"], r["id"]) for r in ledger}) == 73
epochs = Counter()
errors = 0
numeric_cells = 0
for item in ledger:
    epochs[item["epoch"]] += 1
    hand, source = original(item["originalHand"]), original(item["originalSource"])
    bodies = {}
    for kind in ("request", "expected"):
        ref = item[kind]
        raw = (DATA / ref["path"]).read_bytes()
        assert len(raw) == ref["bytes"]
        assert hashlib.sha256(raw).hexdigest() == ref["sha256"]
        bodies[kind] = load(raw)
    req, wanted = bodies["request"], bodies["expected"]
    equal(req["parameterization"]["overrides"], hand["request"]["sourceTunerOverrides"])
    assert list(req["parameterization"]["overrides"]) == list(hand["request"]["sourceTunerOverrides"])
    equal(req["parameterization"]["pollSeconds"], hand["request"]["pollSeconds"])
    assert len(req["rows"]) == len(hand["request"]["rows"])
    for actual, old in zip(req["rows"], hand["request"]["rows"]):
        equal(actual["equipment_id"], old["equipment_id"])
        cells = {k: v for k, v in actual.items() if k not in ("equipment_id", "timestamp_utc")}
        equal(cells, old["values"])
        numeric_cells += sum(isinstance(v, Numeric) for v in cells.values())
        delta = datetime.fromisoformat(actual["timestamp_utc"]) - datetime(1970, 1, 1, tzinfo=timezone.utc)
        assert (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds == int(old["seconds"]) * 1000000
    hardware = {b["sourceEquipmentId"]: b["hardwareRef"] for b in req["bindings"]}
    assert len(hardware) == len(req["bindings"]) == len(set(hardware.values()))
    assert set(hardware) == {r["equipment_id"] for r in hand["request"]["rows"]}
    if source["sqlstate"] is None:
        groups = sorted(source["rows"], key=lambda r: (r["equipment_id"] is not None, r["equipment_id"] or ""))
        expected = {"profileId": req["profileId"], "ruleId": req["ruleId"], "groups": [
            {"equipmentId": hardware[g["equipment_id"]], "sourceEquipmentId": g["equipment_id"], "aggregate": g}
            for g in groups
        ]}
        equal(wanted, expected)
    else:
        errors += 1
        assert source["sqlstate"] == "22003"
        equal(wanted, {"profileId": req["profileId"], "ruleId": req["ruleId"], "error": {
            "code": "source_execution_error", "path": "", "sqlState": "22003"
        }})
assert dict(epochs) == {"original-first68": 68, "later-fan4": 4, "later-unicode1": 1}
receipt = {"sourceProjections": 73, "successfulFullEnvelopes": 73 - errors,
           "errorCodePathSqlstateProjections": errors, "numericCellsTypeAndLexemeExact": numeric_cells,
           "epochs": dict(epochs), "detectorCalls": 0, "sourceQueries": 0}
(ROOT / "root-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps(receipt))
