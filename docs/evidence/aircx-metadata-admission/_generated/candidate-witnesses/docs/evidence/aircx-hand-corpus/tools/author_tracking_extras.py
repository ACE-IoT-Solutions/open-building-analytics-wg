"""Two literal complete-pair Fahrenheit tracking controls; no evaluator."""

from pathlib import Path
from copy import deepcopy
import json
import sys

B = Path("/tmp/oba-aircx-full-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
sys.path.insert(0, str(B.parent / "aircx-condition-cases/tools"))
from aircx_parameters import resolve_parameters  # noqa: E402
from aircx_static import CONDITIONS  # noqa: E402

S = {}
for p in B.glob("scalar-*.json"):
    for w in json.loads(p.read_text()).get("witnesses", []):
        S[w["id"]] = w
for suffix, measured, target, meanabs, meanhex, denom, denomhex, percent in [
    (
        "fahrenheit-ratio",
        72.25,
        68,
        4.25,
        "0x1.1000000000000p+2",
        68,
        "0x1.1000000000000p+6",
        6.25,
    ),
    (
        "zero-fahrenheit-denominator",
        68,
        0,
        68,
        "0x1.1000000000000p+6",
        0,
        "0x0.0p+0",
        None,
    ),
]:
    p = B / "cases/air-low-sat-fault"
    c = deepcopy(json.loads((p / "case.json").read_text()))
    x = deepcopy(json.loads((p / "expected.json").read_text()))
    c.update(
        id="air-tracking-" + suffix,
        kind="boundary",
        title="Optional tracking " + suffix + " does not suppress lowSAT fault",
    )
    b = c["binding"]
    b["optionalTargets"]["supplyTemperatureTarget"] = {
        "cohortId": "target",
        "unit": "°C",
        "members": [
            {
                "memberId": "target.1",
                "equipmentId": "AHU-A",
                "column": "target",
                "provenance": "Explicit synthetic ownAHU supply target",
            }
        ],
        "scopeProvenance": "Single aligned paired target; no Celsius percentage denominator",
    }
    c["input"]["columns"].append("target")
    c["input"]["columns"].sort()
    for block in c["input"]["blocks"]:
        block["values"]["supply"] = S[f"°F:{measured}"]["canonicalValue"]
        block["values"]["target"] = S[f"°F:{target}"]["canonicalValue"]
    c["basis"]["canonicalWireWitnessIds"] = [
        "inH2O:1",
        f"°F:{measured}",
        f"°F:{target}",
    ]
    c["basis"]["sourceLocators"] += [
        "15da71 fixed optional tracking output metric IDs/source units"
    ]
    c["basis"]["derivation"] = (
        "Normal Air startup0..900 and OLD16rows900..1800/span900 close at1860, current1860 becomes pending. Complete paired selected target never gates this lowSAT reheat100 fault. "
        + (
            "Every source pair is measuredSAT72.25°F/target68°F: absolute difference4.25,16copies sum68 /16=4.25; target16copies68 sum1088 /16=68. Ratio4.25/68=.0625 exactly, then100=6.25%, not>10 so companionpass. A naive Celsius absolute denominator would exceed10%; that is a different contract."
            if percent is not None
            else "Every source target is exact0°F, measured68°F: meanabsolute68, meantarget0 remain known. Denominatorabs(0)==0 makes trackingPercent unavailable/arithmetic_unavailable and companion not_assessed; no infinite fault/pass and no detector suppression. Row admissions remain eligible; companion failure is separately captured in completed record."
        )
    )
    comp = x["envelope"]["completedRecords"][0]["companions"][0]
    comp.update(
        state="pass" if percent is not None else "not_assessed",
        reason=None if percent is not None else "arithmetic_unavailable",
        metrics={
            "meanAbsoluteTargetDifference": {
                "state": "available",
                "value": meanabs,
                "wireHex": meanhex,
                "unit": "°F difference",
            },
            "meanTarget": {
                "state": "available",
                "value": denom,
                "wireHex": denomhex,
                "unit": "°F",
            },
            "trackingPercent": {
                "state": "available",
                "value": 6.25,
                "wireHex": "0x1.9000000000000p+2",
                "unit": "%",
            }
            if percent is not None
            else {
                "state": "unavailable",
                "reason": "arithmetic_unavailable",
                "unit": "%",
            },
        },
    )
    x["envelope"]["parameterEvidence"] = resolve_parameters(
        CONDITIONS[c["conditionId"]], b, {}
    )["evidence"]
    dest = B / "cases" / c["id"]
    dest.mkdir()
    for n, o in [("case.json", c), ("expected.json", x)]:
        (dest / n).write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n")
