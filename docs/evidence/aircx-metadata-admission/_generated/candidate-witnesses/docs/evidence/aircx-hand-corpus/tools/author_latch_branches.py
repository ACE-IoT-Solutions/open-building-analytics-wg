"""Three predeclared latch-state hand chronologies; no evaluator."""

from copy import deepcopy
import json
from pathlib import Path
from typing import Any

ROOT = Path(
    "/tmp/oba-aircx-reviewed-hand-corpus-20261214/docs/evidence/aircx-hand-corpus"
)


def load(name: str) -> tuple[dict[str, Any], dict[str, Any]]:
    p = ROOT / "cases" / name
    return json.loads((p / "case.json").read_text()), json.loads(
        (p / "expected.json").read_text()
    )


def write(c: dict[str, Any], x: dict[str, Any]) -> None:
    p = ROOT / "cases" / c["id"]
    p.mkdir()
    for name, value in [("case.json", c), ("expected.json", x)]:
        (p / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def obs(n: int, value: dict[str, Any]) -> dict[str, Any]:
    return {"repeat": n, "value": deepcopy(value)}


c, x = load("econ-sensor-mixing-fault")
c.update(
    id="sensor-failed-mixing-survives-missing",
    kind="missing",
    title="Failure latch survives required evidence loss",
)
missing = deepcopy(c["input"]["blocks"][0])
missing.update(startMicroseconds="1890000000", repeat=1)
missing["values"]["mixed"] = None
c["input"]["blocks"].append(missing)
c["basis"]["derivation"] = (
    "Literal original21row mixing fault at1800 latches mixing problem. Requiredmixed missing at1890 empties collectors/positive qualification, but does not repair failure. The prior mixing bank already cleared atassessment, so no fabricated aborted bank is recorded. End input22, one historicalfault, no pendingbank; finalrowparent/collectionunknown with missing_evidence and currentmixed unavailable, sensorqualification remains blocked_problem."
)
x["envelope"]["inputCount"] = 22
last = deepcopy(x["observationBlocks"][-1]["value"])
last.update(
    parentEligibility="unknown",
    collectionEligibility="unknown",
    reason="missing_evidence",
    unavailableCohortIds=["mixed"],
)
x["observationBlocks"].append(obs(1, last))
write(c, x)

c, x = load("econ-sensor-open-fault")
c.update(
    id="sensor-failed-open-survives-off",
    kind="gate-off",
    title="OFF clears collectors without repairing open failure",
)
off = deepcopy(c["input"]["blocks"][0])
off.update(startMicroseconds="1560000000", repeat=1)
for key in off["values"]:
    if key not in {"equipment_id", "proof"}:
        off["values"][key] = None
off["values"]["proof"] = 0
c["input"]["blocks"].append(off)
c["basis"]["derivation"] = (
    "Open testpost300..1500/60 has21samples and meanabsolute9>5, so failedopen latch at1500. OFF1560 skips unused missing numericinputs, empties qualification, and aborts the existing26sample mixingbank0..1500/span1500. It does not clear the failedopen latch. No openbank abort is invented because its assessment already cleared that bank. Final27rows, one historicalopenfault, one realmixabort, nopending."
)
x["envelope"].update(
    inputCount=27,
    pendingState=[],
    abortedBanks=[
        {
            "collectorId": "econ.sensor.mixing",
            "bounds": {
                "firstSampleMicros": "0",
                "lastSampleMicros": "1500000000",
                "sampleCount": 26,
                "spanMicroseconds": "1500000000",
            },
            "interruptedAtMicros": "1560000000",
            "reason": "proof_off",
        }
    ],
)
last = deepcopy(x["observationBlocks"][-1]["value"])
last.update(
    proof="off",
    parentEligibility="excluded",
    collectionEligibility="excluded",
    reason="proof_off",
)
x["observationBlocks"].append(obs(1, last))
write(c, x)

c, x = load("econ-sensor-open-fault")
_, mixfault = load("econ-sensor-mixing-fault")
_, mixpass = load("econ-sensor-mixing-healthy")
c.update(
    id="sensor-both-fail-gap-other-test-repair",
    kind="gap",
    title="Gap preserves two latches; matching pass repairs only one",
)
c["input"]["blocks"][0]["repeat"] = 31
start = deepcopy(c["input"]["blocks"][0])
start.update(startMicroseconds="2160000000", stepMicroseconds="90000000", repeat=21)
start["values"].update(
    outdoor=10.0, **{"return": 26.666666666666664}, mixed=20.0, damper=50
)
c["input"]["blocks"].append(start)
c["basis"]["derivation"] = (
    "Original0..1800/60 with O68/R86/M59/D100: openpost300..1500count21 faults at1500; mixing0..1800count31 faults at1800, so bothlatches true. Open reseed1560 has no post-stabilization sample by1800. Gap360s to2160 resets qualification/timers, preserving bothfailures; D50 closesopencondition but does not repair its failure. Good O50/R80/M68 rows2160..3960/90 give21samples/span1800; matchingmixingpass3960 clears ONLYmixinglatch. Openlatch remains true, so qualification stays blocked_problem with mixingPassAt3960 retained. No nonempty bank exists atgap, thus no fabricatedabort. Currentgaprow reasondata_gap; latereligible collectingrowsreasonnull."
)
openrecord = deepcopy(x["envelope"]["completedRecords"][0])
bad = deepcopy(mixfault["envelope"]["completedRecords"][0])
bad["bounds"]["sampleCount"] = 31
good = deepcopy(mixpass["envelope"]["completedRecords"][0])
good["bounds"].update(firstSampleMicros="2160000000", lastSampleMicros="3960000000")
good["emittedAtMicros"] = "3960000000"
x["envelope"].update(
    inputCount=52,
    completedRecords=[openrecord, bad, good],
    pendingState=[],
    abortedBanks=[],
)
unknown = deepcopy(x["observationBlocks"][0]["value"])
openbad = deepcopy(x["observationBlocks"][1]["value"])
both = deepcopy(openbad)
both["sensorLatches"]["mixing"] = True
gap = deepcopy(both)
gap["reason"] = "data_gap"
final = deepcopy(both)
final["sensorLatches"]["mixing"] = False
final["sensorPassAtMicros"]["mixing"] = "3960000000"
x["observationBlocks"] = [
    obs(25, unknown),
    obs(5, openbad),
    obs(1, both),
    obs(1, gap),
    obs(19, both),
    obs(1, final),
]
write(c, x)
