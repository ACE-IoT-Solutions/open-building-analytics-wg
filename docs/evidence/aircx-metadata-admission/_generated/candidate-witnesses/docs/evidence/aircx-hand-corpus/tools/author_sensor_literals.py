"""Literal mixing/open hand cases; no predicate, latch or bank evaluator."""

from pathlib import Path
from copy import deepcopy
import json
import sys
import importlib.util
from typing import TypedDict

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
COND = "aircx.econ.temperature-sensor-inconsistency"
MIX = "econ.sensor.mixing"
OPEN = "econ.sensor.fully-open"
binding, _ = module.fixture(COND)
binding.update(
    reportingTimezone="UTC",
    intendedSamplePeriodSeconds=90,
    scopeProvenance="Synthetic ownAHU explicit aligned sensor/controller cohorts; no field installation claim",
)
NAMES = [
    "outdoorMinusMixedAbove",
    "returnMinusMixedAbove",
    "mixedMinusOutdoorAbove",
    "mixedMinusReturnAbove",
]
METRICS = [
    "meanOutdoorMinusMixed",
    "meanReturnMinusMixed",
    "meanMixedMinusOutdoor",
    "meanMixedMinusReturn",
]
U = "°F difference"


class LiteralCase(TypedDict):
    temps: tuple[int, int, int]
    status: str
    metrics: list[dict[str, object]]
    states: list[str]
    basis: str


def av(n, h) -> dict[str, object]:
    return {"state": "available", "value": n, "wireHex": h, "unit": U}


def skip() -> dict[str, object]:
    return {"state": "not_evaluated", "reason": "short_circuit", "unit": U}


def bd(first, last, count, span):
    return {
        "firstSampleMicros": first,
        "lastSampleMicros": last,
        "sampleCount": count,
        "spanMicroseconds": span,
    }


def block(start, step, count, values):
    return {
        "startMicroseconds": start,
        "stepMicroseconds": step,
        "repeat": count,
        "values": deepcopy(values),
    }


def row(qualification="unknown", mix=False, op=False, mp=None, fp=None):
    return {
        "localDate": "1970-01-01",
        "proof": "on",
        "parentEligibility": "eligible",
        "collectionEligibility": "collecting",
        "dailyEligibility": None,
        "reason": None,
        "unavailableCohortIds": [],
        "sensorQualification": qualification,
        "sensorLatches": {"mixing": mix, "fullyOpen": op},
        "sensorPassAtMicros": {"mixing": mp, "fullyOpen": fp},
    }


def ob(count, value):
    return {"repeat": count, "value": deepcopy(value)}


def values(o, r, m, damper=50):
    return {
        "equipment_id": "AHU-A",
        "proof": 1,
        "outdoor": S[f"°F:{o}"]["canonicalValue"],
        "return": S[f"°F:{r}"]["canonicalValue"],
        "mixed": S[f"°F:{m}"]["canonicalValue"],
        "damper": damper,
        "cooling": 0,
    }


LITERALS: dict[str, LiteralCase] = {
    "fault": {
        "temps": (68, 86, 59),
        "status": "fault",
        "metrics": [
            av(9, "0x1.2000000000000p+3"),
            av(27, "0x1.b000000000000p+4"),
            skip(),
            skip(),
        ],
        "states": ["known_true", "known_true", "not_evaluated", "not_evaluated"],
        "basis": "Wire68/86/59 give pairedO-M9>4 thenR-M27>4 true; OR short-circuits the second conjunction. All21 identical paired differences have exact means9 and27. Failure sets only mixing latch; no positive pass timestamp.",
    },
    "healthy": {
        "temps": (50, 80, 68),
        "status": "pass",
        "metrics": [
            av(-18, "-0x1.2000000000000p+4"),
            skip(),
            av(18, "0x1.2000000000000p+4"),
            av(-12, "-0x1.8000000000000p+3"),
        ],
        "states": ["known_false", "not_evaluated", "known_true", "known_false"],
        "basis": "Wire50/80/68 giveO-M-18>4 false (R-M skipped), thenM-O18>4 true andM-R-12>4 false. Mixing pass clears own latch and timestamps currentclosure. Damper50<=90 means no open pass is required; qualification becomes qualified.",
    },
    "boundary": {
        "temps": (59, 86, 55),
        "status": "pass",
        "metrics": [
            av(4, "0x1.0000000000000p+2"),
            skip(),
            av(-4, "-0x1.0000000000000p+2"),
            skip(),
        ],
        "states": ["known_false", "not_evaluated", "known_false", "not_evaluated"],
        "basis": "Wire59/86/55 giveO-M4, equal allowance: strict>4 false. R-M skipped. M-O-4>4 false, M-R skipped. Exact equality is a mixing pass, not a sensor failure.",
    },
}


def record(lit, first, last, count, span, closure):
    return {
        "collectorId": MIX,
        "kind": "window",
        "bounds": bd(first, last, count, span),
        "emittedAtMicros": closure,
        "status": lit["status"],
        "reason": None,
        "calendar": None,
        "metrics": dict(zip(METRICS, deepcopy(lit["metrics"]), strict=True)),
        "components": [
            {
                "id": name,
                "state": state,
                "reason": "short_circuit" if state == "not_evaluated" else None,
            }
            for name, state in zip(NAMES, lit["states"], strict=True)
        ],
        "companions": [],
        "hourlyObservations": [],
    }


def emit(
    identifier,
    kind,
    blocks,
    observations,
    n,
    completed,
    pending,
    aborts,
    basis,
    temps,
    custom_binding=None,
):
    b = deepcopy(binding if custom_binding is None else custom_binding)
    c = {
        "id": identifier,
        "conditionId": COND,
        "kind": kind,
        "title": identifier + " full-parent sensor hand case",
        "binding": b,
        "parameters": {},
        "input": {
            "columns": [
                "cooling",
                "damper",
                "equipment_id",
                "mixed",
                "outdoor",
                "proof",
                "return",
            ],
            "blocks": blocks,
        },
        "basis": {
            "kind": "hand-derived",
            "derivation": basis,
            "canonicalWireWitnessIds": [f"°F:{v}" for v in temps],
            "sourceLocators": [
                "PNNL-27338 §3.2.1–3.2.2 Figures3.2/3.3",
                "ea926 append-current/independent sensor collectors/latches",
                "7fa450 sensor collection+short-circuit and57ce18 positive timestamp exposure",
            ],
        },
        "expectedPath": "expected.json",
    }
    e = {
        "encoding": "rle-observations",
        "envelope": {
            "profileId": "oba-aircx-pnnl27338-corrected-v1",
            "conditionId": COND,
            "groupId": "economizer",
            "equipmentId": "AHU-A",
            "inputCount": n,
            "completedRecords": completed,
            "observationEligibility": [],
            "pendingState": pending,
            "abortedBanks": aborts,
            "parameterEvidence": resolve_parameters(CONDITIONS[COND], b, {})[
                "evidence"
            ],
        },
        "observationBlocks": observations,
    }
    d = B / "cases" / identifier
    d.mkdir()
    for name, obj in [("case.json", c), ("expected.json", e)]:
        # Scalar-only maps are kept readable by ordinary JSON formatting here.
        (d / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


for kind in ["fault", "healthy", "boundary", "missing", "gap", "irregular", "gate-off"]:
    lit = LITERALS[kind if kind in ("healthy", "boundary") else "fault"]
    v = values(*lit["temps"])
    blocks = [block("0", "90000000", 21, v)]
    count = 21
    first = "0"
    last = "1800000000"
    closure = last
    n = 21
    observations = [ob(20, row())]
    aborts = []
    basis = "Mixing appends current0..1800s every90s:21observations, span1800s<3600 and count>=20. At1800 compare/clear. Damper50 never starts open timer. No pending bank remains; no ordinaryAir startup applies. "
    if kind == "missing":
        bad = deepcopy(v)
        bad["mixed"] = None
        blocks = [block("0", "90000000", 1, bad), block("90000000", "90000000", 21, v)]
        first = "90000000"
        last = "1890000000"
        closure = last
        n = 22
        missing = row()
        missing.update(
            parentEligibility="unknown",
            collectionEligibility="unknown",
            reason="missing_evidence",
            unavailableCohortIds=["mixed"],
        )
        observations = [ob(1, missing), ob(20, row())]
        basis = "First missingMAT makes global parent unknown, no bank/abort exists. Complete rows90..1890s give21observations/span1800, compare/clear at1890. No point is dropped from a partial cohort. "
    if kind == "gap":
        blocks = [block("0", "90000000", 11, v), block("1260000000", "90000000", 21, v)]
        first = "1260000000"
        last = "3060000000"
        closure = last
        n = 32
        gap = row()
        gap["reason"] = "data_gap"
        observations = [ob(11, row()), ob(1, gap), ob(19, row())]
        aborts = [
            {
                "collectorId": MIX,
                "bounds": bd("0", "900000000", 11, "900000000"),
                "interruptedAtMicros": "1260000000",
                "reason": "data_gap",
            }
        ]
        basis = "Eleven accepted0..900s rows precede360s gap to1260. Abort that11row/span900 bank. New21 rows1260..3060s independently span1800, compare/clear; only destination1260 has data_gap reason. No latch existed before gap and no interpolation is invented. "
    if kind == "irregular":
        blocks = [
            block("0", "90000000", 1, v),
            block("45000000", "90000000", 1, v),
            block("90000000", "90000000", 20, v),
        ]
        count = 22
        n = 22
        observations = [ob(21, row())]
        basis = "Actual45s row adds a22nd observation to0..1800. All links<=90s, no weighting/interpolation; identical differences sum198/22=9 and594/22=27 exactly. Append-current closes1800/span1800/count22. "
    completed = [record(lit, first, last, count, "1800000000", closure)]
    observations.append(
        ob(
            1,
            row("blocked_problem", mix=True)
            if lit["status"] == "fault"
            else row("qualified", mp=closure),
        )
    )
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
        excluded = row()
        excluded.update(
            proof="off",
            parentEligibility="excluded",
            collectionEligibility="excluded",
            reason="proof_off",
        )
        observations = [ob(21, excluded)]
        completed = []
        basis = "KnownOFF excludes before any unused temperature/controller conversion. All unused cells null do not create missing evidence. Initially false latches remain false, current positive pass timestamps null, qualification unknown; no collector/pending/aborted/result is fabricated. "
    emit(
        "econ-sensor-mixing-" + kind,
        kind,
        blocks,
        observations,
        n,
        completed,
        [],
        aborts,
        basis
        + ("No sensor comparison attempted." if kind == "gate-off" else lit["basis"]),
        lit["temps"] if kind != "gate-off" else (),
    )
# Additional independently hand-derived fully-open records occur before mixing
# window readiness, proving stabilization and strict post-stabilization count.
for kind, temps, mean, h, status in [
    ("fault", (50, 80, 59), 9, "0x1.2000000000000p+3", "fault"),
    ("healthy", (59, 86, 59), 0, "0x0.0p+0", "pass"),
    ("boundary", (50, 80, 55), 5, "0x1.4000000000000p+2", "pass"),
]:
    v = values(*temps, damper=100)
    b = deepcopy(binding)
    b["intendedSamplePeriodSeconds"] = 60
    open_record = {
        "collectorId": OPEN,
        "kind": "window",
        "bounds": bd("300000000", "1500000000", 21, "1200000000"),
        "emittedAtMicros": "1500000000",
        "status": status,
        "reason": None,
        "calendar": None,
        "metrics": {"meanAbsoluteOutdoorMixedDifference": av(mean, h)},
        "components": [
            {
                "id": "meanAbsoluteDifferenceAbove",
                "state": "known_true" if status == "fault" else "known_false",
                "reason": None,
            }
        ],
        "companions": [],
        "hourlyObservations": [],
    }
    pending = [
        {
            "collectorId": MIX,
            "kind": "window",
            "bounds": bd("0", "1500000000", 26, "1500000000"),
            "reason": "window_pending",
            "calendar": None,
            "qualityIssues": [],
        }
    ]
    observations = [
        ob(25, row()),
        ob(
            1,
            row("blocked_problem", op=True)
            if status == "fault"
            else row(fp="1500000000"),
        ),
    ]
    emit(
        "econ-sensor-open-" + kind,
        kind,
        [block("0", "60000000", 26, v)],
        observations,
        26,
        [open_record],
        pending,
        [],
        f"Current damper100>90 seeds open timer0. Rows60..240 precede stabilization;300..1500s give21 poststabilization samples, strict count>20. Their constant absolute wireO-M is{mean}°F, so mean{mean}; strict>5 is"
        + (
            " true."
            if status == "fault"
            else " false, including equality5."
            if kind == "boundary"
            else " false."
        )
        + " Open bank/timer clear after1500 assessment. Mixing always collected26rows0..1500/span1500 and stayspending, no mixing pass yet. Openpass alone cannot qualify downstream; a failure sets only open latch.",
        temps,
        b,
    )
