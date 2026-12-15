"""Literal AIR daily target cases; source policy differs from HW knownOFF.

This transports already hand-derived clock shapes and explicitly declared output
states/counts. It never evaluates rows, ranges, eligibility or verdicts.
"""

from pathlib import Path
from copy import deepcopy
import json
import sys
import importlib.util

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
families = [
    (
        "aircx.air.no-sat-target-reset",
        "air-daily-supply",
        "supplyTemperatureTarget",
        "air.daily.supply-target",
        "°F",
        "°C",
        68,
        70,
        75,
        2,
        "0x1.0000000000000p+1",
        7,
        "0x1.c000000000000p+2",
        "rangeAtMostThreshold",
    ),
    (
        "aircx.air.no-pressure-target-reset",
        "air-daily-pressure",
        "ductPressureTarget",
        "air.daily.pressure-target",
        "inH2O",
        "Pa",
        0,
        0.25,
        0.5,
        0.25,
        "0x1.0000000000000p-2",
        0.5,
        "0x1.0000000000000p-1",
        "rangeBelow",
    ),
]
for (
    cond,
    prefix,
    target,
    collector,
    wireunit,
    si,
    base,
    bound,
    healthy,
    br,
    bh,
    hr,
    hh,
    component,
) in families:
    binding, _ = module.fixture(cond)
    binding.update(
        reportingTimezone="UTC",
        intendedSamplePeriodSeconds=300,
        scopeProvenance="Synthetic complete fixed ordered AHU parent/served-zone cohorts; no installation claim",
    )
    binding["optionalTargets"][target] = {
        "cohortId": "target",
        "unit": si,
        "members": [
            {
                "memberId": "target.1",
                "equipmentId": "AHU-A",
                "column": "target",
                "provenance": "Synthetic selected ownAHU controller target",
            }
        ],
        "scopeProvenance": "One fixed selected target; no physical sensor substitution",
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
        p = (
            B
            / "cases"
            / ("hw-daily-pressure-" + ("fault" if kind == "gate-off" else kind))
        )
        c = deepcopy(json.loads((p / "case.json").read_text()))
        x = deepcopy(json.loads((p / "expected.json").read_text()))
        c.update(
            id=prefix + "-" + kind,
            conditionId=cond,
            binding=deepcopy(binding),
            kind=kind,
            title=prefix + " " + kind + " complete daily parent case",
        )
        c["input"]["columns"] = [
            "dampers",
            "equipment_id",
            "pressure",
            "proof",
            "reheat",
            "supply",
            "target",
        ]
        for index, block in enumerate(c["input"]["blocks"]):
            nominal = (
                healthy
                if kind == "healthy" and index == 1
                else bound
                if kind == "boundary" and index == 1
                else base
            )
            missing = block["values"]["target"] is None
            block["values"] = {
                "equipment_id": "AHU-A",
                "proof": 0 if kind == "gate-off" else 1,
                "supply": S["°F:68"]["canonicalValue"],
                "pressure": S["inH2O:1"]["canonicalValue"],
                "dampers": 50,
                "reheat": 0,
                "target": None
                if missing
                else S[f"{wireunit}:{nominal}"]["canonicalValue"],
            }
        env = x["envelope"]
        env["conditionId"] = cond
        env["groupId"] = "airside"
        env["parameterEvidence"] = resolve_parameters(CONDITIONS[cond], binding, {})[
            "evidence"
        ]
        for r in env["completedRecords"]:
            r["collectorId"] = collector
            r["components"][0]["id"] = component
            r["metrics"]["targetRange"]["unit"] = (
                "°F difference" if wireunit == "°F" else "inH2O"
            )
            if kind in ("healthy", "boundary"):
                r["metrics"]["targetRange"].update(
                    value=hr if kind == "healthy" else br,
                    wireHex=hh if kind == "healthy" else bh,
                )
                if kind == "boundary" and wireunit == "°F":
                    r["status"] = "fault"
                    r["components"][0]["state"] = "known_true"
        for p in env["pendingState"]:
            p["collectorId"] = collector
        if kind == "gate-off":
            for ob in x["observationBlocks"]:
                ob["value"]["proof"] = "off"
        c["basis"]["canonicalWireWitnessIds"] = [
            "°F:68",
            "inH2O:1",
            f"{wireunit}:{base}",
        ] + (
            [f"{wireunit}:{healthy if kind == 'healthy' else bound}"]
            if kind in ("healthy", "boundary")
            else []
        )
        clock = {
            "fault": "288 complete prior-day rows plus actually observed next midnight.",
            "healthy": "Two144-row halves retain exact chosen target extrema.",
            "boundary": "Two144-row halves retain exact chosen target extrema.",
            "missing": "Only first target is missing:288 eligible parents/287 finite targets, known observed range0 but quality missing_evidence; comparison skipped.",
            "gap": "First0→600s gap exceeds300; retain287 parents/targets and observed range0; data_gap primary, comparison skipped.",
            "irregular": "An actual150s extra row yields289 prior-date parents/targets; no interpolation/duration weighting.",
            "gate-off": "All fan proofs are OFF but required SAT/pressure/damper/reheat parents and target are complete. AIR OFF remains eligible for daily collection; no ordinary900s warmup is imported, so all288 finite targets count and range0 still faults.",
        }[kind]
        truth = (
            f" Selected strict range<{br} does not hold at equality."
            if kind == "boundary" and wireunit != "°F"
            else f" Selected inclusive range<={br} holds at equality."
            if kind == "boundary"
            else " Known range0 meets the selected reset-fault inequality."
            if kind in ("fault", "irregular", "gate-off")
            else " Observed range exceeds allowance, so pass."
            if kind == "healthy"
            else ""
        )
        c["basis"]["derivation"] = (
            clock
            + truth
            + " UTC midnight closure precedes new-row quality. Source selected target range is computed only on eligible complete target observations; its absence never becomes zero. Final new date remains pending/incomplete_day. No G36/raw/confirmed/duration adapter."
        )
        c["basis"]["sourceLocators"] = [
            "PNNL-27338 "
            + CONDITIONS[cond]["source"]["section"]
            + " Figure"
            + CONDITIONS[cond]["source"]["figure"],
            "ea926 Air daily ON/OFF eligibility, no ordinary warmup on daily stream",
            "31552 fixed daily count registry/85f9 quality gate",
        ]
        d = B / "cases" / c["id"]
        d.mkdir()
        for name, value in [("case.json", c), ("expected.json", x)]:
            (d / name).write_text(
                json.dumps(value, ensure_ascii=False, indent=2) + "\n"
            )
    # Literal extra shapes: absent selected target, no EOF midnight, two DST dates.
    for suffix in ["absent-selected-target", "eof-no-midnight", "spring23", "fall25"]:
        old = B / "cases" / ("hw-daily-pressure-" + suffix)
        c = deepcopy(json.loads((old / "case.json").read_text()))
        x = deepcopy(json.loads((old / "expected.json").read_text()))
        c.update(
            id=prefix + "-" + suffix,
            conditionId=cond,
            binding=deepcopy(binding),
            title=prefix + " " + suffix + " Air daily contract",
        )
        if suffix == "absent-selected-target":
            c["binding"]["optionalTargets"][target] = {
                "kind": "absent",
                "reason": "Explicitly uncommissioned selected target",
            }
        c["input"]["columns"] = [
            "dampers",
            "equipment_id",
            "pressure",
            "proof",
            "reheat",
            "supply",
        ] + ([] if suffix == "absent-selected-target" else ["target"])
        for block in c["input"]["blocks"]:
            block["values"] = {
                "equipment_id": "AHU-A",
                "proof": 1,
                "supply": S["°F:68"]["canonicalValue"],
                "pressure": S["inH2O:1"]["canonicalValue"],
                "dampers": 50,
                "reheat": 0,
            }
            if suffix != "absent-selected-target":
                block["values"]["target"] = S[f"{wireunit}:{base}"]["canonicalValue"]
        if suffix in ("spring23", "fall25"):
            c["binding"]["reportingTimezone"] = "America/New_York"
        env = x["envelope"]
        env.update(conditionId=cond, groupId="airside")
        env["parameterEvidence"] = resolve_parameters(
            CONDITIONS[cond], c["binding"], {}
        )["evidence"]
        for r in env["completedRecords"]:
            r["collectorId"] = collector
            r["components"][0]["id"] = component
            r["metrics"]["targetRange"]["unit"] = (
                "°F difference" if wireunit == "°F" else "inH2O"
            )
        for p in env["pendingState"]:
            p["collectorId"] = collector
        c["basis"]["canonicalWireWitnessIds"] = ["°F:68", "inH2O:1"] + (
            [] if suffix == "absent-selected-target" else [f"{wireunit}:{base}"]
        )
        c["basis"]["derivation"] = (
            c["basis"]["derivation"].replace("boiler", "fan")
            + " Air full parents remain eligible on knownON/OFF. This selected target stream has no ordinary startup delay; reset count default is10, not HW20."
        )
        c["basis"]["sourceLocators"] = [
            "PNNL-27338 "
            + CONDITIONS[cond]["source"]["section"]
            + " Figure"
            + CONDITIONS[cond]["source"]["figure"],
            "ea926 Air daily eligibility/calendar",
            "31552/85f9 count and quality registry",
        ]
        d = B / "cases" / c["id"]
        d.mkdir()
        for name, value in [("case.json", c), ("expected.json", x)]:
            (d / name).write_text(
                json.dumps(value, ensure_ascii=False, indent=2) + "\n"
            )
    # A real complete day cannot isolate default parent count10 with <=300s gaps.
    # Declare a reviewed adjustable minimum289, keeping all288 target observations.
    p = B / "cases" / (prefix + "-fault")
    c = deepcopy(json.loads((p / "case.json").read_text()))
    x = deepcopy(json.loads((p / "expected.json").read_text()))
    c.update(
        id=prefix + "-minimum289",
        kind="boundary",
        title="Complete288-row day below explicit minimum289",
    )
    c["parameters"] = {"minimumSamples": 289}
    c["basis"]["derivation"] = (
        "A complete observed UTC day has288 parent and finite target observations. Explicit minimumSamples289 is a declared adjustable count, with no cadence rounding. Both factual counts288 remain known; range0 diagnostic remains finite. The required count gate fails, so not_assessed/insufficient_count and comparison not_evaluated. This is a feasible whole-case count failure, not an invented clean default10-row full day."
    )
    env = x["envelope"]
    r = env["completedRecords"][0]
    r.update(status="not_assessed", reason="insufficient_count")
    r["calendar"]["qualityIssues"] = ["insufficient_count"]
    r["components"][0].update(state="not_evaluated", reason="insufficient_count")
    env["parameterEvidence"] = resolve_parameters(
        CONDITIONS[cond], binding, c["parameters"]
    )["evidence"]
    d = B / "cases" / c["id"]
    d.mkdir()
    for name, value in [("case.json", c), ("expected.json", x)]:
        (d / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
