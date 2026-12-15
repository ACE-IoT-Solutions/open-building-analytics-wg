"""Serialize predeclared dyadic-ratio hand cases, never run a fault evaluator."""

from copy import deepcopy
import json
from pathlib import Path
from typing import Any

ROOT = Path(
    "/tmp/oba-aircx-reviewed-hand-corpus-20261214/docs/evidence/aircx-hand-corpus"
)
plan = json.loads((ROOT / "econ-ratio-hand-plan.json").read_text())
coordinates = {}
for p in [
    *ROOT.glob("scalar-temperature-*.json"),
    ROOT.parent / "aircx-econ-scalar-overlay/witnesses.json",
    ROOT.parent / "aircx-additional-scalar-overlay/witnesses.json",
]:
    for w in json.loads(p.read_text())["witnesses"]:
        coordinates[w["nominalWire"]] = w["canonicalValue"]
# Literal RLE clock layouts, not a duration/count state calculator.
layouts = {
    "econ-open80-q60-equality": [
        ("0", "90000000", 32, "a"),
        ("2880000000", "90000000", 7, "b"),
        ("3600000000", "90000000", 1, "b"),
    ],
    "econ-excess-q40-d30-boundary": [
        ("0", "90000000", 32, "a"),
        ("2880000000", "90000000", 7, "b"),
        ("3600000000", "90000000", 1, "b"),
    ],
    "econ-open80-q59-fault": [
        ("0", "90000000", 21, "a"),
        ("1875000000", "75000000", 15, "a"),
        ("3000000000", "75000000", 9, "b"),
    ],
    "econ-excess-q41-d31-fault": [
        ("0", "90000000", 21, "a"),
        ("1875000000", "75000000", 15, "a"),
        ("3000000000", "75000000", 9, "b"),
    ],
    "econ-insufficient-q4-fault": [
        ("0", "90000000", 21, "a"),
        ("1875000000", "75000000", 17, "a"),
        ("3150000000", "75000000", 7, "b"),
    ],
}
verdicts = {
    "econ-open80-q60-equality": ("pass", ["known_false", "known_true", "known_false"]),
    "econ-open80-q59-fault": ("fault", ["known_false", "known_true", "known_true"]),
    "econ-excess-q40-d30-boundary": (
        "pass",
        ["known_true", "known_false", "known_false"],
    ),
    "econ-excess-q41-d31-fault": ("fault", ["known_true", "known_true", "known_true"]),
    "econ-insufficient-q4-fault": ("fault", ["known_true", "known_true"]),
}
for c in plan["cases"]:
    source = ROOT / "cases" / c["template"]
    case: dict[str, Any] = json.loads((source / "case.json").read_text())
    expected: dict[str, Any] = json.loads((source / "expected.json").read_text())
    case.update(id=c["id"], kind="boundary", title=c["id"])
    base = case["input"]["blocks"][0]["values"]
    blocks = []
    for start, step, count, regime in layouts[c["id"]]:
        values = deepcopy(base)
        values.update(
            {
                key: coordinates[v]
                for key, v in zip(
                    ["outdoor", "return", "mixed"], c[regime], strict=True
                )
            }
        )
        values["damper"] = c["damper"]
        blocks.append(
            {
                "startMicroseconds": start,
                "stepMicroseconds": step,
                "repeat": count,
                "values": values,
            }
        )
    case["input"]["blocks"] = blocks
    case["basis"]["derivation"] = (
        plan["sharedChronology"]
        + " "
        + c["sumRatios"]
        + ". "
        + c["arithmetic"]
        + " "
        + plan["representationBasis"]
    )
    case["basis"]["canonicalWireWitnessIds"] = [
        f"°F:{v}" for v in sorted(set(c["a"] + c["b"]))
    ]
    env = expected["envelope"]
    record = env["completedRecords"][0]
    record["bounds"]["sampleCount"] = c["n"]
    record["status"], states = verdicts[c["id"]]
    for component, state in zip(record["components"], states, strict=True):
        component["state"] = state
    # Literal metrics come directly from the predeclared arithmetic, not measurements.
    record["metrics"]["meanThermalOutdoorFraction"].update(
        value=c["q"], wireHex=float(c["q"]).hex()
    )
    if "meanDamper" in record["metrics"]:
        record["metrics"]["meanDamper"].update(
            value=c["damper"], wireHex=float(c["damper"]).hex()
        )
    if c["id"] == "econ-excess-q40-d30-boundary":
        record["metrics"]["fractionExcess"].update(
            value=30, wireHex="0x1.e000000000000p+4"
        )
    if c["id"] == "econ-excess-q41-d31-fault":
        record["metrics"]["fractionExcess"].update(
            value=31, wireHex="0x1.f000000000000p+4"
        )
    if c["id"] == "econ-insufficient-q4-fault":
        record["metrics"]["fractionShortfall"].update(
            value=6, wireHex="0x1.8000000000000p+2"
        )
    if c["n"] == 20:
        env["inputCount"] = 40
        env["pendingState"][0]["bounds"].update(
            firstSampleMicros="1890000000",
            lastSampleMicros="3600000000",
            sampleCount=19,
            spanMicroseconds="1710000000",
        )
    else:
        env["inputCount"] = 45
        env["pendingState"][0]["bounds"].update(
            firstSampleMicros="1875000000",
            lastSampleMicros="3600000000",
            sampleCount=24,
            spanMicroseconds="1725000000",
        )
    expected["observationBlocks"][1]["repeat"] = c["n"]
    out = ROOT / "cases" / c["id"]
    out.mkdir()
    for name, value in [("case.json", case), ("expected.json", expected)]:
        (out / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
