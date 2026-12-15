"""Serialize predeclared atomic/cohort hand outcomes; no detector evaluation."""

from copy import deepcopy
import json
from pathlib import Path
from typing import Any

ROOT = Path(
    "/tmp/oba-aircx-reviewed-hand-corpus-20261214/docs/evidence/aircx-hand-corpus"
)
PLAN = json.loads((ROOT / "atomic-boundary-hand-plan.json").read_text())["cases"]


def available(value: float, unit: str) -> dict[str, Any]:
    return {
        "state": "available",
        "value": value,
        "wireHex": float(value).hex(),
        "unit": unit,
    }


def skipped(unit: str) -> dict[str, Any]:
    return {"state": "not_evaluated", "reason": "short_circuit", "unit": unit}


def project(
    identifier: str,
    template: str,
    changes: dict[str, Any],
    metrics: dict[str, Any],
    states: list[str],
    status: str,
    cohorts: dict[str, list[int]] | None = None,
) -> None:
    source = ROOT / "cases" / template
    case: dict[str, Any] = json.loads((source / "case.json").read_text())
    expected: dict[str, Any] = json.loads((source / "expected.json").read_text())
    case.update(id=identifier, kind="boundary", title=identifier)
    case["basis"]["derivation"] = (
        next(p["arithmetic"] for p in PLAN if p["id"] == identifier)
        + " All original full-parent evidence, timestamps, window ordering and pending state are retained from the declared template; no evaluator supplied this expected result."
    )
    for block in case["input"]["blocks"]:
        block["values"].update(changes)
    for role, values in (cohorts or {}).items():
        cohort = case["binding"]["cohorts"][role]
        original = deepcopy(cohort["members"][0])
        old = original["column"]
        cohort["members"] = [
            dict(
                original,
                memberId=original["memberId"] + "." + str(i),
                column=old + "_" + str(i),
            )
            for i in range(len(values))
        ]
        case["input"]["columns"].remove(old)
        case["input"]["columns"].extend(m["column"] for m in cohort["members"])
        for block in case["input"]["blocks"]:
            del block["values"][old]
            block["values"].update(
                {old + "_" + str(i): v for i, v in enumerate(values)}
            )
    record = expected["envelope"]["completedRecords"][0]
    record.update(status=status, metrics=metrics)
    for component, state in zip(record["components"], states, strict=True):
        component.update(
            state=state, reason="short_circuit" if state == "not_evaluated" else None
        )
    out = ROOT / "cases" / identifier
    out.mkdir()
    for name, value in [("case.json", case), ("expected.json", expected)]:
        (out / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


project(
    "air-low-sat-positive60",
    "air-low-sat-fault",
    {"reheat": 60},
    {
        "reheatFractionPercent": available(100, "%"),
        "meanReheatCommand": available(60, "%"),
    },
    ["known_true", "known_true"],
    "fault",
)
project(
    "air-low-sat-fraction25",
    "air-low-sat-fault",
    {},
    {"reheatFractionPercent": available(25, "%"), "meanReheatCommand": skipped("%")},
    ["known_false", "not_evaluated"],
    "pass",
    {"zoneReheat": [100, 10, 10, 10]},
)
project(
    "air-high-sat-reheat25",
    "air-high-sat-fault",
    {},
    {
        "highDamperFractionPercent": available(100, "%"),
        "reheatFractionPercent": available(25, "%"),
    },
    ["known_true", "known_false"],
    "pass",
    {"zoneReheat": [100, 0, 0, 0]},
)
project(
    "air-pressure-temporal-not-zone-halves",
    "air-low-pressure-fault",
    {},
    {"upperHalfMeanDamper": available(65, "%"), "lowerHalfMeanDamper": skipped("%")},
    ["known_false", "not_evaluated"],
    "pass",
    {"zoneDampers": [100, 30]},
)
project(
    "hw-high-pressure-outdoor60",
    "hw-high-pressure-fault",
    {"outdoor": 15.555555555555555},
    {
        "meanPumpCommand": available(50, "%"),
        "meanOutdoorTemperature": available(60, "°F"),
    },
    ["known_true", "known_false"],
    "pass",
)
project(
    "hw-high-supply-pump35",
    "hw-high-supply-fault",
    {"pumps": 35},
    {
        "meanPumpCommand": available(35, "%"),
        "meanSupplyWaterTemperature": skipped("°F"),
    },
    ["known_false", "not_evaluated"],
    "pass",
)
project(
    "hw-high-supply-all-pump-members",
    "hw-high-supply-fault",
    {},
    {
        "meanPumpCommand": available(30, "%"),
        "meanSupplyWaterTemperature": available(150, "°F"),
    },
    ["known_true", "known_true"],
    "fault",
    {"pumpCommands": [0, 60]},
)
project(
    "hw-high-pressure-all-pump-members",
    "hw-high-pressure-fault",
    {},
    {"meanPumpCommand": available(30, "%"), "meanOutdoorTemperature": skipped("°F")},
    ["known_false", "not_evaluated"],
    "pass",
    {"pumpCommands": [0, 60]},
)
project(
    "hw-signed-negative-delta",
    "hw-low-delta-default-fault",
    {"supply": 54.44444444444444, "return": 65.55555555555556},
    {
        "meanPairedWaterDelta": available(-20, "°F difference"),
        "deltaDeficit": available(40, "°F difference"),
    },
    ["known_true"],
    "fault",
)
project(
    "hw-zero-pump-no-added-load-gate",
    "hw-low-delta-default-fault",
    {"pumps": 0},
    {
        "meanPairedWaterDelta": available(5, "°F difference"),
        "deltaDeficit": available(15, "°F difference"),
    },
    ["known_true"],
    "fault",
)
