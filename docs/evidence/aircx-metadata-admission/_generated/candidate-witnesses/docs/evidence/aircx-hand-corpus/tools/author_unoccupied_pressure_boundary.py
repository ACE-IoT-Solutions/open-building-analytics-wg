"""Literal independent count/pressure boundary, not an evaluator."""

from pathlib import Path
from copy import deepcopy
import json

B = Path("/tmp/oba-aircx-full-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
src = B / "cases/air-daily-unoccupied-boundary"
c = json.loads((src / "case.json").read_text())
x = json.loads((src / "expected.json").read_text())
S = {}
for p in B.glob("scalar-*.json"):
    for w in json.loads(p.read_text()).get("witnesses", []):
        S[w["id"]] = w
c.update(
    id="air-daily-unoccupied-pressure-equality",
    title="Primary0% pass with separate pressure.2in equality fault",
    kind="boundary",
)
v = deepcopy(c["input"]["blocks"][0]["values"])
v.update(proof=0, pressure=S["inH2O:1"]["canonicalValue"])
zero = deepcopy(v)
zero["pressure"] = S["inH2O:0"]["canonicalValue"]
c["input"]["blocks"] = [
    {
        "startMicroseconds": "0",
        "stepMicroseconds": "300000000",
        "repeat": 6,
        "values": v,
    },
    {
        "startMicroseconds": "1800000000",
        "stepMicroseconds": "300000000",
        "repeat": 283,
        "values": zero,
    },
]
c["basis"]["canonicalWireWitnessIds"] = ["°F:68", "inH2O:1", "inH2O:0"]
c["basis"]["derivation"] = (
    "Explicit occupied[150,1440) leaves30unoccupied observations. All fan statusesOFF with complete Air parents:0ON/30unoccupied gives(100*0)/30=0, so primaryruncomparison knownfalse/pass. First6unoccupied pressures are exact1in, next24 are exact0. Chronological source sum6 then division30 rounds tobinary64.2, exactly the effective declared.2 threshold. Inclusive>=.2 therefore faults ONLY the pressure companion. Remaining258occupied rows do not enter unoccupiedmean. Hours0/1/2 have0ON denominators12/12/6 and0%;remaining21hours unobserved, not0%. Actual midnight closes prior day, starts pending; no durations/health claim."
)
r = x["envelope"]["completedRecords"][0]
r["metrics"]["unoccupiedRunPercent"].update(value=0, wireHex="0x0.0p+0")
r["metrics"]["unoccupiedOnCount"].update(value=0, wireHex="0x0.0p+0")
r["companions"][0].update(state="fault", reason=None)
r["companions"][0]["metrics"]["meanUnoccupiedPressure"].update(
    value=0.2, wireHex="0x1.999999999999ap-3"
)
for h in r["hourlyObservations"]:
    h["onCount"] = 0
    if h["unoccupiedSampleCount"]:
        h["runPercent"].update(value=0, wireHex="0x0.0p+0")
normal = deepcopy(x["observationBlocks"][1]["value"])
occupied = deepcopy(x["observationBlocks"][2]["value"])
dest = deepcopy(x["observationBlocks"][3]["value"])
x["observationBlocks"] = [
    {"repeat": 30, "value": normal},
    {"repeat": 258, "value": occupied},
    {"repeat": 1, "value": dest},
]
d = B / "cases" / c["id"]
d.mkdir()
(d / "case.json").write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n")
hours = r["hourlyObservations"]
copy = deepcopy(x)
copy["envelope"]["completedRecords"][0]["hourlyObservations"] = "__HOURS__"
text = (
    json.dumps(copy, ensure_ascii=False, indent=2).replace(
        '"__HOURS__"',
        "[\n"
        + ",\n".join("          " + json.dumps(h, ensure_ascii=False) for h in hours)
        + "\n        ]",
    )
    + "\n"
)
assert json.loads(text) == x
(d / "expected.json").write_text(text)
