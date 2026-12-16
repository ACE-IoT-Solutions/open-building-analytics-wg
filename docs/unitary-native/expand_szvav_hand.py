"""Mechanical expansion of explicit hand assertions; no detector expression evaluator."""

import copy
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "szvav-hand-cases"
POLICY = "oba-g36-fcu-sz-60s-v1"
TRANSPORT = "oba-unitary-szvav-json-v1"
# rule,state,healthy,fault,boundary,parameter overrides; arithmetic in companion document.
LITERALS = [
    (2, 1, {"M": 20, "R": 20, "O": 10}, {"M": 0, "R": 20, "O": 10}, {"M": 6, "R": 20, "O": 10}, {}),
    (
        3,
        1,
        {"M": 20, "R": 20, "O": 10},
        {"M": 30, "R": 20, "O": 10},
        {"M": 24, "R": 20, "O": 10},
        {},
    ),
    (5, 1, {"M": 20, "S": 20}, {"M": 20, "S": 15}, {"M": 20, "S": 16.5}, {}),
    (
        6,
        1,
        {"M": 18, "R": 20, "O": 12},
        {"M": 12, "R": 20, "O": 12},
        {"M": 16, "R": 20, "O": 12},
        {},
    ),
    (7, 1, {"S": 20, "SP": 20}, {"S": 18, "SP": 20}, {"S": 19, "SP": 20}, {}),
    (8, 2, {"S": 20.5, "M": 20}, {"S": 26.5, "M": 20}, {"S": 25.5, "M": 20}, {"eS": 3, "eM": 4}),
    (9, 2, {"O": 20, "SP": 20}, {"O": 23, "SP": 20}, {"O": 21.5, "SP": 20}, {}),
    (10, 3, {"M": 12, "O": 12}, {"M": 18, "O": 12}, {"M": 17, "O": 12}, {"eM": 3, "eO": 4}),
    (11, 3, {"O": 20, "SP": 20}, {"O": 16, "SP": 20}, {"O": 17.5, "SP": 20}, {}),
    (12, 2, {"S": 20, "M": 20}, {"S": 25, "M": 20}, {"S": 24.5, "M": 20}, {}),
    (13, 3, {"S": 20, "CSP": 20}, {"S": 22, "CSP": 20}, {"S": 21, "CSP": 20}, {}),
    (
        14,
        2,
        {"CE": 20, "CL": 20},
        {"CE": 25, "CL": 20},
        {"CE": 24.5, "CL": 20},
        {"eCE": 3, "eCL": 4},
    ),
    (
        15,
        2,
        {"HE": 20, "HL": 20},
        {"HE": 20, "HL": 26},
        {"HE": 20, "HL": 25.5},
        {"eHE": 3, "eHL": 4},
    ),
]
# Explicit assertions for each shared timing geometry. Values are authored, not evaluated.
ASSERTIONS = {
    "healthy": ([0, 60], [False, False], [False, False], [60, 0], 60, 60, 0, "pass", None),
    "fault": ([0, 60], [True, True], [True, True], [60, 0], 60, 60, 60, "fault", None),
    "missing": (
        [0, 60],
        [None, None],
        [None, None],
        [60, 0],
        60,
        0,
        0,
        "not_assessed",
        "missing_required_input",
    ),
    "gap": ([0, 60, 180, 240], [True] * 4, [False] * 4, [60, 0, 60, 0], 120, 120, 0, "pass", None),
    "gate_off": (
        [0, 60],
        [None, None],
        [None, None],
        [60, 0],
        0,
        0,
        0,
        "not_applicable",
        "equipment_off",
    ),
    "irregular": ([0, 120, 180], [True] * 3, [True] * 3, [0, 60, 0], 60, 60, 60, "fault", None),
}


def binding(rule, eo):
    b: dict[str, Any] = {
        "family": "szvav",
        "hardwareId": "hand-sz",
        "heatingInstalled": True,
        "coolingInstalled": True,
        "MATInstalled": True,
        "proof": {"column": "proof", "domain": [0, 1], "scope": "own equipment", "fallback": None},
        "coils": {
            "heating": {"installed": True, "commandColumn": "H"},
            "cooling": {"installed": True, "commandColumn": "C"},
        },
        "operatorSuppression": {
            "column": "suppress",
            "scope": "condition",
            "domain": [0, 1],
            "missing": "unknown",
        },
        "servedGroups": {
            "ids": ["zone"],
            "latestModeChangedColumn": "mode",
            "coverage": "all served groups",
        },
        "outdoorTopology": {
            "kind": "commonOA",
            "damperColumn": "D",
            "minimumEndpoint": {"column": "E", "unit": "%"},
        },
    }
    if eo is not None:
        b["outdoorTemperatureReference"] = {
            "scope": "local qualified reference",
            "nominalAllowanceK": eo,
            "commissionedFixtureOverride": "hand fixture declaration",
        }
    if rule == 6:
        b.update(
            method="thermalRatio",
            totalFlow={"source": "measured", "column": "total", "unit": "m³/s", "scope": "own"},
            activeMinimumDemand={"column": "demand", "unit": "m³/s", "scope": "own"},
        )
    if rule in (14, 15):
        b["referenceStations"] = {
            "enteringColumn": "CE" if rule == 14 else "HE",
            "leavingColumn": "CL" if rule == 14 else "HL",
            "path": "own cooling coil" if rule == 14 else "own heating coil",
            "physicalQualification": "own installed coil entering/leaving reference pair",
            "exactOntologyPortClaim": False,
            "includedFanRiseK": 0.5,
            "sensorErrors": "explicit 3K entering and 4K leaving fixture declarations",
        }
    return b


def write_case(rule, state, kind, values, params):
    bank_keys = [key for key in values if key not in ("SP", "CSP")]
    if kind == "boundary":
        truth = rule in (5, 12, 14, 15)
        assertion = (
            [0, 60],
            [truth, truth],
            [truth, truth],
            [60, 0],
            60,
            60,
            60 if truth else 0,
            "fault" if truth else "pass",
            None,
        )
    else:
        assertion = ASSERTIONS[kind]
    offsets, raw, confirmed, held, active, covered, fault, status, reason = assertion
    count = len(offsets)
    timestamps = [f"1970-01-01T00:{t // 60:02d}:00Z" for t in offsets]
    command = {1: (100, 0, 20), 2: (0, 0, 50), 3: (0, 100, 100)}[state]
    row: dict[str, Any] = dict(
        values, H=command[0], C=command[1], D=command[2], E=20, proof=1, suppress=0, mode=-3600
    )
    if rule == 6:
        row.update(total=4, demand=1)
        if kind == "boundary":
            row.update(total=10, demand=2)
    if kind == "missing":
        row[bank_keys[0]] = None
    if kind == "gate_off":
        row["proof"] = 0
    parameters = dict(params, alarmDelaySeconds=120 if kind == "gap" else 0, modeDelaySeconds=0)
    eo = params.get("eO", 1) if "O" in bank_keys else None
    request = {
        "transportId": TRANSPORT,
        "policyId": POLICY,
        "equipmentId": "hand-sz",
        "unitaryBinding": binding(rule, eo),
        "timestampsUtc": timestamps,
        "columns": {key: [val] * count for key, val in row.items()},
        "parameters": parameters,
        "measurementWindowsSeconds": {key: 0 for key in bank_keys},
    }
    means = {}
    for key in bank_keys:
        val = row[key]
        bank_reason = None
        if kind == "gate_off":
            val = None
            bank_reason = "proof_off"
        elif val is None:
            bank_reason = "current_missing"
        means[key] = [
            {"value": val, "ready": bank_reason is None, "reason": bank_reason} for _ in offsets
        ]
    state_obj = {"state": state, "reason": None}
    raw_reason = reason if kind in ("missing", "gate_off") else None
    segments = []
    for i, duration in enumerate(held):
        if not duration:
            continue
        segments.append(
            {
                "sourceRow": i,
                "startOffsetSeconds": 0,
                "endOffsetSeconds": duration,
                "event": "observation",
                "state": state_obj,
                "raw": raw[i],
                "unsuppressedConfirmed": confirmed[i],
                "confirmed": confirmed[i],
                "operatorSuppression": False,
                "reason": raw_reason,
                "activeSeconds": 0 if kind == "gate_off" else duration,
                "coveredSeconds": duration if raw[i] is not None else 0,
                "faultSeconds": duration if confirmed[i] is True else 0,
            }
        )
    expected = {
        "transportId": TRANSPORT,
        "policyId": POLICY,
        "ruleId": f"g36.szvav.fc{rule:02d}",
        "equipmentId": "hand-sz",
        "result": {
            "policyId": POLICY,
            "raw": raw,
            "unsuppressedConfirmed": confirmed,
            "confirmed": confirmed,
            "summary": {
                "status": status,
                "reason": reason,
                "activeSeconds": active,
                "coveredSeconds": covered,
                "faultSeconds": fault,
            },
        },
        "trace": {
            "timestampUtc": timestamps,
            "state": [state_obj] * count,
            "processedMeans": means,
            "transitionCount": [None] * count,
            "rawReason": [raw_reason] * count,
            "operatorSuppression": [False] * count,
            "heldSeconds": held,
            "segments": segments,
        },
    }
    case = OUT / f"fc{rule:02d}-{kind}"
    case.mkdir(parents=True, exist_ok=True)
    authority = {
        "kind": "hand-derived",
        "status": "draft-awaiting-independent-review",
        "arithmetic": "../../szvav-hand-arithmetic.md",
        "timing": {
            "offsetsSeconds": offsets,
            "heldSeconds": held,
            "derivation": "Only 60-second adjacent intervals hold; last row holds zero. Gap resets confirmation. Gap delay120 never matures within either60-second run.",
        },
        "assertedRaw": raw,
        "assertedConfirmed": confirmed,
        "scope": "native derived-state v1; educational reference screening, not commissioned controls",
    }
    for name, data in [("request", request), ("expected", expected), ("authority", authority)]:
        (case / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    for rule, state, healthy, fault, boundary, params in LITERALS:
        for kind in ("healthy", "fault", "boundary", "missing", "gap", "gate_off", "irregular"):
            values = healthy if kind == "healthy" else boundary if kind == "boundary" else fault
            write_case(rule, state, kind, copy.deepcopy(values), dict(params))
