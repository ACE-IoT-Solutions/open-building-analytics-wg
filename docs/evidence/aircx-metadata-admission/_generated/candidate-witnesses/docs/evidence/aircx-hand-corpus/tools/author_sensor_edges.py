"""Serialize literal sensor timing/latch hand controls; no state-machine evaluator."""

from pathlib import Path
from copy import deepcopy
import json

B = Path("/tmp/oba-aircx-full-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
MIX = "econ.sensor.mixing"
OPEN = "econ.sensor.fully-open"


def load(name):
    p = B / "cases" / name
    return json.loads((p / "case.json").read_text()), json.loads(
        (p / "expected.json").read_text()
    )


def write(c, x):
    p = B / "cases" / c["id"]
    p.mkdir()
    for n, o in [("case.json", c), ("expected.json", x)]:
        (p / n).write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n")


def block(first, step, count, values):
    return {
        "startMicroseconds": first,
        "stepMicroseconds": step,
        "repeat": count,
        "values": deepcopy(values),
    }


def ob(n, row):
    return {"repeat": n, "value": deepcopy(row)}


def bd(first, last, count, span):
    return {
        "firstSampleMicros": first,
        "lastSampleMicros": last,
        "sampleCount": count,
        "spanMicroseconds": span,
    }


def pend(col, bounds, reason="window_pending"):
    return {
        "collectorId": col,
        "kind": "window",
        "bounds": bounds,
        "reason": reason,
        "calendar": None,
        "qualityIssues": [],
    }


def row(qual="unknown", mix=False, op=False, mp=None, fp=None):
    return {
        "localDate": "1970-01-01",
        "proof": "on",
        "parentEligibility": "eligible",
        "collectionEligibility": "collecting",
        "dailyEligibility": None,
        "reason": None,
        "unavailableCohortIds": [],
        "sensorQualification": qual,
        "sensorLatches": {"mixing": mix, "fullyOpen": op},
        "sensorPassAtMicros": {"mixing": mp, "fullyOpen": fp},
    }


def av(n, h):
    return {"state": "available", "value": n, "wireHex": h, "unit": "°F difference"}


# Twenty exactly:19rows0..1620/90 plus1800, not a strict>20 gate.
c, x = load("econ-sensor-mixing-fault")
v = c["input"]["blocks"][0]["values"]
c.update(
    id="econ-sensor-mixing-count20",
    kind="boundary",
    title="Mixing inclusive20 samples at1800seconds",
)
c["input"]["blocks"] = [
    block("0", "90000000", 19, v),
    block("1800000000", "90000000", 1, v),
]
c["basis"]["derivation"] = (
    "Nineteen observations0..1620 every90s plus original1800s give exactly20, span1800 with lastgap180<=300. Inclusive>=20 mixing gate assesses: constant paired9/27 have exact means9/27, first conjunction true, fault. This kills a strict>20 gate. No fully-open timer at damper50."
)
x["envelope"]["inputCount"] = 20
x["envelope"]["completedRecords"][0]["bounds"]["sampleCount"] = 20
x["observationBlocks"] = [ob(19, row()), ob(1, row("blocked_problem", mix=True))]
write(c, x)
# Fully-open strict20 is pending;21 nextrow is already covered by open-fault.
c, x = load("econ-sensor-open-fault")
v = c["input"]["blocks"][0]["values"]
c.update(
    id="econ-sensor-open-count20-pending",
    kind="boundary",
    title="Exactly20 poststabilization open rows do not assess",
)
c["input"]["blocks"][0]["repeat"] = 25
c["basis"]["derivation"] = (
    "Known open damper100 seeds timer0;300..1440 at60s cadence are exactly20 accepted poststabilization rows. Strict>20 fails, so no open test/pass/latch/result. Mixing independently has25 rows0..1440/span1440, also pending. Both pending banks retain actual bounds; no healthy assumption for unassessed open test."
)
x["envelope"].update(inputCount=25, completedRecords=[])
x["envelope"]["pendingState"] = [
    pend(MIX, bd("0", "1440000000", 25, "1440000000")),
    pend(OPEN, bd("300000000", "1440000000", 20, "1140000000")),
]
x["observationBlocks"] = [ob(25, row())]
write(c, x)
# The open warmup timer has no accepted sample bounds yet, but mixing does.
c, x = load("econ-sensor-open-fault")
c.update(
    id="econ-sensor-open-warmup-eof",
    kind="gate-off",
    title="Open stabilization timer pending without fabricated sample bounds",
)
c["input"]["blocks"][0]["repeat"] = 4
c["basis"]["derivation"] = (
    "Only original0/60/120/180s exist. Mixing collects4 samples spanning180s. Open timer seeded0 has not reached300; no accepted open sample exists. EOF retains mixing pending with actual bounds and open pending/null bounds/warmup. No synthetic300s event, pass, fault or open zero-count sample is invented."
)
x["envelope"].update(inputCount=4, completedRecords=[])
x["envelope"]["pendingState"] = [
    pend(MIX, bd("0", "180000000", 4, "180000000")),
    pend(OPEN, None, "warmup"),
]
x["observationBlocks"] = [ob(4, row())]
write(c, x)
# Exact damper90 is closed for this strict branch and needs no open pass.
c, x = load("econ-sensor-mixing-healthy")
c.update(
    id="econ-sensor-damper90-no-open",
    kind="boundary",
    title="Damper90 never starts strict fully-open branch",
)
c["input"]["blocks"][0]["values"]["damper"] = 90
c["basis"]["derivation"] = (
    "Damper90 is not strictly>90. No open timer/collector/pass is invented. Mixing21rows0..1800 with wire50/80/68 passes; with no latches and damper<=90, fresh mixing pass alone qualifies downstream at1800. An erroneous>=90 branch would demand an unavailable open pass."
)
write(c, x)
# At3600 maxspan rejects before count even though final count becomes20.
c, x = load("econ-sensor-mixing-fault")
v = c["input"]["blocks"][0]["values"]
c.update(
    id="econ-sensor-maxspan-before-count",
    kind="boundary",
    title="Span3600 rejects before newly satisfied count20",
)
c["input"]["blocks"] = [
    block("0", "300000000", 7, v),
    block("1950000000", "150000000", 1, v),
    block("2025000000", "150000000", 1, v),
    block("2100000000", "150000000", 11, v),
]
c["basis"]["derivation"] = (
    "Seven rows0..1800/300, then1950,2025, and2100..3600/150 yield20 actual rows, no gap>300. At every earlier span>=1800 count remains<20, so mixing retains. Current3600 gives exact20 but maximum span>=3600 rejects FIRST, emits not_assessed/maximum_span_exceeded and clears. No comparison, sensor failure latch or positive pass is inferred from the otherwise suspicious temperatures."
)
r = x["envelope"]["completedRecords"][0]
r.update(
    bounds=bd("0", "3600000000", 20, "3600000000"),
    emittedAtMicros="3600000000",
    status="not_assessed",
    reason="maximum_span_exceeded",
)
r["metrics"] = {
    k: {
        "state": "not_evaluated",
        "reason": "maximum_span_exceeded",
        "unit": "°F difference",
    }
    for k in r["metrics"]
}
r["components"] = [
    {"id": p["id"], "state": "not_evaluated", "reason": "maximum_span_exceeded"}
    for p in r["components"]
]
x["envelope"]["inputCount"] = 20
x["observationBlocks"] = [ob(20, row())]
write(c, x)
# A pass can expire without a gap when subsequent count remains too low.
c, x = load("econ-sensor-mixing-healthy")
v = c["input"]["blocks"][0]["values"]
c.update(
    id="econ-sensor-fresh3600-expiry3900",
    kind="boundary",
    title="Fresh at age3600 then expires on actual3900-age row",
)
c["input"]["blocks"] = [
    block("0", "90000000", 21, v),
    block("2100000000", "300000000", 13, v),
]
c["basis"]["derivation"] = (
    "Mixing pass at1800 from21samples0..1800. New bank2100..5700 every300s has13samples/span3600: before5700 too few20 to assess. At5400, pass age exactly3600 remains fresh. At5700 age3900>3600 expires on that original row; per-test current passAt becomes null. Same row rejects new bank at maxspan3600, does not create failure latch. Historical first pass stays in completedRecords. No synthetic expiry row."
)
_, bad = load("econ-sensor-maxspan-before-count")
r = deepcopy(bad["envelope"]["completedRecords"][0])
r.update(
    bounds=bd("2100000000", "5700000000", 13, "3600000000"),
    emittedAtMicros="5700000000",
)
x["envelope"]["completedRecords"].append(r)
x["envelope"]["inputCount"] = 34
x["observationBlocks"] = [
    ob(20, row()),
    ob(13, row("qualified", mp="1800000000")),
    ob(1, row()),
]
write(c, x)
# Same-test pass repairs its own latch; OFF is no repair.
c, x = load("econ-sensor-mixing-fault")
bad = c["input"]["blocks"][0]["values"]
goodc, good = load("econ-sensor-mixing-healthy")
goodv = goodc["input"]["blocks"][0]["values"]
off = {
    "equipment_id": "AHU-A",
    "proof": 0,
    "outdoor": None,
    "return": None,
    "mixed": None,
    "damper": None,
    "cooling": None,
}
c.update(
    id="econ-sensor-latch-off-same-pass",
    kind="gate-off",
    title="KnownOFF preserves failure latch until same-test qualifying pass",
)
c["input"]["blocks"] = [
    block("0", "90000000", 21, bad),
    block("1890000000", "90000000", 1, off),
    block("1980000000", "90000000", 21, goodv),
]
c["basis"]["canonicalWireWitnessIds"] = ["°F:68", "°F:86", "°F:59", "°F:50", "°F:80"]
c["basis"]["derivation"] = (
    "Bad21rows set mixing latch at1800 and clear bank. KnownOFF1890 excludes before null unused values, preserves mixing latch/blocked_problem and has no nonempty bank to abort. Good21rows1980..3780 remain selected-sensor collecting while latch blocks downstream; their same mixing test passes at3780, clears only mixing latch and timestamps3780. Qualification becomes qualified. No gap/interpolation or OFF repair."
)
passr = deepcopy(good["envelope"]["completedRecords"][0])
passr.update(
    bounds=bd("1980000000", "3780000000", 21, "1800000000"),
    emittedAtMicros="3780000000",
)
x["envelope"]["completedRecords"].append(passr)
x["envelope"]["inputCount"] = 43
offrow = row("blocked_problem", mix=True)
offrow.update(
    proof="off",
    parentEligibility="excluded",
    collectionEligibility="excluded",
    reason="proof_off",
)
x["observationBlocks"] = [
    ob(20, row()),
    ob(1, row("blocked_problem", mix=True)),
    ob(1, offrow),
    ob(20, row("blocked_problem", mix=True)),
    ob(1, row("qualified", mp="3780000000")),
]
write(c, x)
# A mixing pass cannot repair a previously failed fully-open test.
c, x = load("econ-sensor-open-fault")
v = c["input"]["blocks"][0]["values"]
closed = deepcopy(v)
closed["damper"] = 50
c.update(
    id="econ-sensor-other-pass-keeps-open-latch",
    kind="boundary",
    title="Closed damper plus mixing pass never clears open failure latch",
)
c["input"]["blocks"] = [
    block("0", "60000000", 26, v),
    block("1560000000", "60000000", 5, closed),
]
c["basis"]["derivation"] = (
    "Open test300..1500/60 has21rows/meanabs9, faults at1500 and clears open bank/timer. Mixing independently retains0..1500, then continues through1800; total31/span1800. Damper closes50 at1560, but open failure latch persists. Mixing wire50/80/59 givesO-M-9 false, M-O9 true, M-R-21 false: passes at1800 and timestamps its own positive only. Open latch still makes qualification blocked_problem even at closed damper and despite mixing pass. Record order is open1500 then mixing1800; pending banks empty."
)
_, healthy = load("econ-sensor-mixing-healthy")
passr = deepcopy(healthy["envelope"]["completedRecords"][0])
passr.update(
    bounds=bd("0", "1800000000", 31, "1800000000"), emittedAtMicros="1800000000"
)
passr["metrics"]["meanOutdoorMinusMixed"] = av(-9, "-0x1.2000000000000p+3")
passr["metrics"]["meanMixedMinusOutdoor"] = av(9, "0x1.2000000000000p+3")
passr["metrics"]["meanMixedMinusReturn"] = av(-21, "-0x1.5000000000000p+4")
x["envelope"]["completedRecords"].append(passr)
x["envelope"].update(inputCount=31, pendingState=[])
x["observationBlocks"] = [
    ob(25, row()),
    ob(5, row("blocked_problem", op=True)),
    ob(1, row("blocked_problem", op=True, mp="1800000000")),
]
write(c, x)
