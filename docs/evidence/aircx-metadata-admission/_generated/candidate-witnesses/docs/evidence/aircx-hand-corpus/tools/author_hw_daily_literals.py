"""Serialize literal daily hand outcomes; no clock-quality or FDD evaluator."""

from pathlib import Path
from copy import deepcopy
import json
import sys
import importlib.util
from typing import Any, TypedDict

B = Path("/tmp/oba-aircx-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
sys.path.insert(0, str(B.parent / "aircx-condition-cases/tools"))
spec = importlib.util.spec_from_file_location(
    "static_binding_fixture",
    B.parent / "aircx-condition-cases/tests/test_aircx_semantics.py",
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


def av(n, h, u):
    return {"state": "available", "value": n, "wireHex": h, "unit": u}


def block(start, repeat, values):
    return {
        "startMicroseconds": start,
        "stepMicroseconds": "300000000",
        "repeat": repeat,
        "values": deepcopy(values),
    }


def bounds(first, last, count, span):
    return {
        "firstSampleMicros": first,
        "lastSampleMicros": last,
        "sampleCount": count,
        "spanMicroseconds": span,
    }


class ObservationBlock(TypedDict):
    repeat: int
    value: dict[str, object]


normal: dict[str, object] = {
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
counts = {
    288: "0x1.2000000000000p+8",
    287: "0x1.1f00000000000p+8",
    289: "0x1.2100000000000p+8",
    0: "0x0.0p+0",
}
families = [
    (
        "aircx.hw.no-loop-pressure-target-reset",
        "hw-daily-pressure",
        "hw.daily.pressure-target",
        "loopPressureTarget",
        "psi",
        "Pa",
        10,
        0,
        2.5,
        5,
        2.5,
        "0x1.4000000000000p+1",
        5,
        "0x1.4000000000000p+2",
    ),
    (
        "aircx.hw.no-supply-water-target-reset",
        "hw-daily-supply",
        "hw.daily.supply-target",
        "supplyWaterTemperatureTarget",
        "°F",
        "°C",
        150,
        150,
        140,
        130,
        10,
        "0x1.4000000000000p+3",
        20,
        "0x1.4000000000000p+4",
    ),
]
for (
    cond,
    prefix,
    col,
    target,
    wireunit,
    si,
    constant,
    base,
    bound,
    healthy,
    boundrange,
    boundhex,
    healthyrange,
    healthyhex,
) in families:
    b, _ = module.fixture(cond)
    b.update(
        reportingTimezone="UTC",
        intendedSamplePeriodSeconds=300,
        scopeProvenance="Synthetic fixed ordered full HW parent; no installation claim",
    )
    b["optionalTargets"][target] = {
        "cohortId": "target",
        "unit": si,
        "members": [
            {
                "memberId": "target.1",
                "equipmentId": "AHU-A",
                "column": "target",
                "provenance": "Explicit synthetic selected controller target, not a sensor substitute",
            }
        ],
        "scopeProvenance": "Single fixed selected target cohort",
    }
    v = {
        "equipment_id": "AHU-A",
        "pressure": S["psi:10"]["canonicalValue"],
        "proof": 1,
        "pumps": 50,
        "supply": S["°F:150"]["canonicalValue"],
        "return": S["°F:130"]["canonicalValue"],
        "target": S[f"{wireunit}:{constant}"]["canonicalValue"],
    }
    for kind in [
        "fault",
        "healthy",
        "boundary",
        "missing",
        "gap",
        "irregular",
        "gate-off",
    ]:
        values = deepcopy(v)
        blocks = [block("0", 289, values)]
        n = 289
        observed = 288
        parent = 288
        finite = 288
        quality = []
        status = "fault"
        reason = None
        rangevalue = 0
        rangehex = "0x0.0p+0"
        component = "known_true"
        obs: list[ObservationBlock] = [{"repeat": 288, "value": deepcopy(normal)}]
        derivation = "The289 observed rows0..86400s at300s cadence close the prior UTC date at86400 BEFORE destination-row quality. Prior observed bounds0..86100s contain288rows; the new date retains its one midnight row as pending. Parent rows are all eligible, selected target rows complete. No artificial EOF closure."
        if kind in ("healthy", "boundary"):
            left = deepcopy(v)
            left["target"] = S[f"{wireunit}:{base}"]["canonicalValue"]
            right = deepcopy(v)
            right["target"] = S[
                f"{wireunit}:{healthy if kind == 'healthy' else bound}"
            ]["canonicalValue"]
            blocks = [
                block("0", 144, left),
                block("43200000000", 144, right),
                block("86400000000", 1, v),
            ]
            status = "pass"
            component = "known_false"
            rangevalue = healthyrange if kind == "healthy" else boundrange
            rangehex = healthyhex if kind == "healthy" else boundhex
            derivation += f" Target extrema are{base} and{healthy if kind == 'healthy' else bound}{wireunit}, with exact range{rangevalue}; strict range-below threshold is false."
        if kind == "fault":
            derivation += f" All selected target wire values are exact{constant}{wireunit}; observed range0 is strictly below the published allowance."
        if kind == "missing":
            hole = deepcopy(v)
            hole["target"] = None
            blocks = [block("0", 1, hole), block("300000000", 288, v)]
            finite = 287
            quality = ["missing_evidence"]
            status = "not_assessed"
            reason = "missing_evidence"
            component = "not_evaluated"
            bad = deepcopy(normal)
            bad.update(
                dailyEligibility="unknown",
                collectionEligibility="unknown",
                reason="missing_evidence",
                unavailableCohortIds=["target"],
            )
            obs = [
                {"repeat": 1, "value": bad},
                {"repeat": 287, "value": deepcopy(normal)},
            ]
            derivation += " Midnight selected target alone is missing. All288 parents remain eligible;287 finite target observations retain range0. The required evidence hole makes the day unassessed; skip range comparison rather than call suspicious range a fault."
        if kind == "gap":
            blocks = [block("0", 1, v), block("600000000", 287, v)]
            n = 288
            observed = 287
            parent = 287
            finite = 287
            quality = ["data_gap"]
            status = "not_assessed"
            reason = "data_gap"
            component = "not_evaluated"
            gaprow = deepcopy(normal)
            gaprow["reason"] = "data_gap"
            obs = [
                {"repeat": 1, "value": deepcopy(normal)},
                {"repeat": 1, "value": gaprow},
                {"repeat": 285, "value": deepcopy(normal)},
            ]
            derivation = "Row0 is followed by600s, beyond fixed300s maximum. All later gaps are300s through86400. Prior date retains287 observed/eligible/finite target rows and known range0, but data_gap takes precedence and the comparison is not evaluated. No daily abort/drop/reset fabricates a clean replacement day. Destination midnight begins the new pending date."
        if kind == "irregular":
            first = block("0", 1, v)
            half = block("150000000", 1, v)
            blocks = [first, half, block("300000000", 288, v)]
            n = 290
            observed = 289
            parent = 289
            finite = 289
            obs = [{"repeat": 289, "value": deepcopy(normal)}]
            derivation = "Observed rows0,150,300,600,...,86400 have admissible150/300s links. Prior date has289 actual rows, all parent/target eligible, known range0 and fault. No time-weighted denominator or interpolated row is added; bounds remain0..86100. Destination86400 is new pending day."
        if kind == "gate-off":
            off = {
                "equipment_id": "AHU-A",
                "proof": 0,
                "pressure": None,
                "pumps": None,
                "supply": None,
                "return": None,
                "target": None,
            }
            blocks = [block("0", 289, off)]
            parent = 0
            finite = 0
            status = "not_assessed"
            reason = "no_eligible_data"
            component = "not_evaluated"
            quality = ["no_eligible_data"]
            offrow = deepcopy(normal)
            offrow.update(
                proof="off",
                parentEligibility="excluded",
                collectionEligibility="excluded",
                dailyEligibility="excluded",
                reason="proof_off",
            )
            obs = [{"repeat": 288, "value": offrow}]
            derivation = "A complete observed calendar day of known boilerOFF excludes all rows BEFORE unused globals or target conversion.288 original observations,0 eligible parents,0 finite eligible targets. No missing-evidence flags. No eligible data gives not_assessed, not a healthy range; range unavailable/no_eligible_data and comparison skipped. Midnight destination seeds observed pending date, still OFF."
        tail = deepcopy(obs[-1]["value"])
        tail["localDate"] = "1970-01-02"
        tail["reason"] = "proof_off" if kind == "gate-off" else None
        obs.append({"repeat": 1, "value": tail})
        calendar = {
            "localDate": "1970-01-01",
            "timezone": "UTC",
            "startMidnightMicros": "0",
            "endMidnightMicros": "86400000000",
            "qualityIssues": quality,
        }
        metrics = {
            "targetRange": av(
                rangevalue, rangehex, "°F difference" if wireunit == "°F" else "psi"
            )
            if finite
            else {
                "state": "unavailable",
                "reason": "no_eligible_data",
                "unit": "°F difference" if wireunit == "°F" else "psi",
            },
            "parentEligibleCount": av(parent, counts[parent], "count"),
            "targetEligibleCount": av(finite, counts[finite], "count"),
        }
        expected = {
            "encoding": "rle-observations",
            "envelope": {
                "profileId": "oba-aircx-pnnl27338-corrected-v1",
                "conditionId": cond,
                "groupId": "hot-water",
                "equipmentId": "AHU-A",
                "inputCount": n,
                "completedRecords": [
                    {
                        "collectorId": col,
                        "kind": "local-date",
                        "bounds": bounds("0", "86100000000", observed, "86100000000"),
                        "emittedAtMicros": "86400000000",
                        "status": status,
                        "reason": reason,
                        "calendar": calendar,
                        "metrics": metrics,
                        "components": [
                            {"id": "rangeBelow", "state": component, "reason": reason}
                        ],
                        "companions": [],
                        "hourlyObservations": [],
                    }
                ],
                "observationEligibility": [],
                "pendingState": [
                    {
                        "collectorId": col,
                        "kind": "local-date",
                        "bounds": bounds("86400000000", "86400000000", 1, "0"),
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
                "parameterEvidence": resolve_parameters(CONDITIONS[cond], b, {})[
                    "evidence"
                ],
            },
            "observationBlocks": obs,
        }
        case: dict[str, Any] = {
            "id": prefix + "-" + kind,
            "conditionId": cond,
            "kind": kind,
            "title": prefix + " " + kind + " completed local-date outcome",
            "binding": deepcopy(b),
            "parameters": {},
            "input": {"columns": sorted(v), "blocks": blocks},
            "basis": {
                "kind": "hand-derived",
                "derivation": derivation,
                "canonicalWireWitnessIds": [
                    "psi:10",
                    "°F:150",
                    "°F:130",
                    f"{wireunit}:{constant}",
                ]
                + (
                    [
                        f"{wireunit}:{base}",
                        f"{wireunit}:{healthy if kind == 'healthy' else bound}",
                    ]
                    if kind in ("healthy", "boundary")
                    else []
                ),
                "sourceLocators": [
                    "PNNL-27338 "
                    + CONDITIONS[cond]["source"]["section"]
                    + " Figure"
                    + CONDITIONS[cond]["source"]["figure"],
                    "ea926 operational daily tri-state/calendar/strict inequalities",
                    "Root-approved daily-count-registry31552 and skipped quality component convention",
                ],
            },
            "expectedPath": "expected.json",
        }
        d = B / "cases" / case["id"]
        d.mkdir()
        for name, obj in [("case.json", case), ("expected.json", expected)]:
            (d / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")
