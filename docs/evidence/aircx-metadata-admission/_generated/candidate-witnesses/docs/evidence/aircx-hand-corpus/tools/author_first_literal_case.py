from pathlib import Path
import json
import importlib.util
import sys

ROOT = Path("/tmp/oba-aircx-hand-corpus-20261214")
BASE = ROOT / "docs/evidence/aircx-hand-corpus"
DEST = BASE / "cases/hw-low-delta-default-fault"
sys.path.insert(0, str(ROOT / "docs/evidence/aircx-condition-cases/tests"))
spec = importlib.util.spec_from_file_location(
    "static_binding_fixture",
    ROOT / "docs/evidence/aircx-condition-cases/tests/test_aircx_semantics.py",
)
assert spec is not None and spec.loader is not None
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
fixture = module.fixture

sys.path.insert(0, str(ROOT / "docs/evidence/aircx-condition-cases/tools"))
from aircx_parameters import resolve_parameters  # noqa: E402
from aircx_static import CONDITIONS  # noqa: E402

binding, _ = fixture("aircx.hw.low-water-delta-t")
binding["reportingTimezone"] = "UTC"
binding["intendedSamplePeriodSeconds"] = 300
binding["scopeProvenance"] = (
    "Synthetic fixed ordered HW loop cohort; no field installation claim"
)
scalars = {}
for p in BASE.glob("scalar-*.json"):
    for w in json.loads(p.read_text()).get("witnesses", []):
        scalars[w["id"]] = w
# Only static scalar codec evidence is copied here. Window truth and bounds below
# are independent literal hand values, never computed by a condition evaluator.
values = {
    "equipment_id": "AHU-A",
    "pressure": scalars["psi:10"]["canonicalValue"],
    "proof": 1,
    "pumps": 50,
    "supply": scalars["°F:150"]["canonicalValue"],
    "return": scalars["°F:145"]["canonicalValue"],
}
case = {
    "id": "hw-low-delta-default-fault",
    "conditionId": "aircx.hw.low-water-delta-t",
    "kind": "fault",
    "title": "Default 120-minute append-current HW window; paired delta 5°F",
    "binding": binding,
    "parameters": {},
    "input": {
        "columns": ["equipment_id", "pressure", "proof", "pumps", "return", "supply"],
        "blocks": [
            {
                "startMicroseconds": "0",
                "stepMicroseconds": "300000000",
                "repeat": 25,
                "values": values,
            }
        ],
    },
    "basis": {
        "kind": "hand-derived",
        "derivation": "The scalar witnesses deliver exact 150°F and145°F from admitted canonical°C. Each paired difference is5°F exactly. The chronological sum of25 copies5 is125 exactly and125/25=5. Deficit20-5=15>10 is true. The inclusive120-minute append-current parent has25 observations at0,300,...,7200s; no link exceeds300. Closure is7200s, span7200s, count25>=20. Parent pressure10psi, supply150°F and return145°F are inside their published envelopes. Proof1 on every row. The bank clears after the completed current row; no ordinary pending bank or aborted bank remains. Optional target absent makes only the tracking companion unassessed.",
        "canonicalWireWitnessIds": ["psi:10", "°F:150", "°F:145"],
        "sourceLocators": [
            "PNNL-27338 §4.6.1–4.6.2 Figure4.13",
            "operational ea926 contract.md HW APPEND current; lowDelta no pump/load gate",
        ],
    },
    "expectedPath": "expected.json",
}


def available(value, wirehex, unit):
    return {"state": "available", "value": value, "wireHex": wirehex, "unit": unit}


expected = {
    "encoding": "rle-observations",
    "envelope": {
        "profileId": "oba-aircx-pnnl27338-corrected-v1",
        "conditionId": "aircx.hw.low-water-delta-t",
        "groupId": "hot-water",
        "equipmentId": "AHU-A",
        "inputCount": 25,
        "completedRecords": [
            {
                "collectorId": "hw.temperature",
                "kind": "window",
                "bounds": {
                    "firstSampleMicros": "0",
                    "lastSampleMicros": "7200000000",
                    "sampleCount": 25,
                    "spanMicroseconds": "7200000000",
                },
                "emittedAtMicros": "7200000000",
                "status": "fault",
                "reason": None,
                "calendar": None,
                "metrics": {
                    "meanPairedWaterDelta": available(
                        5, "0x1.4000000000000p+2", "°F difference"
                    ),
                    "deltaDeficit": available(
                        15, "0x1.e000000000000p+3", "°F difference"
                    ),
                },
                "components": [
                    {"id": "deltaDeficitAbove", "state": "known_true", "reason": None}
                ],
                "companions": [
                    {
                        "id": "supplyWaterTemperatureTracking",
                        "state": "not_assessed",
                        "reason": "target_unavailable",
                        "metrics": {},
                    }
                ],
                "hourlyObservations": [],
            }
        ],
        "observationEligibility": [],
        "pendingState": [],
        "abortedBanks": [],
        "parameterEvidence": resolve_parameters(
            CONDITIONS[case["conditionId"]], binding, {}
        )["evidence"],
    },
    "observationBlocks": [
        {
            "repeat": 25,
            "value": {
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
            },
        }
    ],
}
for name, obj in [("case.json", case), ("expected.json", expected)]:
    (DEST / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")
