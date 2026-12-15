"""Logical proof-only projection of independently authored literal full traces."""

from pathlib import Path
from copy import deepcopy
import json
import sys

B = Path("/tmp/oba-aircx-reviewed-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
sys.path.insert(0, str(B.parent / "aircx-condition-cases/tools"))
from aircx_parameters import resolve_parameters  # noqa: E402
from aircx_static import CONDITIONS  # noqa: E402

TEMPLATES = {
    "aircx.air.low-sat": ("air-low-sat-fault", "air-low-sat-missing"),
    "aircx.air.high-sat": ("air-high-sat-fault", "air-high-sat-missing"),
    "aircx.air.low-duct-pressure": (
        "air-low-pressure-fault",
        "air-low-pressure-missing",
    ),
    "aircx.air.high-duct-pressure": (
        "air-high-pressure-fault",
        "air-high-pressure-missing",
    ),
    "aircx.air.no-sat-target-reset": (
        "air-daily-supply-fault",
        "air-daily-supply-missing",
    ),
    "aircx.air.no-pressure-target-reset": (
        "air-daily-pressure-fault",
        "air-daily-pressure-missing",
    ),
    "aircx.air.unoccupied-fan-operation": (
        "air-daily-unoccupied-fault",
        "air-daily-unoccupied-missing",
    ),
    "aircx.hw.low-water-delta-t": (
        "hw-low-delta-default-fault",
        "hw-low-delta-first-return-hole",
    ),
    "aircx.hw.high-supply-water-temperature": (
        "hw-high-supply-fault",
        "hw-high-supply-missing",
    ),
    "aircx.hw.high-loop-pressure": (
        "hw-high-pressure-fault",
        "hw-high-pressure-missing",
    ),
    "aircx.hw.no-loop-pressure-target-reset": (
        "hw-daily-pressure-fault",
        "hw-daily-pressure-missing",
    ),
    "aircx.hw.no-supply-water-target-reset": (
        "hw-daily-supply-fault",
        "hw-daily-supply-missing",
    ),
    "aircx.econ.temperature-sensor-inconsistency": (
        "econ-sensor-mixing-fault",
        "econ-sensor-mixing-missing",
    ),
    "aircx.econ.insufficient-economizing": (
        "econ-insufficient-economizing-fault",
        "econ-insufficient-economizing-missing",
    ),
    "aircx.econ.unnecessary-economizing": (
        "econ-unnecessary-economizing-fault",
        "econ-unnecessary-economizing-missing",
    ),
    "aircx.econ.excess-outdoor-intake": (
        "econ-excess-intake-fault",
        "econ-excess-intake-missing",
    ),
    "aircx.econ.insufficient-outdoor-intake": (
        "econ-insufficient-intake-fault",
        "econ-insufficient-intake-missing",
    ),
}
TARGETS = {
    "aircx.air.no-sat-target-reset",
    "aircx.air.no-pressure-target-reset",
    "aircx.hw.no-loop-pressure-target-reset",
    "aircx.hw.no-supply-water-target-reset",
}


def pretty(obj, depth=0):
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


def load(name):
    p = B / "cases" / name
    return json.loads((p / "case.json").read_text()), json.loads(
        (p / "expected.json").read_text()
    )


def write(c, x):
    p = B / "cases" / c["id"]
    p.mkdir()
    for name, obj in [("case.json", c), ("expected.json", x)]:
        text = pretty(obj) + "\n"
        assert json.loads(text) == obj
        (p / name).write_text(text)


def first_input_separate(c):
    first = c["input"]["blocks"][0]
    if first["repeat"] > 1:
        tail = deepcopy(first)
        tail["repeat"] -= 1
        tail["startMicroseconds"] = str(
            int(first["startMicroseconds"]) + int(first["stepMicroseconds"])
        )
        first["repeat"] = 1
        c["input"]["blocks"].insert(1, tail)


def unknown_proof(x, cond):
    first = x["observationBlocks"][0]["value"]
    first.update(
        proof="unknown",
        parentEligibility="unknown",
        collectionEligibility="unknown",
        reason="proof_unknown",
        unavailableCohortIds=["proof"],
    )
    if CONDITIONS[cond]["resultKind"] == "local-date":
        first["dailyEligibility"] = "unknown"
    if cond in TARGETS:
        for r in x["envelope"]["completedRecords"]:
            r["metrics"]["parentEligibleCount"].update(
                value=287, wireHex="0x1.1f00000000000p+8"
            )


created = []
for cond, (fault, missing) in TEMPLATES.items():
    for polarity in ["known1", "known0"]:
        for masked in ["a", "b"]:
            c, x = load(fault if polarity == "known1" else missing)
            first_input_separate(c)
            if polarity == "known0":
                c["input"]["blocks"][0]["values"] = deepcopy(
                    c["input"]["blocks"][1]["values"]
                )
                unknown_proof(x, cond)
            proof = c["binding"]["proof"]["cohort"]
            old = proof["members"][0]
            column = old["column"]
            newcols = [column + "__a", column + "__b"]
            proof["members"] = [
                {
                    **old,
                    "memberId": old["memberId"] + "." + suffix,
                    "column": col,
                    "provenance": "Synthetic distinct status member of explicitANY proof cohort",
                }
                for suffix, col in zip(["a", "b"], newcols, strict=True)
            ]
            proof["scopeProvenance"] = (
                "Two fixed status members, logicalANY with unknown evidence; no fallback"
            )
            c["input"]["columns"].remove(column)
            c["input"]["columns"] += newcols
            c["input"]["columns"].sort()
            for i, block in enumerate(c["input"]["blocks"]):
                val = block["values"].pop(column)
                block["values"][newcols[0]] = val
                block["values"][newcols[1]] = val
                if i == 0:
                    block["values"][newcols[0]] = 1 if polarity == "known1" else 0
                    block["values"][newcols[1]] = 1 if polarity == "known1" else 0
                    block["values"][column + "__" + masked] = None
            c.update(
                id="proof-any-"
                + cond.removeprefix("aircx.").replace(".", "-")
                + "-"
                + polarity
                + "-unknown-"
                + masked,
                kind="fault" if polarity == "known1" else "missing",
                title="ProofANY " + polarity + " plus unknown member" + masked,
            )
            c["basis"]["derivation"] = (
                "First original row has two fixed status members, one"
                + (
                    "known1 and one unknown. ANY resolvesON despite the unavailable member; reuse the complete knownON hand fault trace unchanged."
                    if polarity == "known1"
                    else "known0 and one unknown. With no known1, ANY is UNKNOWN, neverOFF from dropping unknown. Restore original first sensor/target values so proof alone is unknown, then reuse the frozen first-unknown family trace; reasonproof_unknown and globalparentunknown. Daily targetparent287/target287 is literal."
                )
                + " Both later statuses are known1. Member order is tested with the unknown in each position. No numerical detector/state fold is run."
            )
            c["basis"]["sourceLocators"] += [
                "Proof-projection hand plan and frozen sourceANY proof policy"
            ]
            write(c, x)
            created.append(c["id"])
# Invalid typedstatus values are unknown, not numerical0/nonzerotrue.
for cond in [
    "aircx.air.low-sat",
    "aircx.hw.low-water-delta-t",
    "aircx.econ.insufficient-economizing",
]:
    for label, value in [("boolean-false", False), ("finite2", 2)]:
        c, x = load(TEMPLATES[cond][1])
        c["input"]["blocks"][0]["values"] = deepcopy(c["input"]["blocks"][1]["values"])
        c["input"]["blocks"][0]["values"]["proof"] = value
        unknown_proof(x, cond)
        c.update(
            id="proof-typed-"
            + cond.removeprefix("aircx.").replace(".", "-")
            + "-"
            + label,
            kind="missing",
            title="Typedstatus " + label + " is unknown",
        )
        c["basis"]["derivation"] = (
            "Only first status changes to"
            + label
            + ". Statuses require finite numeric0/1, not Boolean coercion or nonzerotrue. Firstproofunknown delays/reseeds the preauthored missing trace. All former missing sensor/target cells are restored; no other unknown drives this oracle."
        )
        write(c, x)
        created.append(c["id"])
# Explicitpercent speed alternatives; no HW boiler speed alternative.
for cond, on, off in [
    ("aircx.air.low-sat", "air-low-sat-fault", "air-low-sat-gate-off"),
    (
        "aircx.econ.excess-outdoor-intake",
        "econ-excess-intake-fault",
        "econ-excess-intake-gate-off",
    ),
]:
    for speed, label, seed in [
        (21, "21percent-on", on),
        (20, "20percent-off", off),
        (0.21, "point21percent-off", off),
    ]:
        c, x = load(seed)
        c["binding"]["proof"]["kind"] = "mean-speed"
        c["binding"]["proof"]["cohort"]["unit"] = "%"
        c["binding"]["proof"]["cohort"]["scopeProvenance"] = (
            "Explicit source-selected complete speed proof; no status fallback"
        )
        for b in c["input"]["blocks"]:
            b["values"]["proof"] = speed
        c.update(
            id="proof-speed-"
            + cond.removeprefix("aircx.").replace(".", "-")
            + "-"
            + label,
            kind="boundary",
            title="Explicit speed " + label,
        )
        c["basis"]["derivation"] = (
            "Explicitbinding chooses complete mean-speed proof in SIpercent. Source/OBA threshold20percent is included in parameterEvidence. "
            + (
                "21>20 provesON, use unchanged knownON fulltrace."
                if speed == 21
                else "20 is not>20, knownOFF."
                if speed == 20
                else ".21 is.21percent, not21percent; no fraction inference, knownOFF."
            )
            + " AIR retains complete-parent daily policy; ECON knownOFF skips unusedmean conversions. No implicit status fallback or boiler-speed proof is introduced."
        )
        x["envelope"]["parameterEvidence"] = resolve_parameters(
            CONDITIONS[cond], c["binding"], {}
        )["evidence"]
        write(c, x)
        created.append(c["id"])
# Extra raw speed data has no role when status-any was chosen.
for cond, seed in [
    ("aircx.air.low-sat", "air-low-sat-gate-off"),
    ("aircx.econ.excess-outdoor-intake", "econ-excess-intake-gate-off"),
]:
    c, x = load(seed)
    c["input"]["columns"].append("speed")
    c["input"]["columns"].sort()
    for b in c["input"]["blocks"]:
        b["values"]["speed"] = 99
    c.update(
        id="proof-status-off-unbound-speed-"
        + cond.removeprefix("aircx.").replace(".", "-"),
        kind="gate-off",
        title="BoundstatusOFF ignores unrelated speed99 column",
    )
    c["basis"]["derivation"] = (
        "Proofbinding is status-any; knownnumeric0 is authoritativeOFF. Additionaldeclared rawcolumn speed99 is valid data but unbound/inert, not an asserted qualified alternate source. It cannot activate implicit OR/fallback. Preserve frozen selectedOFF fulltrace; no new proof metadata or physical speed qualification is inferred."
    )
    write(c, x)
    created.append(c["id"])
assert len(created) == 82, len(created)
(B.parent / "aircx-proof-projection/cases-index.json").write_text(
    json.dumps(
        {
            "scope": "Literal proof projections, no FDD evaluator",
            "caseCount": 82,
            "ids": created,
        },
        indent=2,
    )
    + "\n"
)
print(len(created))
