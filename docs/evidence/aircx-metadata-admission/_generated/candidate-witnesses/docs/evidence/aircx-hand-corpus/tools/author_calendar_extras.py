"""Literal daily-quality/closure hand controls, no calendar/FDD evaluator."""

from pathlib import Path
from copy import deepcopy
import json
import sys

B = Path("/tmp/oba-aircx-full-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
sys.path.insert(0, str(B.parent / "aircx-condition-cases/tools"))
from aircx_parameters import resolve_parameters  # noqa: E402
from aircx_static import CONDITIONS  # noqa: E402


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


def block(first, n, v):
    return {
        "startMicroseconds": first,
        "stepMicroseconds": "300000000",
        "repeat": n,
        "values": deepcopy(v),
    }


# Three observed quality issues coexist; count deficiency is factual but skipped.
c, x = load("air-daily-pressure-fault")
v = c["input"]["blocks"][0]["values"]
hole = deepcopy(v)
hole["target"] = None
c.update(
    id="air-daily-composite-gap-partial-missing-lowcount",
    kind="gap",
    title="Gap then partial-date/missing flags precede low-count gate",
)
c["parameters"] = {"minimumSamples": 289}
c["input"]["blocks"] = [
    block("300000000", 1, v),
    block("900000000", 1, hole),
    block("1200000000", 285, v),
]
c["basis"]["derivation"] = (
    "First original row300s starts after UTCmidnight, so incomplete_day is observed. Next900 follows600s gap and selected target alone is missing. Remaining1200..86400 every300s include actual next midnight. Prior date has286observed/eligible parents,285finite targets; declared minimum289 is not reached, but countgate is SKIPPED after prior quality. Retain all observed flags data_gap,incomplete_day,missing_evidence, primarydata_gap, factual counts and actually observed range0. Comparison not_evaluated/data_gap; no inferredinsufficient_count flag. At900 row reasondata_gap, daily/collection unknown and unavailable target. Destination86400 closes old before own complete evidence, starts clean pending new date."
)
c["basis"]["sourceLocators"] += ["b93b54 sequential quality/count gate clarification"]
env = x["envelope"]
env["inputCount"] = 287
r = env["completedRecords"][0]
r["bounds"].update(
    firstSampleMicros="300000000", sampleCount=286, spanMicroseconds="85800000000"
)
r.update(status="not_assessed", reason="data_gap")
r["calendar"]["qualityIssues"] = ["data_gap", "incomplete_day", "missing_evidence"]
r["components"][0].update(state="not_evaluated", reason="data_gap")
r["metrics"]["parentEligibleCount"].update(value=286, wireHex="0x1.1e00000000000p+8")
r["metrics"]["targetEligibleCount"].update(value=285, wireHex="0x1.1d00000000000p+8")
env["parameterEvidence"] = resolve_parameters(
    CONDITIONS[c["conditionId"]], c["binding"], c["parameters"]
)["evidence"]
normal = x["observationBlocks"][0]["value"]
bad = deepcopy(normal)
bad.update(
    collectionEligibility="unknown",
    dailyEligibility="unknown",
    reason="data_gap",
    unavailableCohortIds=["target"],
)
dest = deepcopy(normal)
dest["localDate"] = "1970-01-02"
x["observationBlocks"] = [
    {"repeat": 1, "value": normal},
    {"repeat": 1, "value": bad},
    {"repeat": 284, "value": normal},
    {"repeat": 1, "value": dest},
]
write(c, x)
# A destination measurement/proof failure cannot retrospectively poison old day.
c, x = load("hw-daily-pressure-fault")
v = c["input"]["blocks"][0]["values"]
bad = deepcopy(v)
bad["proof"] = None
c.update(
    id="hw-daily-newdate-unknown-does-not-poison",
    kind="missing",
    title="Unknown destination proof is new-date quality only",
)
c["input"]["blocks"] = [block("0", 288, v), block("86400000000", 1, bad)]
c["basis"]["derivation"] = (
    "Prior288original rows0..86100 are complete, eligible, finiteconstanttarget10psi, range0<2.5: fault. Original86400 date transition closes prior FIRST. Currentnewdateproofnull is unknown, so newdateparent/daily/collection unknown/proof_unknown and observed pending calendar has incomplete_day+missing_evidence. It cannot rewrite the already completed prior fault or its counts/quality. No invented target sample is inferred while current proof unknown."
)
p = x["envelope"]["pendingState"][0]
p["qualityIssues"] = ["incomplete_day", "missing_evidence"]
p["calendar"]["qualityIssues"] = ["incomplete_day", "missing_evidence"]
unknown = deepcopy(x["observationBlocks"][-1]["value"])
unknown.update(
    proof="unknown",
    parentEligibility="unknown",
    collectionEligibility="unknown",
    dailyEligibility="unknown",
    reason="proof_unknown",
    unavailableCohortIds=["proof"],
)
x["observationBlocks"][-1]["value"] = unknown
write(c, x)
# Skipped Jan2 has no observation and therefore no artificial result.
c, x = load("hw-daily-pressure-fault")
v = c["input"]["blocks"][0]["values"]
c.update(
    id="hw-daily-skipped-date-no-record",
    kind="gap",
    title="Cross-date gap closes actual prior date and does not fabricate Jan2",
)
c["input"]["blocks"] = [block("0", 288, v), block("172800000000", 1, v)]
c["basis"]["derivation"] = (
    "Actual Jan1 rows0..86100 have288eligible finiteconstant targets. Next original row is Jan3 midnight172800s, with a large cross-date gap. Mark just-closed Jan1 data_gap/not_assessed, retain range0/counts, skip comparison. No Jan2 observation means no Jan2 completed/pending record. CurrentJan3 midnight retains data_gap rowreason and resetsordinary/sensors, but new dailydate itself starts at its observedmidnight and does not inherit oldgap; its pendingquality is only incomplete_day at EOF. No synthetic1440-minute records."
)
c["basis"]["sourceLocators"] += ["1c9d70 cross-date prior ownership clarification"]
env = x["envelope"]
r = env["completedRecords"][0]
r.update(emittedAtMicros="172800000000", status="not_assessed", reason="data_gap")
r["calendar"]["qualityIssues"] = ["data_gap"]
r["components"][0].update(state="not_evaluated", reason="data_gap")
p = env["pendingState"][0]
p["bounds"].update(firstSampleMicros="172800000000", lastSampleMicros="172800000000")
p["calendar"].update(
    localDate="1970-01-03",
    startMidnightMicros="172800000000",
    endMidnightMicros="259200000000",
)
x["observationBlocks"][-1]["value"].update(localDate="1970-01-03", reason="data_gap")
write(c, x)
