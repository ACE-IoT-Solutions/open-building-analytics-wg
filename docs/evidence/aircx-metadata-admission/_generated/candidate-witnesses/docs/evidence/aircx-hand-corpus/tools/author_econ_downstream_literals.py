"""Serialize literal full-parent downstream hand cases, not an evaluator.

All qualification times, bank bounds/counts, verdicts, metrics and reset states
are handwritten constants. No input expression or row-fold is evaluated here.
"""

from pathlib import Path
from copy import deepcopy
import json
import sys
import importlib.util
from typing import Any

B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(B.parent / "aircx-condition-cases/tools"))
spec = importlib.util.spec_from_file_location(
    "static_fixture", B.parent / "aircx-condition-cases/tests/test_aircx_semantics.py"
)
assert spec is not None and spec.loader is not None
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
from aircx_parameters import resolve_parameters  # noqa: E402
from aircx_static import CONDITIONS  # noqa: E402

S = {}
for p in list(B.glob("scalar-*.json")) + [
    B.parent / "aircx-econ-scalar-overlay/witnesses.json"
]:
    for w in json.loads(p.read_text()).get("witnesses", []):
        S[w["id"]] = w
families = json.loads((B / "econ-downstream-literal-table.json").read_text())[
    "families"
]


def values(temps, d, call):
    o, r, m = temps
    return {
        "equipment_id": "AHU-A",
        "proof": 1,
        "outdoor": S[f"°F:{o}"]["canonicalValue"],
        "return": S[f"°F:{r}"]["canonicalValue"],
        "mixed": S[f"°F:{m}"]["canonicalValue"],
        "damper": d,
        "cooling": call,
    }


def block(first, step, count, v):
    return {
        "startMicroseconds": first,
        "stepMicroseconds": step,
        "repeat": count,
        "values": deepcopy(v),
    }


def bd(first, last, count, span):
    return {
        "firstSampleMicros": first,
        "lastSampleMicros": last,
        "sampleCount": count,
        "spanMicroseconds": span,
    }


def row(passat=None):
    return {
        "localDate": "1970-01-01",
        "proof": "on",
        "parentEligibility": "eligible",
        "collectionEligibility": "collecting" if passat else "sensor_blocked",
        "dailyEligibility": None,
        "reason": None if passat else "sensor_unknown",
        "unavailableCohortIds": [],
        "sensorQualification": "qualified" if passat else "unknown",
        "sensorLatches": {"mixing": False, "fullyOpen": False},
        "sensorPassAtMicros": {"mixing": passat, "fullyOpen": None},
    }


def ob(n, v):
    return {"repeat": n, "value": deepcopy(v)}


def pretty(obj, depth=0):
    """Formatting only: scalar objects on one line; exact parsed JSON asserted."""
    if isinstance(obj, dict):
        if not obj:
            return "{}"
        if all(not isinstance(v, (dict, list)) for v in obj.values()):
            return json.dumps(obj, ensure_ascii=False)
        return (
            "{\n"
            + ",\n".join(
                "  " * (depth + 1) + json.dumps(k) + ": " + pretty(v, depth + 1)
                for k, v in obj.items()
            )
            + "\n"
            + "  " * depth
            + "}"
        )
    if isinstance(obj, list):
        if not obj:
            return "[]"
        return (
            "[\n"
            + ",\n".join("  " * (depth + 1) + pretty(v, depth + 1) for v in obj)
            + "\n"
            + "  " * depth
            + "]"
        )
    return json.dumps(obj, ensure_ascii=False)


for f in families:
    cond = f["conditionId"]
    binding, _ = module.fixture(cond)
    binding.update(
        reportingTimezone="UTC",
        intendedSamplePeriodSeconds=90,
        scopeProvenance="Synthetic fixed ownAHU complete aligned sensor/controller cohorts; no field claim",
    )
    for kind in [
        "fault",
        "healthy",
        "boundary",
        "missing",
        "gap",
        "irregular",
        "gate-off",
    ]:
        lit = f["variants"][kind if kind in ("healthy", "boundary") else "fault"]
        v = values(lit["temps"], lit["damper"], f["cooling"])
        blocks = [block("0", "90000000", 21, v), block("1860000000", "60000000", 30, v)]
        n = 51
        first = "1800000000"
        last = "3600000000"
        count = 31
        mp = "1800000000"
        mixfirst = "1860000000"
        mixcount = 30
        mixspan = "1740000000"
        aborts = []
        observations = [ob(20, row()), ob(31, row(mp))]
        clock = "First21 globally eligible rows0..1800/90s establish a mixing pass at1800; MAT is betweenO/R for every initial row, so neither same-side sensor-fault conjunction holds. Damper<=90 needs no open pass. That newly passing CURRENT1800 row enters selected downstream bank before returning. Thirty subsequent60s rows1860..3600 complete its31samples/span1800, clear after assessment. Mandatory mixing independently holds30newrows1860..3600/span1740, stillpending. Current positivepassAt1800 remains fresh. Unselected sensor outcomes are not emitted as leaf verdicts."
        if kind == "missing":
            bad = deepcopy(v)
            bad["mixed"] = None
            blocks = [
                block("0", "90000000", 1, bad),
                block("90000000", "90000000", 21, v),
                block("1950000000", "60000000", 30, v),
            ]
            n = 52
            first = "1890000000"
            last = "3690000000"
            mp = first
            mixfirst = "1950000000"
            badrow = row()
            badrow.update(
                parentEligibility="unknown",
                collectionEligibility="unknown",
                reason="missing_evidence",
                unavailableCohortIds=["mixed"],
            )
            observations = [ob(1, badrow), ob(20, row()), ob(31, row(mp))]
            clock = "Missing firstMAT0 makes global parent unknown, no bank/abort. Complete21rows90..1890/90 establish sensor pass1890, current row starts downstream. Thirtyrows1950..3690/60 close31samples/span1800; mandatorymixing holds30/span1740 from1950. The first missing row is not dropped into a partial cohort; qualification is genuinely delayed."
        if kind == "gap":
            blocks = [
                block("0", "90000000", 21, v),
                block("1860000000", "60000000", 10, v),
                block("2760000000", "90000000", 21, v),
                block("4620000000", "60000000", 30, v),
            ]
            n = 82
            first = "4560000000"
            last = "6360000000"
            mp = first
            mixfirst = "4620000000"
            gap = row()
            gap["reason"] = "data_gap"
            observations = [
                ob(20, row()),
                ob(11, row("1800000000")),
                ob(1, gap),
                ob(19, row()),
                ob(31, row(mp)),
            ]
            aborts = [
                {
                    "collectorId": "econ.sensor.mixing",
                    "bounds": bd("1860000000", "2400000000", 10, "540000000"),
                    "interruptedAtMicros": "2760000000",
                    "reason": "data_gap",
                },
                {
                    "collectorId": f["collectorId"],
                    "bounds": bd("1800000000", "2400000000", 11, "600000000"),
                    "interruptedAtMicros": "2760000000",
                    "reason": "data_gap",
                },
            ]
            clock = "Initial sensorpass1800 admits11downstreamrows1800..2400/span600. Original2760 follows360s gap: abort mandatorymix10rows1860..2400/span540 and selected11row bank, invalidate positivepass. Current2760 begins new sensor bank while downstream sensor_blocked. Twenty-one2760..4560/90 rows requalify4560; current4560 then30rows4620..6360 close new31/span1800 bank. Mandatorymix30/span1740 remainspending from4620. Aborts are ordered sensor mixing then selected; no gap bridge or synthetic update."
        if kind == "irregular":
            blocks = [
                block("0", "90000000", 21, v),
                block("1830000000", "60000000", 1, v),
                block("1860000000", "60000000", 30, v),
            ]
            n = 52
            count = 32
            mixfirst = "1830000000"
            mixcount = 31
            mixspan = "1770000000"
            observations = [ob(20, row()), ob(32, row(mp))]
            clock = "Sensorpass1800 is unchanged. An actual1830s row adds one observed downstream value, giving32samples/span1800 at3600; mandatorymix31samples1830..3600/span1770 stayspending. No interpolation/duration weighting. Constant binary-exact ratios/commands preserve the same mean and hand verdict."
        if kind == "boundary" and cond == "aircx.econ.insufficient-outdoor-intake":
            low = values((80, 60, 60.625), lit["damper"], f["cooling"])
            blocks = [
                block("0", "90000000", 32, v),
                block("2880000000", "90000000", 7, low),
                block("3600000000", "90000000", 1, low),
            ]
            n = 40
            count = 20
            mixfirst = "1890000000"
            mixcount = 19
            mixspan = "1710000000"
            observations = [ob(20, row()), ob(20, row(mp))]
            clock = "Sensorpass at1800 uses initial21 M61.25 rows, all betweenO80/R60. Downstream20rows span1800..3600: first12 at1800..2790 every90s have ratio.0625, next7at2880..3420 plus3600 have ratio.03125. No ratio is pooled across prequalification rows. Mandatorymixing19rows1890..3600/span1710 remainspending, so no intervening sensor assessment modifies this leaf. All gaps<=180."
        completed = [
            {
                "collectorId": f["collectorId"],
                "kind": "window",
                "bounds": bd(first, last, count, "1800000000"),
                "emittedAtMicros": last,
                "status": lit["status"],
                "reason": None,
                "calendar": None,
                "metrics": deepcopy(lit["metrics"]),
                "components": deepcopy(lit["components"]),
                "companions": [],
                "hourlyObservations": [],
            }
        ]
        pending = [
            {
                "collectorId": "econ.sensor.mixing",
                "kind": "window",
                "bounds": bd(mixfirst, last, mixcount, mixspan),
                "reason": "window_pending",
                "calendar": None,
                "qualityIssues": [],
            }
        ]
        if kind == "gate-off":
            off = {
                "equipment_id": "AHU-A",
                "proof": 0,
                "outdoor": None,
                "return": None,
                "mixed": None,
                "damper": None,
                "cooling": None,
            }
            blocks = [block("0", "90000000", 21, off)]
            n = 21
            excluded = row()
            excluded.update(
                proof="off",
                parentEligibility="excluded",
                collectionEligibility="excluded",
                reason="proof_off",
            )
            observations = [ob(21, excluded)]
            completed = []
            pending = []
            clock = "KnownOFF before unused-null inputs means no sensor banks/positivequalification/latch failures or leaf collection. There is no false healthy leaf verdict. Initially false latches persist, current positive pass timestamps null, downstream qualification unknown."
        c: dict[str, Any] = {
            "id": f["prefix"] + "-" + kind,
            "conditionId": cond,
            "kind": kind,
            "title": f["prefix"] + " " + kind + " qualified full-parent case",
            "binding": deepcopy(binding),
            "parameters": {},
            "input": {"columns": sorted(v), "blocks": blocks},
            "basis": {
                "kind": "hand-derived",
                "derivation": clock
                + " "
                + (
                    "No leaf arithmetic attempted."
                    if kind == "gate-off"
                    else lit["basis"]
                ),
                "canonicalWireWitnessIds": []
                if kind == "gate-off"
                else [f"°F:{t}" for t in lit["temps"]]
                + (
                    ["°F:60.625"]
                    if kind == "boundary"
                    and cond == "aircx.econ.insufficient-outdoor-intake"
                    else []
                ),
                "sourceLocators": [
                    "PNNL-27338 "
                    + CONDITIONS[cond]["source"]["section"]
                    + " Figure"
                    + CONDITIONS[cond]["source"]["figure"],
                    "ea926 current sensor tests before downstream/qualification/strict1800<=span<3600",
                    "7fa450 and57ce18 sensor output/positive timestamp registry",
                ],
            },
            "expectedPath": "expected.json",
        }
        e = {
            "encoding": "rle-observations",
            "envelope": {
                "profileId": "oba-aircx-pnnl27338-corrected-v1",
                "conditionId": cond,
                "groupId": "economizer",
                "equipmentId": "AHU-A",
                "inputCount": n,
                "completedRecords": completed,
                "observationEligibility": [],
                "pendingState": pending,
                "abortedBanks": aborts,
                "parameterEvidence": resolve_parameters(CONDITIONS[cond], binding, {})[
                    "evidence"
                ],
            },
            "observationBlocks": observations,
        }
        dest = B / "cases" / c["id"]
        dest.mkdir()
        for name, obj in [("case.json", c), ("expected.json", e)]:
            text = pretty(obj) + "\n"
            assert json.loads(text) == obj
            (dest / name).write_text(text)
