"""Serialize two independently hand-derived source conjunction families.

No diagnostic expression is evaluated. All comparison states and metrics below
are explicit literal hand declarations. Existing clock-case structures are reused
as literal transport patterns, not calculated by a bank/state implementation.
"""

from pathlib import Path
from copy import deepcopy
import sys
import json
import importlib.util
from typing import TypedDict

B = Path("/tmp/oba-aircx-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
sys.path.insert(0, str(B.parent / "aircx-condition-cases/tests"))
sys.path.insert(0, str(B.parent / "aircx-condition-cases/tools"))
spec = importlib.util.spec_from_file_location(
    "static_binding_fixture",
    B.parent / "aircx-condition-cases/tests/test_aircx_semantics.py",
)
assert spec is not None and spec.loader is not None
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
fixture = module.fixture
from aircx_static import CONDITIONS  # noqa: E402
from aircx_parameters import resolve_parameters  # noqa: E402

S = {}
for p in B.glob("scalar-*.json"):
    for w in json.loads(p.read_text()).get("witnesses", []):
        S[w["id"]] = w


# Independent scalar basis:25/35/45/50 are exact integers; their25-row sums
# 625/875/1125/1250 are exact; division25 recovers the same command exactly.
# Temperature means of25 exact150/70 are3750/1750 divided25, respectively.
class Family(TypedDict):
    condition: str
    prefix: str
    first: str
    second: str
    metric: str
    companion: str
    collector: str
    commands: dict[str, int]
    temps: dict[str, int]
    firstStates: dict[str, str]
    secondStates: dict[str, str]
    metrics: dict[str, dict[str, object]]
    clauses: dict[str, str]


def val(n, h, u) -> dict[str, object]:
    return {"state": "available", "value": n, "wireHex": h, "unit": u}


NOT_F: dict[str, object] = {
    "state": "not_evaluated",
    "reason": "short_circuit",
    "unit": "°F",
}
families: list[Family] = [
    {
        "condition": "aircx.hw.high-supply-water-temperature",
        "prefix": "hw-high-supply",
        "first": "pumpBelow",
        "second": "supplyAbove",
        "metric": "meanSupplyWaterTemperature",
        "companion": "supplyWaterTemperatureTracking",
        "collector": "hw.temperature",
        "commands": {"fault": 25, "healthy": 50, "boundary": 25},
        "temps": {"fault": 150, "healthy": 150, "boundary": 130},
        "firstStates": {
            "fault": "known_true",
            "healthy": "known_false",
            "boundary": "known_true",
        },
        "secondStates": {
            "fault": "known_true",
            "healthy": "not_evaluated",
            "boundary": "known_false",
        },
        "metrics": {
            "fault": val(150, "0x1.2c00000000000p+7", "°F"),
            "healthy": NOT_F,
            "boundary": val(130, "0x1.0400000000000p+7", "°F"),
        },
        "clauses": {
            "fault": "25<35 then150>130: both strict clauses true.",
            "healthy": "50<35 false; do not attempt second temporal temperature mean/comparison.",
            "boundary": "25<35 true then130>130 false at equality.",
        },
    },
    {
        "condition": "aircx.hw.high-loop-pressure",
        "prefix": "hw-high-pressure",
        "first": "pumpAbove",
        "second": "outdoorAbove",
        "metric": "meanOutdoorTemperature",
        "companion": "loopPressureTracking",
        "collector": "hw.pressure",
        "commands": {"fault": 50, "healthy": 25, "boundary": 45},
        "temps": {"fault": 70, "healthy": 70, "boundary": 70},
        "firstStates": {
            "fault": "known_true",
            "healthy": "known_false",
            "boundary": "known_false",
        },
        "secondStates": {
            "fault": "known_true",
            "healthy": "not_evaluated",
            "boundary": "not_evaluated",
        },
        "metrics": {
            "fault": val(70, "0x1.1800000000000p+6", "°F"),
            "healthy": NOT_F,
            "boundary": NOT_F,
        },
        "clauses": {
            "fault": "50>45 then70>60: both strict clauses true.",
            "healthy": "25>45 false; do not attempt second temporal outdoor mean/comparison.",
            "boundary": "45>45 false at equality; second comparison is skipped.",
        },
    },
]
patterns = {
    "fault": "hw-low-delta-default-fault",
    "healthy": "hw-low-delta-default-healthy",
    "boundary": "hw-low-delta-default-boundary",
    "missing": "hw-low-delta-first-return-hole",
    "gap": "hw-low-delta-gap-reseed",
    "irregular": "hw-low-delta-irregular-count",
    "gate-off": "hw-low-delta-proof-off",
}
command_hex = {
    25: "0x1.9000000000000p+4",
    45: "0x1.6800000000000p+5",
    50: "0x1.9000000000000p+5",
}
for f in families:
    binding, _ = fixture(f["condition"])
    binding.update(
        reportingTimezone="UTC",
        intendedSamplePeriodSeconds=300,
        scopeProvenance="Synthetic explicit full ordered HW loop cohort; no field installation claim",
    )
    for kind, seed in patterns.items():
        folder = B / "cases" / seed
        c = deepcopy(json.loads((folder / "case.json").read_text()))
        x = deepcopy(json.loads((folder / "expected.json").read_text()))
        c.update(
            id=f["prefix"] + "-" + kind,
            conditionId=f["condition"],
            binding=deepcopy(binding),
            title=f["prefix"] + " " + kind + " full-parent literal case",
        )
        variant = kind if kind in ("healthy", "boundary") else "fault"
        command = f["commands"][variant]
        temp = f["temps"][variant]
        c["input"]["columns"] = sorted(
            ["equipment_id", "pressure", "proof", "pumps", "return", "supply"]
            + (["outdoor"] if f["collector"] == "hw.pressure" else [])
        )
        for block in c["input"]["blocks"]:
            v = block["values"]
            v["pumps"] = None if kind == "gate-off" else command
            v["supply"] = (
                None
                if kind == "gate-off"
                else S[f"°F:{temp if f['collector'] == 'hw.temperature' else 150}"][
                    "canonicalValue"
                ]
            )
            if v["return"] is not None:
                v["return"] = S["°F:130"]["canonicalValue"]
            if f["collector"] == "hw.pressure":
                v["outdoor"] = (
                    None if kind == "gate-off" else S[f"°F:{temp}"]["canonicalValue"]
                )
        c["basis"]["canonicalWireWitnessIds"] = ["psi:10", "°F:150", "°F:130"] + (
            ["°F:70"] if f["collector"] == "hw.pressure" else []
        )
        c["basis"]["sourceLocators"] = [
            f"PNNL-27338 {CONDITIONS[f['condition']]['source']['section']} Figure{CONDITIONS[f['condition']]['source']['figure']}",
            "ea926 operational HW append-current/short-circuit/full-parent contract",
        ]
        clock_note = {
            "fault": "Default25 rows0..7200s close at7200, count25/span7200s.",
            "healthy": "Default25 rows0..7200s close at7200, count25/span7200s.",
            "boundary": "Default25 rows0..7200s close at7200, count25/span7200s.",
            "missing": "First missing return invalidates global parent without a bank. Remaining24 rows300..7200s span6900s and remain pending.",
            "gap": "Twelve rows0..3300s abort at3900 after600s link. New25 rows3900..11100s close a7200s bank.",
            "irregular": "The extra3150s row makes26 actual observations0..7200s; no interpolation or duration weighting. All identical commands/temperatures retain their exact means.",
            "gate-off": "All25 statuses OFF, unused globals including outdoor (where present) are null; OFF excludes before reading/converting them. No missing evidence or arithmetic is invented.",
        }[kind]
        c["basis"]["derivation"] = (
            clock_note
            + " "
            + (
                "No leaf calculation occurs."
                if kind in ("missing", "gate-off")
                else f["clauses"][variant]
            )
            + " All nonmissing admitted global values are within their published HW envelopes. Optional target absence never gates the leaf; tracking alone is unassessed."
        )
        env = x["envelope"]
        env["conditionId"] = f["condition"]
        env["parameterEvidence"] = resolve_parameters(
            CONDITIONS[f["condition"]], binding, {}
        )["evidence"]
        for p in env["pendingState"] + env["abortedBanks"]:
            p["collectorId"] = f["collector"]
        for r in env["completedRecords"]:
            r["collectorId"] = f["collector"]
            r["metrics"] = {
                "meanPumpCommand": val(command, command_hex[command], "%"),
                f["metric"]: deepcopy(f["metrics"][variant]),
            }
            r["components"] = [
                {"id": f["first"], "state": f["firstStates"][variant], "reason": None},
                {
                    "id": f["second"],
                    "state": f["secondStates"][variant],
                    "reason": "short_circuit"
                    if f["secondStates"][variant] == "not_evaluated"
                    else None,
                },
            ]
            r["companions"] = [
                {
                    "id": f["companion"],
                    "state": "not_assessed",
                    "reason": "target_unavailable",
                    "metrics": {},
                }
            ]
        d = B / "cases" / c["id"]
        d.mkdir()
        for name, obj in [("case.json", c), ("expected.json", x)]:
            (d / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")
