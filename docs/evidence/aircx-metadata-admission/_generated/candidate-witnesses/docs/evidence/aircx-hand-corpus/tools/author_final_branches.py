"""Bounded independent branch supplement; literal outputs, no detector."""

from copy import deepcopy
import json
from pathlib import Path
from typing import Any

ROOT = Path(
    "/tmp/oba-aircx-reviewed-hand-corpus-20261214/docs/evidence/aircx-hand-corpus"
)


def load(name: str) -> tuple[dict[str, Any], dict[str, Any]]:
    p = ROOT / "cases" / name
    return json.loads((p / "case.json").read_text()), json.loads(
        (p / "expected.json").read_text()
    )


def save(c: dict[str, Any], x: dict[str, Any]) -> None:
    p = ROOT / "cases" / c["id"]
    p.mkdir()
    for n, v in [("case.json", c), ("expected.json", x)]:
        (p / n).write_text(json.dumps(v, indent=2, ensure_ascii=False) + "\n")


hardware = [
    (
        "hw-parent-dp-min-equality",
        {"pressure": 17236.89323292},
        "excluded",
        "global_outside_envelope",
        [],
        "Known boilerON and every global cohort finite. SourceDP2.5 equals strict lower bound, so the complete parent is excluded before leaf collection.",
    ),
    (
        "hw-parent-dp-max-equality",
        {"pressure": 172368.9323292},
        "excluded",
        "global_outside_envelope",
        [],
        "KnownON and complete global evidence: sourceDP25 equals strict upper bound and is excluded.",
    ),
    (
        "hw-parent-supply-min-equality",
        {"supply": 51.666666666666664},
        "excluded",
        "global_outside_envelope",
        [],
        "KnownON and complete global evidence: sourceS125 equals strict lower bound and is excluded.",
    ),
    (
        "hw-parent-return-min-equality",
        {"return": 46.11111111111111},
        "excluded",
        "global_outside_envelope",
        [],
        "KnownON and complete global evidence: sourceR115 equals strict lower bound and is excluded.",
    ),
    (
        "hw-parent-missing-before-outside",
        {"pressure": 17236.89323292, "return": None},
        "unknown",
        "missing_evidence",
        ["return"],
        "KnownON, sourceDP2.5 outside, but required return evidence missing. Global completeness precedes envelope evaluation: parentunknown/missing_evidence, not known excluded.",
    ),
    (
        "hw-parent-proof-unknown-before-outside",
        {"pressure": 17236.89323292, "proof": None},
        "unknown",
        "proof_unknown",
        ["proof"],
        "Unknown boilerproof is resolved before otherwise finite outsideDP2.5. Parentunknown/proof_unknown; numeric envelope does not manufacture knownOFF or outside exclusion.",
    ),
]
for identifier, change, state, reason, missing, basis in hardware:
    c, x = load("hw-low-delta-default-fault")
    c.update(id=identifier, kind="boundary", title=identifier)
    c["input"]["blocks"][0]["values"].update(change)
    c["basis"]["derivation"] = (
        basis
        + " All25 original0..7200/300 rows repeat this same state; no bank ever starts, no completed or aborted record. Canonical boundary coordinates reuse independently pinned default primitive witnesses (minimum/maximumLoopPressure and minimumSupply/ReturnWaterTemperature), whose effective wire equals source bound exactly."
    )
    x["envelope"].update(completedRecords=[], pendingState=[], abortedBanks=[])
    observation = deepcopy(x["observationBlocks"][0]["value"])
    observation.update(
        proof="unknown" if reason == "proof_unknown" else "on",
        parentEligibility=state,
        collectionEligibility=state,
        reason=reason,
        unavailableCohortIds=missing,
    )
    x["observationBlocks"] = [{"repeat": 25, "value": observation}]
    save(c, x)

# Both reliability endpoints use actual earned mixing qualification. The first
# twenty prefix observations have M65, then current1800 and all child rows use
# the selected endpoint; these changes cannot create a mixing fault.
for identifier, template, mixed, q in [
    (
        "econ-insufficient-q0-unreliable",
        "econ-insufficient-intake-fault",
        15.555555555555555,
        0,
    ),
    (
        "econ-excess-q125-unreliable",
        "econ-excess-intake-fault",
        29.444444444444443,
        125,
    ),
]:
    c, x = load(template)
    c.update(id=identifier, kind="boundary", title=identifier)
    base = deepcopy(c["input"]["blocks"][0]["values"])
    base.update(
        outdoor=26.666666666666664,
        **{"return": 15.555555555555555},
        mixed=18.333333333333332,
    )
    endpoint = deepcopy(base)
    endpoint["mixed"] = mixed
    c["input"]["blocks"] = [
        {
            "startMicroseconds": "0",
            "stepMicroseconds": "90000000",
            "repeat": 20,
            "values": base,
        },
        {
            "startMicroseconds": "1800000000",
            "stepMicroseconds": "60000000",
            "repeat": 31,
            "values": endpoint,
        },
    ]
    c["basis"]["derivation"] = (
        "Twenty prefixrows0..1710/90 have O80/R60/M65; current1800 plus30rows1860..3600 have "
        + (
            "M60 and ratio(60-60)/(80-60)=0"
            if q == 0
            else "M85 and ratio(85-60)/(80-60)=1.25"
        )
        + ". The21-row initial mixing test passes because M remains between O/R for20rows and the endpoint does not make either complete AND true; current1800 is first qualified child row. Child31 ratios identical =>actual Q"
        + str(q)
        + ". Strict0<Q<125 false, completed not_assessed/unreliable_fraction; actualQ retained, later metrics/comparisons short-circuited. No clamp or fabricated row-input failure; row remains collecting/reasonnull. Exposure policy7d496 applies."
    )
    record = x["envelope"]["completedRecords"][0]
    record.update(status="not_assessed", reason="unreliable_fraction")
    for key, value in list(record["metrics"].items()):
        record["metrics"][key] = (
            {"state": "available", "value": q, "wireHex": float(q).hex(), "unit": "%"}
            if key == "meanThermalOutdoorFraction"
            else {
                "state": "not_evaluated",
                "reason": "short_circuit",
                "unit": value["unit"],
            }
        )
    for i, component in enumerate(record["components"]):
        component.update(
            state="known_false" if i == 0 else "not_evaluated",
            reason=None if i == 0 else "short_circuit",
        )
    save(c, x)

c, x = load("econ-insufficient-economizing-fault")
c.update(
    id="econ-configured-ddb-no-hl-overwrite",
    kind="boundary",
    title="Commissioned differential-dry-bulb method governs",
)
for block in c["input"]["blocks"]:
    block["values"].update(
        outdoor=21.11111111111111,
        **{"return": 26.666666666666664},
        mixed=23.88888888888889,
    )
c["basis"]["derivation"] = (
    "Commissioned economizerMethod differential-dry-bulb: sourceR80-O70=10>margin1, so current cooling100 makes economizing applicable. Initial sensor test has M75 between O70/R80, so actualpass1800 admits CURRENTrow. Qualified31row1800..3600 window with D50<80 faults and skipsQ. An unrelated defaultHL65 minusO70 is -5 and false; it must not overwrite the explicit DDB selection. No fixed-high-limit parameter override or alternate binding is silently activated."
)
save(c, x)
