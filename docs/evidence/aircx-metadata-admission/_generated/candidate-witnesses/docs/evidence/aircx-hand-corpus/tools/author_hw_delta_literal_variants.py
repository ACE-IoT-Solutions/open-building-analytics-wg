"""Serialize literal hand variants; never evaluates a diagnostic predicate."""

from pathlib import Path
from copy import deepcopy
import json

B = Path("/tmp/oba-aircx-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
seed = B / "cases/hw-low-delta-default-fault"
a = json.loads((seed / "case.json").read_text())
e = json.loads((seed / "expected.json").read_text())
scalars = {}
for p in B.glob("scalar-*.json"):
    for w in json.loads(p.read_text()).get("witnesses", []):
        scalars[w["id"]] = w
specs = [
    (
        "healthy",
        "Paired20°F gives deficit0; strict >10 does not hold.",
        130,
        20,
        "0x1.4000000000000p+4",
        0,
        "0x0.0p+0",
    ),
    (
        "boundary",
        "Paired10°F gives deficit10; equality to allowance is healthy.",
        140,
        10,
        "0x1.4000000000000p+3",
        10,
        "0x1.4000000000000p+3",
    ),
]
for kind, basis, returnf, delta, dh, deficit, fh in specs:
    c = deepcopy(a)
    x = deepcopy(e)
    c["id"] = "hw-low-delta-default-" + kind
    c["kind"] = kind
    c["title"] = basis
    c["basis"]["derivation"] = a["basis"]["derivation"].replace(
        "Each paired difference is5°F exactly. The chronological sum of25 copies5 is125 exactly and125/25=5. Deficit20-5=15>10 is true.",
        basis + " All25 identical paired values give the same exact temporal mean.",
    )
    c["basis"]["canonicalWireWitnessIds"] = ["psi:10", "°F:150", f"°F:{returnf}"]
    c["input"]["blocks"][0]["values"]["return"] = scalars[f"°F:{returnf}"][
        "canonicalValue"
    ]
    record = x["envelope"]["completedRecords"][0]
    record["status"] = "pass"
    record["components"][0]["state"] = "known_false"
    record["metrics"]["meanPairedWaterDelta"].update(value=delta, wireHex=dh)
    record["metrics"]["deltaDeficit"].update(value=deficit, wireHex=fh)
    d = B / "cases" / c["id"]
    d.mkdir()
    for n, o in [("case.json", c), ("expected.json", x)]:
        (d / n).write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n")
# Known OFF deliberately skips all unused measurement conversion/arithmetic.
c = deepcopy(a)
x = deepcopy(e)
c.update(
    id="hw-low-delta-proof-off",
    kind="gate-off",
    title="Known boiler OFF skips unused missing parent means",
)
c["basis"]["derivation"] = (
    "All25 explicit boiler statuses are0. HW OFF excludes before reading pressure, temperatures or pumps. Thus null unused cells do not create missing evidence or overflow; no bank starts, no result/pending/aborted bank is invented."
)
c["basis"]["canonicalWireWitnessIds"] = []
v = c["input"]["blocks"][0]["values"]
v.update(proof=0, pressure=None, pumps=None, supply=None, **{"return": None})
x["envelope"]["completedRecords"] = []
obs = x["observationBlocks"][0]["value"]
obs.update(
    proof="off",
    parentEligibility="excluded",
    collectionEligibility="excluded",
    reason="proof_off",
)
d = B / "cases" / c["id"]
d.mkdir()
for n, o in [("case.json", c), ("expected.json", x)]:
    (d / n).write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n")
# A single required first-row hole cannot become an invented complete window.
c = deepcopy(a)
x = deepcopy(e)
c.update(
    id="hw-low-delta-first-return-hole",
    kind="missing",
    title="Missing return at first row leaves only a6900-second pending bank",
)
c["basis"]["derivation"] = (
    "First row return cohort is missing, so parent unknown and no bank exists. The24 following complete rows span300..7200s=6900s, shorter than7200s: no completed verdict. The actual nonempty pending bank has24 samples. No point drops from a mean; no aborted bank exists before first admission."
)
v = deepcopy(c["input"]["blocks"][0]["values"])
v["return"] = None
c["input"]["blocks"] = [
    {
        "startMicroseconds": "0",
        "stepMicroseconds": "300000000",
        "repeat": 1,
        "values": v,
    },
    {
        "startMicroseconds": "300000000",
        "stepMicroseconds": "300000000",
        "repeat": 24,
        "values": deepcopy(a["input"]["blocks"][0]["values"]),
    },
]
x["envelope"]["completedRecords"] = []
x["envelope"]["pendingState"] = [
    {
        "collectorId": "hw.temperature",
        "kind": "window",
        "bounds": {
            "firstSampleMicros": "300000000",
            "lastSampleMicros": "7200000000",
            "sampleCount": 24,
            "spanMicroseconds": "6900000000",
        },
        "reason": "window_pending",
        "calendar": None,
        "qualityIssues": [],
    }
]
normal = deepcopy(x["observationBlocks"][0]["value"])
bad = deepcopy(normal)
bad.update(
    parentEligibility="unknown",
    collectionEligibility="unknown",
    reason="missing_evidence",
    unavailableCohortIds=["return"],
)
x["observationBlocks"] = [{"repeat": 1, "value": bad}, {"repeat": 24, "value": normal}]
d = B / "cases" / c["id"]
d.mkdir()
for n, o in [("case.json", c), ("expected.json", x)]:
    (d / n).write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n")
