"""Offline byte/source-projection validation, no implementation imports or execution."""

from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import csv
import hashlib
import io
import json
import tarfile

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).parent / "_generated"
PROFILE = "openfdd-condenser-water-postgres-16b34032-v1"


class Number(str):
    pass


def read(raw):
    return json.loads(raw, parse_int=Number, parse_float=Number)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def original(reference):
    if "path" in reference:
        raw = (ROOT / reference["path"]).read_bytes()
    else:
        archive = ROOT / reference["archive"]
        assert sha(archive.read_bytes()) == reference["archiveSha256"]
        with tarfile.open(archive) as stream:
            raw = stream.extractfile(reference["member"]).read()
    assert sha(raw) == reference["sha256"]
    return read(raw)


ledger = json.loads((OUT / "source-wire-ledger.json").read_bytes())
assert len(ledger) == len({(r["ruleId"], r["id"]) for r in ledger}) == 73
source_errors = 0
for row in ledger:
    hand = original(row["originalHand"])
    source = original(row["originalSource"])
    bodies = {}
    for name in ["request", "expected"]:
        data = (OUT / row[name]["path"]).read_bytes()
        assert sha(data) == row[name]["sha256"] and len(data) == row[name]["bytes"]
        bodies[name] = read(data)
    request, expected = bodies["request"], bodies["expected"]
    assert request["profileId"] == expected["profileId"] == PROFILE
    assert request["ruleId"] == expected["ruleId"] == "openfdd." + row["ruleId"].lower()
    assert request["parameterization"]["overrides"] == hand["request"]["sourceTunerOverrides"]
    assert request["parameterization"]["pollSeconds"] == hand["request"]["pollSeconds"]
    assert len(request["rows"]) == len(hand["request"]["rows"])
    for actual, old in zip(request["rows"], hand["request"]["rows"]):
        delta = datetime.fromisoformat(actual["timestamp_utc"]) - datetime(
            1970, 1, 1, tzinfo=timezone.utc
        )
        assert (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds == int(
            old["seconds"]
        ) * 1000000
        assert actual["equipment_id"] == old["equipment_id"]
        assert {
            k: v for k, v in actual.items() if k not in ["equipment_id", "timestamp_utc"]
        } == old["values"]
    hardware = {}
    for binding in request["bindings"]:
        identity = binding["sourceEquipmentId"]
        assert identity not in hardware and binding["hardwareRef"] not in hardware.values()
        assert binding["physicalQualification"]["qualificationKind"] == "synthetic-hand-fixture"
        assert set(binding["roles"]) == set(hand["request"]["rows"][0]["values"])
        hardware[identity] = binding["hardwareRef"]
    assert set(hardware) == {r["equipment_id"] for r in hand["request"]["rows"]}
    if source["sqlstate"] is None:
        expected_groups = sorted(
            source["rows"], key=lambda r: (r["equipment_id"] is not None, r["equipment_id"] or "")
        )
        assert len(expected["groups"]) == len(expected_groups)
        for actual, old in zip(expected["groups"], expected_groups):
            assert actual == {
                "equipmentId": hardware[old["equipment_id"]],
                "sourceEquipmentId": old["equipment_id"],
                "aggregate": old,
            }
    else:
        assert expected["error"] == {
            "code": "source_execution_error",
            "path": "",
            "sqlState": source["sqlstate"],
        }
        assert source["sqlstate"] == "22003"
        source_errors += 1
assert Counter(r["epoch"] for r in ledger) == {
    "original-first68": 68,
    "later-fan4": 4,
    "later-unicode1": 1,
}
# Exact lexical depth, independent of any proposed JSON decoder.
admission = json.loads((OUT / "admission-controls.json").read_bytes())


def depth(value):
    if isinstance(value, dict):
        return 1 + max([depth(v) for v in value.values()], default=0)
    if isinstance(value, list):
        return 1 + max([depth(v) for v in value], default=0)
    return 0


for row in admission:
    raw = (OUT / row["request"]).read_bytes()
    assert sha(raw) == row["sha256"]
    if row["id"].startswith("ignored-alias-depth-"):
        assert depth(read(raw)) == int(row["id"].rsplit("-", 1)[1])
    if row["id"] == "quoted-braces-not-containers":
        assert depth(read(raw)) < 95
for row in json.loads((OUT / "bound-controls.json").read_bytes()):
    assert sha((OUT / row["request"]).read_bytes()) == row["sha256"]
    assert (OUT / row["sourceReference"]).is_file()
base = read((OUT / "source-wire/cw-apr-1/healthy/request.json").read_bytes())
for adapter in ["source-history-v1", "bound-series-v1"]:
    folder = OUT / "csv-files" / adapter
    rows = list(csv.DictReader(io.StringIO((folder / "history.csv").read_text())))
    assert len(rows) == len(base["rows"])
    for actual, old in zip(rows, base["rows"]):
        assert actual["timestampUtc"] == old["timestamp_utc"]
        for role in base["bindings"][0]["roles"]:
            assert read(actual[role]) == old[role]
        if adapter == "source-history-v1":
            assert read(actual["sourceEquipmentKey"]) == old["equipment_id"]
summary = {
    "scope": "offline independent original-byte/lexeme/body projection checks, not evaluator conformance",
    "sourceHistoryProjections": 73,
    "sourceErrorProjectionsCodePathSqlstateOnly": source_errors,
    "epochs": dict(Counter(r["epoch"] for r in ledger)),
    "admissionControls": len(admission),
    "depth95_96_97Exact": True,
    "boundControls": 8,
    "csvHealthyEncodingRoutes": 2,
    "candidateCalls": 0,
    "sourceQueries": 0,
}
(OUT / "offline-receipt.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary))
