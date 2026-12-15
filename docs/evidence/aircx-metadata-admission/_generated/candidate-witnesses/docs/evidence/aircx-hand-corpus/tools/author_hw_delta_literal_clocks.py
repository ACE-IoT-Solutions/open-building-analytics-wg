"""Literal clock/bank hand cases; serialization only, no bank evaluator."""

from pathlib import Path
from copy import deepcopy
import json

B = Path("/tmp/oba-aircx-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
seed = B / "cases/hw-low-delta-default-fault"
a = json.loads((seed / "case.json").read_text())
e = json.loads((seed / "expected.json").read_text())
v = a["input"]["blocks"][0]["values"]
# A600-second link interrupts a pre-existing bank. The complete new25-row bank
# independently closes7200s after its3900s seed, at11100s.
c = deepcopy(a)
x = deepcopy(e)
c.update(
    id="hw-low-delta-gap-reseed",
    kind="gap",
    title="Gap interrupts12 accepted rows; a fresh120-minute bank closes independently",
)
c["basis"]["derivation"] = (
    "Rows0..3300s at300s cadence give12 samples spanning3300s. Destination3900s follows a600s gap, exceeding fixed300s: preserve abort bounds0/3300/count12 and restart at3900. New25 rows3900..11100 span7200s and meet count20. Constant wire paired5°F gives deficit15>10; final record is fault. The data_gap reason belongs only to the destination row; last row closes/clears the new bank."
)
c["input"]["blocks"] = [
    {
        "startMicroseconds": "0",
        "stepMicroseconds": "300000000",
        "repeat": 12,
        "values": v,
    },
    {
        "startMicroseconds": "3900000000",
        "stepMicroseconds": "300000000",
        "repeat": 25,
        "values": v,
    },
]
x["envelope"]["inputCount"] = 37
r = x["envelope"]["completedRecords"][0]
r["bounds"] = {
    "firstSampleMicros": "3900000000",
    "lastSampleMicros": "11100000000",
    "sampleCount": 25,
    "spanMicroseconds": "7200000000",
}
r["emittedAtMicros"] = "11100000000"
x["envelope"]["abortedBanks"] = [
    {
        "collectorId": "hw.temperature",
        "bounds": {
            "firstSampleMicros": "0",
            "lastSampleMicros": "3300000000",
            "sampleCount": 12,
            "spanMicroseconds": "3300000000",
        },
        "interruptedAtMicros": "3900000000",
        "reason": "data_gap",
    }
]
normal = x["observationBlocks"][0]["value"]
gap = deepcopy(normal)
gap["reason"] = "data_gap"
x["observationBlocks"] = [
    {"repeat": 12, "value": normal},
    {"repeat": 1, "value": gap},
    {"repeat": 24, "value": normal},
]
d = B / "cases" / c["id"]
d.mkdir()
for n, o in [("case.json", c), ("expected.json", x)]:
    (d / n).write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n")
# No interpolation/duration weighting: one extra half-step observation remains
# one ordinary sample;26 copies5 have exact sum130 and mean5.
c = deepcopy(a)
x = deepcopy(e)
c.update(
    id="hw-low-delta-irregular-count",
    kind="irregular",
    title="An extra half-step adds one observed value, with no duration weighting",
)
c["basis"]["derivation"] = (
    "Observations0..3000 every300s give11rows;3150 adds one;3300..7200 every300s adds14, total26. Gaps150/300 are admissible. Append-current closure is7200s with count26/span7200. Each paired value is5°F, sum130/26=5 exact; deficit15>10 fault. No synthetic observations or duration weighting occur."
)
c["input"]["blocks"] = [
    {
        "startMicroseconds": "0",
        "stepMicroseconds": "300000000",
        "repeat": 11,
        "values": v,
    },
    {
        "startMicroseconds": "3150000000",
        "stepMicroseconds": "300000000",
        "repeat": 1,
        "values": v,
    },
    {
        "startMicroseconds": "3300000000",
        "stepMicroseconds": "300000000",
        "repeat": 14,
        "values": v,
    },
]
x["envelope"]["inputCount"] = 26
x["envelope"]["completedRecords"][0]["bounds"]["sampleCount"] = 26
x["observationBlocks"][0]["repeat"] = 26
d = B / "cases" / c["id"]
d.mkdir()
for n, o in [("case.json", c), ("expected.json", x)]:
    (d / n).write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n")
# Correct literal prose for the two independently selected thermal alternatives.
for name, ret, delta, deficit in [("healthy", 130, 20, 0), ("boundary", 140, 10, 10)]:
    p = B / f"cases/hw-low-delta-default-{name}/case.json"
    c = json.loads(p.read_text())
    c["basis"]["derivation"] = (
        f"Scalar witnesses deliver exact150°F supply and{ret}°F return from canonical°C. Every paired difference is{delta}°F;25 identical values have that exact mean. Deficit20-{delta}={deficit}, so strict >10 is false. The inclusive append-current default window has25 observations0..7200s at300s cadence, count>=20 and no gap; it closes at7200s and clears. All global parent envelopes and proof are valid. Absent optional target makes only the companion unassessed."
    )
    p.write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n")
