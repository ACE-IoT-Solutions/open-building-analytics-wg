"""Serialize seven literal daily unoccupied hand cases, never an evaluator."""

from pathlib import Path
from copy import deepcopy
import json
import sys
import importlib.util
from typing import Any

B = Path("/tmp/oba-aircx-full-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
sys.path.insert(0, str(B.parent / "aircx-condition-cases/tools"))
spec = importlib.util.spec_from_file_location(
    "static_fixture", B.parent / "aircx-condition-cases/tests/test_aircx_semantics.py"
)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
from aircx_parameters import resolve_parameters  # noqa: E402
from aircx_static import CONDITIONS  # noqa: E402

S = {}
for p in B.glob("scalar-*.json"):
    for w in json.loads(p.read_text()).get("witnesses", []):
        S[w["id"]] = w
COND = "aircx.air.unoccupied-fan-operation"
COL = "air.daily.unoccupied"
base_binding, _ = module.fixture(COND)
base_binding.update(
    reportingTimezone="UTC",
    intendedSamplePeriodSeconds=300,
    scopeProvenance="Synthetic explicit fixed served-zone parent and weekly local schedule; no field claim",
)
NORMAL = {
    "localDate": "1970-01-01",
    "proof": "on",
    "parentEligibility": "eligible",
    "collectionEligibility": "collecting",
    "dailyEligibility": "eligible",
    "reason": None,
    "unavailableCohortIds": [],
    "sensorQualification": None,
    "sensorLatches": None,
    "sensorPassAtMicros": None,
}


def av(n, h, u):
    return {"state": "available", "value": n, "wireHex": h, "unit": u}


def skip(reason, unit):
    return {"state": "not_evaluated", "reason": reason, "unit": unit}


def block(start, step, repeat, values):
    return {
        "startMicroseconds": start,
        "stepMicroseconds": step,
        "repeat": repeat,
        "values": deepcopy(values),
    }


def ob(n, v):
    return {"repeat": n, "value": deepcopy(v)}


# Each tuple is an authored observed count/on-count/percentage, not computed from
# input rows. Empty denominator has no numerical percentage.
HOUR_FULL = [(12, 12, 100)] * 24
HOUR_OFF = [(12, 0, 0)] * 24
HOUR_SHORT = [(12, 9, 75), (12, 0, 0), (6, 0, 0)] + [(0, 0, None)] * 21
COUNTS = {
    0: "0x0.0p+0",
    9: "0x1.2000000000000p+3",
    30: "0x1.e000000000000p+4",
    287: "0x1.1f00000000000p+8",
    288: "0x1.2000000000000p+8",
    289: "0x1.2100000000000p+8",
}
PERCENT = {
    0: "0x0.0p+0",
    30: "0x1.e000000000000p+4",
    75: "0x1.2c00000000000p+6",
    100: "0x1.9000000000000p+6",
}
for kind in ["fault", "healthy", "boundary", "missing", "gap", "irregular", "gate-off"]:
    binding = deepcopy(base_binding)
    v = {
        "equipment_id": "AHU-A",
        "proof": 1,
        "supply": S["°F:68"]["canonicalValue"],
        "pressure": S["inH2O:1"]["canonicalValue"],
        "dampers": 50,
        "reheat": 0,
    }
    blocks = [block("0", "300000000", 289, v)]
    n = 289
    prior = 288
    parent = 288
    unocc = 288
    on = 288
    hours = HOUR_FULL
    percent = av(100, PERCENT[100], "%")
    status = "fault"
    reason = None
    quality = []
    component = "known_true"
    companion = {
        "id": "unoccupiedPressureInconsistency",
        "state": "not_evaluated",
        "reason": "short_circuit",
        "metrics": {"meanUnoccupiedPressure": skip("short_circuit", "inH2O")},
    }
    observations = [ob(288, NORMAL)]
    dest = deepcopy(NORMAL)
    dest["localDate"] = "1970-01-02"
    basis = "The full observed UTC prior day has288 complete eligible parent rows at0..86100s; original86400 midnight closes before destination quality. Explicit weekly schedule is empty occupied interval every day: all288 accepted rows are unoccupied and ON. Source count order(100*288)/288=100, strictly>30: fault. Pressure temporal mean/comparison is skipped, not invented from known current pressure. Each of24 actualUTC hours has12ON/12unoccupied observed samples,100%; hourly percentages are observations without hourly verdicts. New date remains pending."
    if kind == "healthy":
        v.update(proof=0, pressure=S["inH2O:0.125"]["canonicalValue"])
        blocks = [block("0", "300000000", 289, v)]
        on = 0
        hours = HOUR_OFF
        percent = av(0, PERCENT[0], "%")
        status = "pass"
        component = "known_false"
        off = deepcopy(NORMAL)
        off["proof"] = "off"
        observations = [ob(288, off)]
        dest = deepcopy(off)
        dest["localDate"] = "1970-01-02"
        companion = {
            "id": "unoccupiedPressureInconsistency",
            "state": "pass",
            "reason": None,
            "metrics": {
                "meanUnoccupiedPressure": av(0.125, "0x1.0000000000000p-3", "inH2O")
            },
        }
        basis = "KnownOFF is valid AIR daily evidence with complete parents, not exclusion. All288 rows unoccupied,0ON; (100*0)/288=0, not>30, so primary pass. Chronological288 copies.125in sum36 exactly /288=.125, strictly below.2 source threshold; companion pass. All24 observed hours have12unoccupied/0ON,0%. No ordinary startup/held hours are imported."
    if kind == "boundary":
        binding["schedule"]["weekly"] = {
            str(i): [{"startMinute": 150, "endMinute": 1440}] for i in range(1, 8)
        }
        v["pressure"] = S["inH2O:0.125"]["canonicalValue"]
        offv = deepcopy(v)
        offv["proof"] = 0
        blocks = [
            block("0", "300000000", 9, v),
            block("2700000000", "300000000", 280, offv),
        ]
        unocc = 30
        on = 9
        hours = HOUR_SHORT
        percent = av(30, PERCENT[30], "%")
        status = "pass"
        component = "known_false"
        off = deepcopy(NORMAL)
        off["proof"] = "off"
        occupied = deepcopy(off)
        occupied.update(
            collectionEligibility="leaf_not_applicable",
            dailyEligibility="excluded",
            reason="leaf_not_applicable",
        )
        observations = [ob(9, NORMAL), ob(21, off), ob(258, occupied)]
        dest = deepcopy(off)
        dest["localDate"] = "1970-01-02"
        companion = {
            "id": "unoccupiedPressureInconsistency",
            "state": "pass",
            "reason": None,
            "metrics": {
                "meanUnoccupiedPressure": av(0.125, "0x1.0000000000000p-3", "inH2O")
            },
        }
        basis = "Explicit occupied[150,1440) leaves first150minutes unoccupied:30 observed rows,9ON followed21OFF. All288 parents remain eligible; known occupied rows are selected-stream excluded. Source order(100*9)/30=30 exactly; strict>30 false. Thirty.125in values sum3.75 /30=.125<.2, companion pass. Hour0 has9ON/12=75%;hour1 0/12=0%;hour2 0/6=0%;remaining21hours have zero unoccupied denominator, runPercent unavailable/unobserved, not0%. Destination next midnight is unoccupiedOFF and begins pending."
    if kind == "missing":
        badv = deepcopy(v)
        badv["supply"] = None
        blocks = [
            block("0", "300000000", 1, badv),
            block("300000000", "300000000", 288, v),
        ]
        parent = 287
        unocc = 287
        on = 287
        hours = [(11, 11, 100)] + [(12, 12, 100)] * 23
        percent = skip("missing_evidence", "%")
        status = "not_assessed"
        reason = "missing_evidence"
        quality = ["missing_evidence"]
        component = "not_evaluated"
        bad = deepcopy(NORMAL)
        bad.update(
            parentEligibility="unknown",
            collectionEligibility="unknown",
            dailyEligibility="unknown",
            reason="missing_evidence",
            unavailableCohortIds=["supply"],
        )
        observations = [ob(1, bad), ob(287, NORMAL)]
        companion = {
            "id": "unoccupiedPressureInconsistency",
            "state": "not_evaluated",
            "reason": "missing_evidence",
            "metrics": {"meanUnoccupiedPressure": skip("missing_evidence", "inH2O")},
        }
        basis = "Missing first SAT invalidates full parent despite knownON proof. Preserve288 observed rows,287 eligible/unoccupied/ON samples. Day quality missing_evidence takes precedence: primary count percentage/comparison and companion mean/comparison are skipped. Observed counts remain factual. Hour0 reports11observed eligible unoccupied/11ON, otherhours12/12, with100% observed fractions; these do not claim complete day quality. Destination midnight valid, new pending date only."
    if kind == "gap":
        blocks = [
            block("0", "300000000", 1, v),
            block("600000000", "300000000", 287, v),
        ]
        n = 288
        prior = 287
        parent = 287
        unocc = 287
        on = 287
        hours = [(11, 11, 100)] + [(12, 12, 100)] * 23
        percent = skip("data_gap", "%")
        status = "not_assessed"
        reason = "data_gap"
        quality = ["data_gap"]
        component = "not_evaluated"
        gaprow = deepcopy(NORMAL)
        gaprow["reason"] = "data_gap"
        observations = [ob(1, NORMAL), ob(1, gaprow), ob(285, NORMAL)]
        companion = {
            "id": "unoccupiedPressureInconsistency",
            "state": "not_evaluated",
            "reason": "data_gap",
            "metrics": {"meanUnoccupiedPressure": skip("data_gap", "inH2O")},
        }
        basis = "Original0→600s link exceeds300; no row300 is fabricated. Prior date retains287 actual eligible/unoccupied/ON observations, with hour0 count11 and otherhours12. data_gap makes day not_assessed and skips primary/companion arithmetic. Observed hour fractions remain explicitly count-qualified100%; they are not completed hourly verdicts. Date closes at actual86400 and destination belongs new pending date."
    if kind == "irregular":
        blocks = [
            block("0", "300000000", 1, v),
            block("150000000", "300000000", 1, v),
            block("300000000", "300000000", 288, v),
        ]
        n = 290
        prior = 289
        parent = 289
        unocc = 289
        on = 289
        hours = [(13, 13, 100)] + [(12, 12, 100)] * 23
        observations = [ob(289, NORMAL)]
        basis = "An actual150-second observation adds one sample without interpolation/duration weighting. Prior day has289eligible/unoccupied/ON samples and source(100*289)/289=100>30. Hour0 has13/13, remaininghours12/12, all100%. Primary fault skips pressure companion. Midnight closes observed date and begins new pending date."
    if kind == "gate-off":
        binding["schedule"]["weekly"] = {
            str(i): [{"startMinute": 0, "endMinute": 1440}] for i in range(1, 8)
        }
        unocc = 0
        on = 0
        hours = [(0, 0, None)] * 24
        percent = {"state": "unavailable", "reason": "unobserved", "unit": "%"}
        status = "not_assessed"
        reason = "no_unoccupied_data"
        quality = ["no_unoccupied_data"]
        component = "not_evaluated"
        occupied = deepcopy(NORMAL)
        occupied.update(
            collectionEligibility="leaf_not_applicable",
            dailyEligibility="excluded",
            reason="leaf_not_applicable",
        )
        observations = [ob(288, occupied)]
        dest = deepcopy(occupied)
        dest["localDate"] = "1970-01-02"
        companion = {
            "id": "unoccupiedPressureInconsistency",
            "state": "not_assessed",
            "reason": "no_unoccupied_data",
            "metrics": {
                "meanUnoccupiedPressure": {
                    "state": "unavailable",
                    "reason": "unobserved",
                    "unit": "inH2O",
                }
            },
        }
        basis = "Explicit occupied[0,1440) covers every local minute. All288 complete parents remain eligible, but selected unoccupied stream excludes every row. Factual unoccupied/ON counts0 do not create a denominator: runPercent unavailable/unobserved, no pressure mean, primary not_assessed/no_unoccupied_data. All24actual hour buckets have zero unoccupied denominator and unavailable/unobserved percentage, never0%. Destination starts observed incomplete pending date, not an EOF result."
    observations.append(ob(1, dest))
    hour_records = []
    for hour, (denom, ones, pct) in enumerate(hours):
        hour_records.append(
            {
                "hourStartMicros": str(hour * 3600000000),
                "localHourWithOffset": f"1970-01-01T{hour:02}:00:00+00:00",
                "unoccupiedSampleCount": denom,
                "onCount": ones,
                "runPercent": {
                    "state": "unavailable",
                    "reason": "unobserved",
                    "unit": "%",
                }
                if pct is None
                else av(pct, PERCENT[pct], "%"),
            }
        )
    expected: dict[str, Any] = {
        "encoding": "rle-observations",
        "envelope": {
            "profileId": "oba-aircx-pnnl27338-corrected-v1",
            "conditionId": COND,
            "groupId": "airside",
            "equipmentId": "AHU-A",
            "inputCount": n,
            "completedRecords": [
                {
                    "collectorId": COL,
                    "kind": "local-date",
                    "bounds": {
                        "firstSampleMicros": "0",
                        "lastSampleMicros": "86100000000",
                        "sampleCount": prior,
                        "spanMicroseconds": "86100000000",
                    },
                    "emittedAtMicros": "86400000000",
                    "status": status,
                    "reason": reason,
                    "calendar": {
                        "localDate": "1970-01-01",
                        "timezone": "UTC",
                        "startMidnightMicros": "0",
                        "endMidnightMicros": "86400000000",
                        "qualityIssues": quality,
                    },
                    "metrics": {
                        "unoccupiedRunPercent": percent,
                        "unoccupiedSampleCount": av(unocc, COUNTS[unocc], "count"),
                        "unoccupiedOnCount": av(on, COUNTS[on], "count"),
                        "parentEligibleCount": av(parent, COUNTS[parent], "count"),
                    },
                    "components": [
                        {"id": "runFractionAbove", "state": component, "reason": reason}
                    ],
                    "companions": [companion],
                    "hourlyObservations": hour_records,
                }
            ],
            "observationEligibility": [],
            "pendingState": [
                {
                    "collectorId": COL,
                    "kind": "local-date",
                    "bounds": {
                        "firstSampleMicros": "86400000000",
                        "lastSampleMicros": "86400000000",
                        "sampleCount": 1,
                        "spanMicroseconds": "0",
                    },
                    "reason": "incomplete_day",
                    "calendar": {
                        "localDate": "1970-01-02",
                        "timezone": "UTC",
                        "startMidnightMicros": "86400000000",
                        "endMidnightMicros": "172800000000",
                        "qualityIssues": ["incomplete_day"],
                    },
                    "qualityIssues": ["incomplete_day"],
                }
            ],
            "abortedBanks": [],
            "parameterEvidence": resolve_parameters(CONDITIONS[COND], binding, {})[
                "evidence"
            ],
        },
        "observationBlocks": observations,
    }
    case: dict[str, Any] = {
        "id": "air-daily-unoccupied-" + kind,
        "conditionId": COND,
        "kind": kind,
        "title": "Unoccupied " + kind + " count-based daily screening",
        "binding": binding,
        "parameters": {},
        "input": {"columns": sorted(v), "blocks": blocks},
        "basis": {
            "kind": "hand-derived",
            "derivation": basis,
            "canonicalWireWitnessIds": [
                "°F:68",
                "inH2O:0.125" if kind in ("healthy", "boundary") else "inH2O:1",
            ],
            "sourceLocators": [
                "PNNL-27338 §2.5.1–2.5.2 Figure2.13",
                "ea926 daily/full-parent/explicit-schedule/count-percentage rules",
                "873080 fixed unoccupied companion/hour serialization registry",
            ],
        },
        "expectedPath": "expected.json",
    }
    d = B / "cases" / case["id"]
    d.mkdir()
    (d / "case.json").write_text(json.dumps(case, ensure_ascii=False, indent=2) + "\n")
    # Formatting only: each literal hour is one readable JSON record, avoiding a
    # >500-line file. Assert exact parsed identity before writing the expected file.
    compact = deepcopy(expected)
    compact["envelope"]["completedRecords"][0]["hourlyObservations"] = (
        "__HOUR_RECORDS__"
    )
    text = (
        json.dumps(compact, ensure_ascii=False, indent=2).replace(
            '"__HOUR_RECORDS__"',
            "[\n"
            + ",\n".join(
                "          " + json.dumps(h, ensure_ascii=False) for h in hour_records
            )
            + "\n        ]",
        )
        + "\n"
    )
    assert json.loads(text) == expected
    (d / "expected.json").write_text(text)
