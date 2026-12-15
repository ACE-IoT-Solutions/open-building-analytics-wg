"""Literal current-test ordering and applicability reset hand traces, no evaluator."""

from pathlib import Path
from copy import deepcopy
import json

B = Path("/tmp/oba-aircx-full-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")


def load(name):
    p = B / "cases" / name
    return json.loads((p / "case.json").read_text()), json.loads(
        (p / "expected.json").read_text()
    )


def block(t, n, v, step="60000000"):
    return {
        "startMicroseconds": t,
        "stepMicroseconds": step,
        "repeat": n,
        "values": deepcopy(v),
    }


def write(c, x):
    p = B / "cases" / c["id"]
    p.mkdir()
    for name, obj in [("case.json", c), ("expected.json", x)]:
        (p / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def ob(n, r):
    return {"repeat": n, "value": deepcopy(r)}


def bd(first, last, count, span):
    return {
        "firstSampleMicros": first,
        "lastSampleMicros": last,
        "sampleCount": count,
        "spanMicroseconds": span,
    }


S = {}
for p in B.glob("scalar-*.json"):
    for w in json.loads(p.read_text()).get("witnesses", []):
        S[w["id"]] = w
# Sensor failure at a CURRENT row that would otherwise complete a child bank.
c, x = load("econ-insufficient-economizing-fault")
c.update(
    id="econ-current-sensor-failure-before-ready-child",
    kind="gate-off",
    title="Current mandatory sensor failure blocks an otherwise ready child",
)
v = c["input"]["blocks"][0]["values"]
initial = deepcopy(v)
initial.update(
    outdoor=S["°F:68"]["canonicalValue"],
    **{"return": S["°F:86"]["canonicalValue"]},
    mixed=S["°F:80"]["canonicalValue"],
    cooling=0,
)
bad = deepcopy(initial)
bad.update(mixed=S["°F:59"]["canonicalValue"], cooling=100)
c["input"]["blocks"] = [
    block("0", 21, initial, "90000000"),
    block("1860000000", 31, bad),
]
c["basis"]["canonicalWireWitnessIds"] = ["°F:68", "°F:86", "°F:80", "°F:59"]
c["basis"]["derivation"] = (
    "Initial21rows0..1800/90 withMAT80 betweenO68/R86 pass mixing1800. Cooling0 makes newly qualified current1800 leaf_not_applicable, so no childsample. Rows1860..3600/60 havecool100 andbadMAT59, but priorpositive1800 stillfresh, so child collects30samples/span1740. Current3660 completes mandatorymixing31samples1860..3660/span1800, differences9 and27>4 set mixing failure FIRST. Invalidate ownpositive, block downstream, abort childOLD30bounds1860..3600 before current3660 could append/close an1800s window. No child completed/fault record is emitted despiteD50<80. Selected latches expose current problem; mandatory completedsensoroutcome remains unselected. Allglobalinputsvalid; no gap/overflow."
)
env = x["envelope"]
env.update(inputCount=52, completedRecords=[], pendingState=[])
env["abortedBanks"] = [
    {
        "collectorId": "econ.insufficient-economizing",
        "bounds": bd("1860000000", "3600000000", 30, "1740000000"),
        "interruptedAtMicros": "3660000000",
        "reason": "sensor_problem",
    }
]
unknown = deepcopy(x["observationBlocks"][0]["value"])
good = deepcopy(x["observationBlocks"][1]["value"])
notapp = deepcopy(good)
notapp.update(collectionEligibility="leaf_not_applicable", reason="leaf_not_applicable")
problem = deepcopy(unknown)
problem.update(
    reason="sensor_problem",
    sensorQualification="blocked_problem",
    sensorLatches={"mixing": True, "fullyOpen": False},
)
x["observationBlocks"] = [ob(20, unknown), ob(1, notapp), ob(30, good), ob(1, problem)]
write(c, x)
# An applicability false row clears only selected leaf bank; sensor banks proceed.
c, x = load("econ-insufficient-economizing-fault")
c.update(
    id="econ-applicability-false-clears-then-reentry",
    kind="gate-off",
    title="False cooling call clears pending child; re-entry earns a full new window",
)
v = c["input"]["blocks"][0]["values"]
no_call = deepcopy(v)
no_call["cooling"] = 0
c["input"]["blocks"] = [
    block("0", 21, v, "90000000"),
    block("1860000000", 9, v),
    block("2400000000", 1, no_call),
    block("2460000000", 31, v),
]
c["basis"]["derivation"] = (
    "Firstsensorpass1800 admits child1800 plus9rows1860..2340:10samples/span540. Current2400cooling0 makes leaf prerequisite false: clear only selected bank, preserve abortbounds1800..2340/count10/reasonleaf_not_applicable; mandatorymixing continues. Re-entry2460 then31rows through4260 supplies a genuinely new1800s childwindow, faultsD50<80. Mandatorynewmixing1860..3660/60 has31rows/span1800, passes3660 and updates positive timestamp without resetting already-qualified child. Postpassmixing3720..4260 retains10rows/span540. No gap, syntheticcall or partial-window reuse."
)
env = x["envelope"]
env["inputCount"] = 62
r = env["completedRecords"][0]
r.update(
    bounds=bd("2460000000", "4260000000", 31, "1800000000"),
    emittedAtMicros="4260000000",
)
env["pendingState"][0]["bounds"] = bd("3720000000", "4260000000", 10, "540000000")
env["abortedBanks"] = [
    {
        "collectorId": "econ.insufficient-economizing",
        "bounds": bd("1800000000", "2340000000", 10, "540000000"),
        "interruptedAtMicros": "2400000000",
        "reason": "leaf_not_applicable",
    }
]
unknown = deepcopy(x["observationBlocks"][0]["value"])
good = deepcopy(x["observationBlocks"][1]["value"])
notapp = deepcopy(good)
notapp.update(collectionEligibility="leaf_not_applicable", reason="leaf_not_applicable")
newgood = deepcopy(good)
newgood["sensorPassAtMicros"]["mixing"] = "3660000000"
x["observationBlocks"] = [
    ob(20, unknown),
    ob(10, good),
    ob(1, notapp),
    ob(20, good),
    ob(11, newgood),
]
write(c, x)
