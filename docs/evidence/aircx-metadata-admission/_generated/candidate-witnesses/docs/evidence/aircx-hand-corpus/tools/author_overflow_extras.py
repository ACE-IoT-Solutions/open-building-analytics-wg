"""Literal attempted/skipped arithmetic controls; no detector/mean evaluator."""

from pathlib import Path
from copy import deepcopy
import json

B = Path("/tmp/oba-aircx-final-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
W = {
    p.name: json.loads(p.read_text())
    for p in (B.parent / "aircx-extreme-scalar-overlay").glob("witness-*.json")
}
POS = W["witness-4.json"]["canonicalValue"]
NEG = W["witness-5.json"]["canonicalValue"]
MAX = 1.7976931348623157e308


def load(name):
    p = B / "cases" / name
    return json.loads((p / "case.json").read_text()), json.loads(
        (p / "expected.json").read_text()
    )


def block(first, repeat, values):
    return {
        "startMicroseconds": first,
        "stepMicroseconds": "60000000",
        "repeat": repeat,
        "values": deepcopy(values),
    }


def write(c, x):
    p = B / "cases" / c["id"]
    p.mkdir()
    for n, o in [("case.json", c), ("expected.json", x)]:
        (p / n).write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n")


# Both variants have FINITE current OAT sourceMAX singleton means; only the
# second conjunction's temporal mean can fail, and only if actually attempted.
for suffix, base in [
    ("pump25-skips-temporal-oat", "hw-high-pressure-healthy"),
    ("pump50-attempts-temporal-oat", "hw-high-pressure-fault"),
]:
    c, x = load(base)
    c.update(
        id="hw-overflow-" + suffix,
        kind="boundary",
        title="Finitecurrent OATMAX " + suffix,
    )
    for b in c["input"]["blocks"]:
        b["values"]["outdoor"] = POS
    c["basis"]["canonicalWireWitnessIds"] = [
        "psi:10",
        "°F:150",
        "°F:130",
        "°F:1.7976931348623157e+308",
    ]
    c["basis"]["sourceLocators"] += [
        "7605ec exact inverse/forwardMAX witness",
        "8a20f4 arithmetic exposure policy",
    ]
    c["basis"]["derivation"] = (
        "Primitive witness admits finite canonicalOAT whose exact sourcewire is finiteMAX. Every singleton currentOAT mean is finiteMAX; all HWglobal pressure/water/pump means are valid and inside. Default25samples0..7200/span7200 complete normally. "
        + (
            "Meanpump25>45 is false; skip temporalOAT mean entirely, preserve knownpass and not_evaluated/short_circuit outdoor metric/component. No hidden aggregation overflow is allowed to erase this false conjunction."
            if suffix.startswith("pump25")
            else "Meanpump50>45 true, so attempt chronological25-MAX OAT mean. Its ordered sum overflows on second positiveMAX; no cancellation/scaling/infinitecomparison rescue. Emit completed not_assessed/arithmetic_unavailable with actualbounds0..7200/count25, retain meanpump50, qualify outdoor metric/component unavailable, clear bank. Current rows remain eligible/collecting; final7200 row reasonarith records the attempted window failure."
        )
    )
    if suffix.startswith("pump50"):
        r = x["envelope"]["completedRecords"][0]
        r.update(status="not_assessed", reason="arithmetic_unavailable")
        r["metrics"]["meanOutdoorTemperature"] = {
            "state": "unavailable",
            "reason": "arithmetic_unavailable",
            "unit": "°F",
        }
        r["components"][1].update(state="unavailable", reason="arithmetic_unavailable")
        normal = x["observationBlocks"][0]["value"]
        bad = deepcopy(normal)
        bad["reason"] = "arithmetic_unavailable"
        x["observationBlocks"] = [
            {"repeat": 24, "value": normal},
            {"repeat": 1, "value": bad},
        ]
    write(c, x)
# Required-current AIR SAT conversion or cohort-sum failure must abort a genuine
# nonempty bank before current; both recover only after reseeding startup.
for kind in ["conversion", "member-sum"]:
    c, x = load("air-low-sat-fault")
    c.update(
        id="air-required-current-" + kind + "-overflow",
        kind="missing",
        title="Current " + kind + " overflow aborts11-row bank and reseeds startup",
    )
    v = deepcopy(c["input"]["blocks"][0]["values"])
    bad = deepcopy(v)
    if kind == "conversion":
        bad["supply"] = MAX
    else:
        cohort = c["binding"]["cohorts"]["supplyTemperature"]
        cohort["members"] = [
            {
                "memberId": f"supply.{i}",
                "equipmentId": "AHU-A",
                "column": f"supply_{i}",
                "provenance": "Synthetic fixed ordered temperature mean member; no point dropping",
            }
            for i in [1, 2, 3]
        ]
        c["input"]["columns"].remove("supply")
        c["input"]["columns"] += ["supply_1", "supply_2", "supply_3"]
        c["input"]["columns"].sort()
        wire_normal = v.pop("supply")
        v.update(supply_1=wire_normal, supply_2=wire_normal, supply_3=wire_normal)
        bad = deepcopy(v)
        bad.update(supply_1=POS, supply_2=POS, supply_3=NEG)
    c["input"]["blocks"] = [
        block("0", 26, v),
        block("1560000000", 1, bad),
        block("1620000000", 32, v),
    ]
    c["basis"]["canonicalWireWitnessIds"] = ["°F:68", "inH2O:1"] + (
        ["°F:1.7976931348623157e+308", "°F:-1.7976931348623157e+308"]
        if kind == "member-sum"
        else []
    )
    c["basis"]["sourceLocators"] += [
        "7605ec extreme sourcewire primitive witnesses",
        "8a20f4 current-vs-window arithmetic exposure",
    ]
    c["basis"]["derivation"] = (
        "Valid0..1500/60s seedstartup0; acceptedbank900..1500 has11samples/span600. Current1560 requiredSAT "
        + (
            "canonicalMAX°C is finite but declaredsource conversion MAX*1.8 overflows beforecohortmean."
            if kind == "conversion"
            else "members eachconvert finitely to[MAX,MAX,-MAX]°F. Ordered0+MAX+MAX overflows before laternegative; no cancellationrescue or pointdrop. Normal3members each68F have exactmean68."
        )
        + " Thus currentparent/collectionunknown, reasonarithmetic_unavailable, abort OLD11samples BEFORE current, no completedold verdict. Complete1620 reseeds900sstartup;1620..2460warmup, newbank2520..3420 has16/span900, actual3480 closesfault and becomes newpending sample. No gap; required-current evidence cannot be rehabilitated by oldmeans."
    )
    env = x["envelope"]
    env["inputCount"] = 59
    r = env["completedRecords"][0]
    r["bounds"].update(firstSampleMicros="2520000000", lastSampleMicros="3420000000")
    r["emittedAtMicros"] = "3480000000"
    env["pendingState"][0]["bounds"].update(
        firstSampleMicros="3480000000", lastSampleMicros="3480000000"
    )
    env["abortedBanks"] = [
        {
            "collectorId": "air.sat",
            "bounds": {
                "firstSampleMicros": "900000000",
                "lastSampleMicros": "1500000000",
                "sampleCount": 11,
                "spanMicroseconds": "600000000",
            },
            "interruptedAtMicros": "1560000000",
            "reason": "arithmetic_unavailable",
        }
    ]
    warm = deepcopy(x["observationBlocks"][0]["value"])
    normal = deepcopy(x["observationBlocks"][1]["value"])
    unknown = deepcopy(normal)
    unknown.update(
        parentEligibility="unknown",
        collectionEligibility="unknown",
        reason="arithmetic_unavailable",
        unavailableCohortIds=["supply"],
    )
    x["observationBlocks"] = [
        {"repeat": 15, "value": warm},
        {"repeat": 11, "value": normal},
        {"repeat": 1, "value": unknown},
        {"repeat": 15, "value": warm},
        {"repeat": 17, "value": normal},
    ]
    write(c, x)
# KnownHWOFF skips the same finitecanonicalMAX conversion; knownON attempts it.
for suffix, base in [
    ("known-off-skips", "hw-low-delta-proof-off"),
    ("known-on-attempts", "hw-low-delta-default-fault"),
]:
    c, x = load(base)
    c.update(
        id="hw-current-conversion-overflow-" + suffix,
        kind="gate-off" if suffix.startswith("known-off") else "missing",
        title="HW " + suffix + " unused/required MAX°C conversion",
    )
    for b in c["input"]["blocks"]:
        b["values"]["supply"] = MAX
    c["basis"]["canonicalWireWitnessIds"] = []
    c["basis"]["sourceLocators"] += ["8a20f4 current overflow exposure/OFF laziness"]
    c["basis"]["derivation"] = (
        "KnownboilerOFF excludes before unused means/conversion. FinitecanonicalMAX°C would overflow sourceF conversion if attempted, but it is skipped. All25rows remain excluded/proof_off; no missing/arithmeticflags, bank or completedresult."
        if suffix.startswith("known-off")
        else "KnownboilerON attempts required global supply-water temperature conversion. FinitecanonicalMAX°C overflows declaredMAX*1.8; globalparent andcollectionunknown/arithmetic_unavailable eachrow, unavailable supplycohort. No bank ever starts, no completedhealthy/fault/pending/abort is invented. Othercurrentvalidmeanvalues do not replace missingrequired evidence."
    )
    if suffix.startswith("known-on"):
        env = x["envelope"]
        env["completedRecords"] = []
        unknown = deepcopy(x["observationBlocks"][0]["value"])
        unknown.update(
            parentEligibility="unknown",
            collectionEligibility="unknown",
            reason="arithmetic_unavailable",
            unavailableCohortIds=["supply"],
        )
        x["observationBlocks"] = [{"repeat": 25, "value": unknown}]
    write(c, x)
