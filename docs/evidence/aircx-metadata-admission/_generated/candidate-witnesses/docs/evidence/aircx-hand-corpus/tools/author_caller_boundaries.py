"""Literal caller/count/EOF projections; no bank/window evaluator."""

from pathlib import Path
from copy import deepcopy
import json
import sys

B = Path("/tmp/oba-aircx-reviewed-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
sys.path.insert(0, str(B.parent / "aircx-condition-cases/tools"))
from aircx_parameters import resolve_parameters  # noqa: E402
from aircx_static import CONDITIONS  # noqa: E402


def load(name):
    p = B / "cases" / name
    return json.loads((p / "case.json").read_text()), json.loads(
        (p / "expected.json").read_text()
    )


def block(first, step, n, v):
    return {
        "startMicroseconds": first,
        "stepMicroseconds": step,
        "repeat": n,
        "values": deepcopy(v),
    }


def bd(first, last, count, span):
    return {
        "firstSampleMicros": first,
        "lastSampleMicros": last,
        "sampleCount": count,
        "spanMicroseconds": span,
    }


def ob(n, v):
    return {"repeat": n, "value": deepcopy(v)}


def write(c, x):
    x["envelope"]["parameterEvidence"] = resolve_parameters(
        CONDITIONS[c["conditionId"]], c["binding"], c["parameters"]
    )["evidence"]
    p = B / "cases" / c["id"]
    p.mkdir()
    for name, obj in [("case.json", c), ("expected.json", x)]:
        (p / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def unassessed(record, reason):
    record.update(status="not_assessed", reason=reason)
    record["metrics"] = {
        key: {"state": "not_evaluated", "reason": reason, "unit": value["unit"]}
        for key, value in record["metrics"].items()
    }
    record["components"] = [
        {"id": p["id"], "state": "not_evaluated", "reason": reason}
        for p in record["components"]
    ]
    for companion in record["companions"]:
        companion.update(state="not_evaluated", reason=reason, metrics={})


# AIR OLD count gate is terminal and current never rescues its oldcount9.
for n, step, closure, identifier in [
    (9, "112500000", "1912500000", "air-old9-current10-no-rescue"),
    (10, "100000000", "1900000000", "air-old10-inclusive"),
]:
    c, x = load("air-low-sat-fault")
    v = c["input"]["blocks"][0]["values"]
    c.update(id=identifier, kind="boundary", title=identifier)
    c["input"]["blocks"] = [
        block("0", "300000000", 3, v),
        block("900000000", step, n, v),
        block(closure, step, 1, v),
    ]
    c["basis"]["derivation"] = (
        "KnownON startup at0, warmup observations0/300/600, firstaccepted900. OLD9rows900..1800 at112.5s span900; current1912.5 is not part of old9. Count9<10 emits completed not_assessed/insufficient_count and clears; current1912.5 seeds newpending1. No explanatory leaf>5/currenttenth rescue; leaf/tracking calls are not evaluated."
        if n == 9
        else "KnownON startup0 and warmup0/300/600; OLD10rows900..1800 every100s span900. Original1900 checks oldcount10>=10 and diagnoses lowSAT reheat100 fault before current becomes newpending1. Count equality is inclusive; no extra leaf>5 gate."
    )
    env = x["envelope"]
    env["inputCount"] = n + 4
    r = env["completedRecords"][0]
    r.update(
        bounds=bd("900000000", "1800000000", n, "900000000"), emittedAtMicros=closure
    )
    if n == 9:
        unassessed(r, "insufficient_count")
    env["pendingState"][0]["bounds"] = bd(closure, closure, 1, "0")
    warm = x["observationBlocks"][0]["value"]
    normal = x["observationBlocks"][1]["value"]
    x["observationBlocks"] = [ob(3, warm), ob(n + 1, normal)]
    write(c, x)
# EOF can leave a ready OLD bank pending, because no next original row exists.
c, x = load("air-low-sat-fault")
c.update(
    id="air-old-ready-eof-no-trigger",
    kind="gate-off",
    title="ReadyOLD bank atEOF has no synthetic trigger",
)
c["input"]["blocks"][0]["repeat"] = 31
c["basis"]["derivation"] = (
    "Original0..1800/60 has31rows. Startup0 admits900; atcurrent1800 oldbankbeforeappend only900..1740/span840 is not ready, so append1800. EOF leaves actual16row900..1800/span900 bank pending/window_pending. No next1860 observation or syntheticEOF evaluation is invented. SourceAPPEND-style immediatecompletion would be a different pipeline."
)
env = x["envelope"]
env.update(inputCount=31, completedRecords=[])
env["pendingState"][0]["bounds"] = bd("900000000", "1800000000", 16, "900000000")
x["observationBlocks"][1]["repeat"] = 16
write(c, x)
# HW published120min differs from standalone leaf60min; count equality requires
# an explicitly shorter legal whole window under fixedmaxgap300.
c, x = load("hw-low-delta-default-fault")
c.update(
    id="hw-default3600-count21-still-pending",
    kind="boundary",
    title="DefaultHW120min has no60min leaf call",
)
v = c["input"]["blocks"][0]["values"]
c["input"]["blocks"] = [block("0", "180000000", 21, v)]
c["basis"]["derivation"] = (
    "Twenty-one completeeligible0..3600/180s rows satisfycount20 but not defaultparent7200seconds. No standaloneleaf60min/>20 call is imported: completedRecords empty, actual21/span3600 pending. EOF does not close it."
)
env = x["envelope"]
env.update(
    inputCount=21,
    completedRecords=[],
    pendingState=[
        {
            "collectorId": "hw.temperature",
            "kind": "window",
            "bounds": bd("0", "3600000000", 21, "3600000000"),
            "reason": "window_pending",
            "calendar": None,
            "qualityIssues": [],
        }
    ],
)
x["observationBlocks"][0]["repeat"] = 21
write(c, x)
for count, window, last, name in [
    (20, 5700, "5700000000", "hw-5700-count20-inclusive"),
    (19, 5400, "5400000000", "hw-5400-count19-terminal-insufficient"),
]:
    c, x = load("hw-low-delta-default-fault")
    c.update(id=name, kind="boundary", title=name)
    c["parameters"] = {"analysisWindowSeconds": window}
    c["input"]["blocks"][0]["repeat"] = count
    c["basis"]["derivation"] = (
        f"ExplicitanalysisWindowSeconds{window} is a declared adjustable control, while nominalpublished7200 stays in parameterEvidence. Complete0..{window}s at300s cadence gives exactly{count} acceptedrows, no gap. "
        + (
            "Inclusivecount20 meets gate; appendcurrent5700 completes signed5Fmean/15Fdeficit fault and clears."
            if count == 20
            else "Readywindow count19<20 emits completed not_assessed/insufficient_count and clears. No fakepending or falsehealthy; comparisons/tracking skipped."
        )
        + " This is not an invented clean20or19-row default7200 window, which is infeasible atmaxgap300."
    )
    env = x["envelope"]
    env["inputCount"] = count
    r = env["completedRecords"][0]
    r.update(bounds=bd("0", last, count, last), emittedAtMicros=last)
    if count == 19:
        unassessed(r, "insufficient_count")
    x["observationBlocks"][0]["repeat"] = count
    write(c, x)
# ECON retains shortcount rather than AIR/HW terminal clear. Qualification is
# actually earned by21sensorrows before each downstream case.
for label, postfirst, step, postcount, leafcount, mixspan in [
    ("count10", "2000000000", "200000000", 9, 10, "1600000000"),
    ("count9", "2025000000", "225000000", 8, 9, "1575000000"),
]:
    c, x = load("econ-insufficient-economizing-fault")
    v = c["input"]["blocks"][0]["values"]
    c.update(
        id="econ-downstream-1800-" + label,
        kind="boundary",
        title="Qualifieddownstream1800 " + label,
    )
    c["input"]["blocks"] = [
        block("0", "90000000", 21, v),
        block(postfirst, step, postcount, v),
    ]
    c["basis"]["derivation"] = (
        "Real21sensorrows0..1800/90 establish pass1800 and admit CURRENT1800 to child. "
        + (
            "Ninefurther200s observations2000..3600 give10childsamples/span1800; inclusive>=10 assesses D50<80 fault and clears."
            if leafcount == 10
            else "Eightfurther225s observations2025..3600 give9childsamples/span1800; source retains this bank pending/insufficient_count until count ormaxspan, no falseverdict."
        )
        + " Mandatorymixing newbank starts atfirstpostpassrow; its span<1800 is stillwindow_pending. No unselectedsensorverdict is emitted."
    )
    env = x["envelope"]
    env["inputCount"] = 21 + postcount
    env["pendingState"][0]["bounds"] = bd(postfirst, "3600000000", postcount, mixspan)
    if leafcount == 10:
        env["completedRecords"][0]["bounds"]["sampleCount"] = 10
    else:
        env["completedRecords"] = []
        env["pendingState"].append(
            {
                "collectorId": "econ.insufficient-economizing",
                "kind": "window",
                "bounds": bd("1800000000", "3600000000", 9, "1800000000"),
                "reason": "insufficient_count",
                "calendar": None,
                "qualityIssues": [],
            }
        )
    unknown = x["observationBlocks"][0]["value"]
    known = x["observationBlocks"][1]["value"]
    x["observationBlocks"] = [ob(20, unknown), ob(leafcount, known)]
    write(c, x)
c, x = load("econ-insufficient-economizing-fault")
v = c["input"]["blocks"][0]["values"]
c.update(
    id="econ-downstream-1799-count31-pending",
    kind="boundary",
    title="Sufficientcount does not shorten1800s sourcewindow",
)
c["input"]["blocks"] = [
    block("0", "90000000", 21, v),
    block("1860000000", "60000000", 29, v),
    block("3599000000", "59000000", 1, v),
]
c["basis"]["derivation"] = (
    "Sensorpass1800 admits firstchild;29rows1860..3540/60 plusactual3599 give31samples/span1799. Count>=10 does not shorten sourcewindow1800: no completedrecord, selectedpending31/1799 window_pending. Mandatorymixing30rows1860..3599 span1739 also pending. No synthetic3600 event atEOF."
)
env = x["envelope"]
env["completedRecords"] = []
env["pendingState"][0]["bounds"] = bd("1860000000", "3599000000", 30, "1739000000")
env["pendingState"].append(
    {
        "collectorId": "econ.insufficient-economizing",
        "kind": "window",
        "bounds": bd("1800000000", "3599000000", 31, "1799000000"),
        "reason": "window_pending",
        "calendar": None,
        "qualityIssues": [],
    }
)
write(c, x)
# Mixing min20 differs from downstreammin10.
c, x = load("econ-sensor-mixing-fault")
v = c["input"]["blocks"][0]["values"]
c.update(
    id="econ-mixing-1800-count19-retained",
    kind="boundary",
    title="Mixing19 cannot borrow downstreamcount10",
)
c["input"]["blocks"] = [block("0", "100000000", 19, v)]
c["basis"]["derivation"] = (
    "Nineteencompletegloballyeligible0..1800/100s rows reachduration1800 but count19<20. Retain actual19/span1800 pending/insufficient_count, no sensorcomparison/pass/failurelatch. Damper50 noopenbranch. Downstreammin10 cannot be reused for sensorcollector."
)
env = x["envelope"]
env.update(
    inputCount=19,
    completedRecords=[],
    pendingState=[
        {
            "collectorId": "econ.sensor.mixing",
            "kind": "window",
            "bounds": bd("0", "1800000000", 19, "1800000000"),
            "reason": "insufficient_count",
            "calendar": None,
            "qualityIssues": [],
        }
    ],
)
x["observationBlocks"] = [ob(19, x["observationBlocks"][0]["value"])]
write(c, x)
