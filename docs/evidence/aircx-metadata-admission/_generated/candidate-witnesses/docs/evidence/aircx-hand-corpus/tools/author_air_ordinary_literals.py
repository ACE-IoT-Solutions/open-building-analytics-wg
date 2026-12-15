"""Serialize literal Air parent timing and separately hand-declared leaf outcomes.

There is no measurement expression, warmup timer, bank, sort or predicate
implementation here. Timing blocks/bounds/states are explicit hand constants.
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
for p in B.glob("scalar-*.json"):
    for w in json.loads(p.read_text()).get("witnesses", []):
        S[w["id"]] = w
families = json.loads((B / "air-ordinary-literal-table.json").read_text())["families"]
NORMAL = {
    "localDate": "1970-01-01",
    "proof": "on",
    "parentEligibility": "eligible",
    "collectionEligibility": "collecting",
    "dailyEligibility": None,
    "reason": None,
    "unavailableCohortIds": [],
    "sensorQualification": None,
    "sensorLatches": None,
    "sensorPassAtMicros": None,
}
WARM = deepcopy(NORMAL)
WARM.update(collectionEligibility="warmup", reason="warmup")


def block(start, step, repeat, values):
    return {
        "startMicroseconds": start,
        "stepMicroseconds": step,
        "repeat": repeat,
        "values": deepcopy(values),
    }


def obs(repeat, value):
    return {"repeat": repeat, "value": deepcopy(value)}


def bounds(first, last, count, span):
    return {
        "firstSampleMicros": first,
        "lastSampleMicros": last,
        "sampleCount": count,
        "spanMicroseconds": span,
    }


for family in families:
    cond = family["conditionId"]
    binding, _ = module.fixture(cond)
    binding.update(
        reportingTimezone="UTC",
        intendedSamplePeriodSeconds=60,
        scopeProvenance="Synthetic own AHU fixed parent and one-member ordered zone cohorts; no field installation claim",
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
        variant = family["variants"][
            kind if kind in ("healthy", "boundary") else "fault"
        ]
        values = {
            "equipment_id": "AHU-A",
            "proof": 1,
            "supply": S["°F:68"]["canonicalValue"],
            "pressure": S["inH2O:1"]["canonicalValue"],
            "dampers": variant["dampers"],
            "reheat": variant["reheat"],
        }
        blocks = [block("0", "60000000", 32, values)]
        observations = [obs(15, WARM), obs(17, NORMAL)]
        input_count = 32
        old = bounds("900000000", "1800000000", 16, "900000000")
        closure = "1860000000"
        aborted = []
        clock_basis = "KnownON complete parents seed startup at0. Fifteen rows0..840s are warmup;900s is accepted first. The OLD bank900..1800s has16 rows/span900s, count>=10. Row1860 first checks the old bank, emits, clears it, then appends current1860 as a new one-sample pending bank. EOF does not complete that pending bank."
        if kind == "missing":
            bad_values = deepcopy(values)
            bad_values["supply"] = None
            blocks = [
                block("0", "60000000", 1, bad_values),
                block("60000000", "60000000", 32, values),
            ]
            bad = deepcopy(NORMAL)
            bad.update(
                parentEligibility="unknown",
                collectionEligibility="unknown",
                reason="missing_evidence",
                unavailableCohortIds=["supply"],
            )
            observations = [obs(1, bad), obs(15, WARM), obs(17, NORMAL)]
            input_count = 33
            old = bounds("960000000", "1860000000", 16, "900000000")
            closure = "1920000000"
            clock_basis = "Missing first SAT invalidates the full parent at0: no startup seed/bank. First complete row60 seeds900s startup;60..900 are15 warmup rows. OLD16-row bank960..1860 spans900s. Original1920s row emits that bank then starts one-sample pending1920. No aborted bank is invented before first acceptance."
        if kind == "gap":
            blocks = [
                block("0", "60000000", 26, values),
                block("1860000000", "60000000", 32, values),
            ]
            gap = deepcopy(WARM)
            gap["reason"] = "data_gap"
            observations = [
                obs(15, WARM),
                obs(11, NORMAL),
                obs(1, gap),
                obs(14, WARM),
                obs(17, NORMAL),
            ]
            input_count = 58
            old = bounds("2760000000", "3660000000", 16, "900000000")
            closure = "3720000000"
            aborted = [
                {
                    "collectorId": family["collectorId"],
                    "bounds": bounds("900000000", "1500000000", 11, "600000000"),
                    "interruptedAtMicros": "1860000000",
                    "reason": "data_gap",
                }
            ]
            clock_basis = "At1500s the accepted OLD bank900..1500 has11 samples/span600, still not ready. Next original row1860 follows360s>300: abort that nonempty bank and reset startup. Seed1860 gives900s warmup through2700. New accepted bank2760..3660 has16 rows/span900;3720 emits, clears and appends pending3720. No held/synthetic row bridges the gap."
        if kind == "irregular":
            blocks = [
                block("0", "60000000", 16, values),
                block("930000000", "60000000", 1, values),
                block("960000000", "60000000", 16, values),
            ]
            observations = [obs(15, WARM), obs(18, NORMAL)]
            input_count = 33
            old = bounds("900000000", "1800000000", 17, "900000000")
            clock_basis = "Startup remains0..900. An actual930s row adds one observed sample: OLD bank900..1800 has17 rows, span900s. Row1860 emits and becomes pending. No duration weighting/interpolated point. Identical source values preserve their exact mean; sorted halves use ceil17/2=9 upper and floor17/2=8 lower without overlap."
        if kind == "boundary" and cond == "aircx.air.high-sat":
            low = deepcopy(values)
            low["dampers"] = 0
            blocks = [
                block("0", "225000000", 4, values),
                block("900000000", "45000000", 12, values),
                block("1440000000", "45000000", 7, low),
                block("1800000000", "45000000", 1, low),
                block("1845000000", "45000000", 1, values),
            ]
            input_count = 25
            old = bounds("900000000", "1800000000", 20, "900000000")
            closure = "1845000000"
            observations = [obs(4, WARM), obs(21, NORMAL)]
            clock_basis = "Warmup observed0/225/450/675;900 starts accepted bank. Twelve high ratios at900..1395, seven low at1440..1710 and one low at1800 form20 OLD rows spanning900s. Row1845 emits, then becomes pending. All gaps<=225s. This explicitly declared irregular boundary achieves exact60% without fabricating a16-row denominator."
        completed = [
            {
                "collectorId": family["collectorId"],
                "kind": "window",
                "bounds": old,
                "emittedAtMicros": closure,
                "status": variant["status"],
                "reason": None,
                "calendar": None,
                "metrics": deepcopy(variant["metrics"]),
                "components": deepcopy(variant["components"]),
                "companions": [
                    {
                        "id": family["companionId"],
                        "state": "not_assessed",
                        "reason": "target_unavailable",
                        "metrics": {},
                    }
                ],
                "hourlyObservations": [],
            }
        ]
        pending = [
            {
                "collectorId": family["collectorId"],
                "kind": "window",
                "bounds": bounds(closure, closure, 1, "0"),
                "reason": "window_pending",
                "calendar": None,
                "qualityIssues": [],
            }
        ]
        if kind == "gate-off":
            values["proof"] = 0
            blocks = [block("0", "60000000", 32, values)]
            off = deepcopy(NORMAL)
            off.update(
                proof="off", collectionEligibility="excluded", reason="proof_off"
            )
            observations = [obs(32, off)]
            completed = []
            pending = []
            clock_basis = "All32 fan proofs are knownOFF. Air still has complete SAT/pressure/zone parent means; parentEligibility is eligible for its daily path, while this selected ordinary collector is excluded/proof_off. No startup, bank, completed verdict, pending sample or held duration is fabricated. Other unselected daily verdicts are not emitted."
        basis = (
            clock_basis
            + " "
            + (
                "No leaf arithmetic is attempted."
                if kind == "gate-off"
                else variant["basis"]
            )
            + " Missing optional target makes only its named tracking companion unassessed, not a leaf gate."
        )
        case: dict[str, Any] = {
            "id": family["prefix"] + "-" + kind,
            "conditionId": cond,
            "kind": kind,
            "title": family["prefix"] + " " + kind + " full-parent OLD-window case",
            "binding": deepcopy(binding),
            "parameters": {},
            "input": {"columns": sorted(values), "blocks": blocks},
            "basis": {
                "kind": "hand-derived",
                "derivation": basis,
                "canonicalWireWitnessIds": ["°F:68", "inH2O:1"],
                "sourceLocators": [
                    "PNNL-27338 "
                    + CONDITIONS[cond]["source"]["section"]
                    + " Figure"
                    + CONDITIONS[cond]["source"]["figure"],
                    "ea926 operational AIR OLD bank/full-parent/concurrent startup rules",
                ],
            },
            "expectedPath": "expected.json",
        }
        expected = {
            "encoding": "rle-observations",
            "envelope": {
                "profileId": "oba-aircx-pnnl27338-corrected-v1",
                "conditionId": cond,
                "groupId": "airside",
                "equipmentId": "AHU-A",
                "inputCount": input_count,
                "completedRecords": completed,
                "observationEligibility": [],
                "pendingState": pending,
                "abortedBanks": aborted,
                "parameterEvidence": resolve_parameters(CONDITIONS[cond], binding, {})[
                    "evidence"
                ],
            },
            "observationBlocks": observations,
        }
        dest = B / "cases" / case["id"]
        dest.mkdir()
        for name, value in [("case.json", case), ("expected.json", expected)]:
            (dest / name).write_text(
                json.dumps(value, ensure_ascii=False, indent=2) + "\n"
            )
