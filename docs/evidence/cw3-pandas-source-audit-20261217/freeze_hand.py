"""Freeze independently declared scalar/mask properties; no scientific imports."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).parent
controls = []


def add(case_id, rules, delta, expected, basis):
    controls.append(
        {
            "id": case_id,
            "rules": rules,
            "delta": delta,
            "expectedProperty": expected,
            "basis": basis,
            "comparisonScope": "declared property only; not a full result golden",
        }
    )


APR_FAN = ["CW-APR-1", "CW-FAN-1"]
for rule in APR_FAN:
    add(
        rule.lower() + "-half-fan",
        [rule],
        {"cooling_tower_fan_command": [0.5] * 6},
        {"pandasComputeMask": [False] * 6, "sqlRawMask": [True] * 6},
        "cookbook _tower_fan_full_mask strict >0.5 versus original SQL >=0.5; 15-5=10 exceeds both limits",
    )
    add(
        rule.lower() + "-supply-fallback",
        [rule],
        {"cooling_tower_fan_command": [None] * 6, "supply_fan_command": [1] * 6},
        {"pandasComputeMask": [True] * 6, "sqlRawMask": [False] * 6},
        "cookbook selects nonempty supply fan command; SQL cooling tower column NULL is not full",
    )
    add(
        rule.lower() + "-startup",
        [rule],
        {},
        {
            "sqlRawMask": [True] * 6,
            "pandasGatedRawMask": [False, True, True, True, True, True],
            "sqlConfirmedMask": [False, False, True, True, True, True],
            "pandasConfirmedMask": [False, False, False, True, True, True],
            "sqlFaultSeconds": 900,
            "pandasFaultSeconds": 600,
        },
        "Explicit confirm15min=900s; six300s rows holds[300,300,300,300,300,0]. Pandas600s startup needs2ON rows; APR/FAN SQL no startup.",
    )
add(
    "apr-whole-proof-column",
    ["CW-APR-1"],
    {
        "pump_operating_status": [1, None, None, None, None, None],
        "chiller_operating_status": [1] * 6,
    },
    {"pandasPhysicalActiveMask": [False] * 6, "sqlPhysicalOnMask": [True] * 6},
    "Pandas chooses first whole nonempty pump column then startup requires2 consecutiveON; SQL per-row fallback selects chiller at gaps",
)
add(
    "apr-flow-threshold",
    ["CW-APR-1"],
    {"pump_operating_status": [None] * 6, "chilled_water_volume_flow_rate": [0.06] * 6},
    {
        "pandasPhysicalActiveMask": [False, True, True, True, True, True],
        "sqlPhysicalOnMask": [False] * 6,
    },
    "Source hydronic threshold0.05 versus SQL0.0630902, both in sourceL/s",
)
add(
    "apr-command-threshold",
    ["CW-APR-1"],
    {"pump_operating_status": [None] * 6, "chilled_water_pump_command": [0.1] * 6},
    {
        "pandasPhysicalActiveMask": [False, True, True, True, True, True],
        "sqlPhysicalOnMask": [False] * 6,
    },
    "Source hydronic command fallback FAN_ON_MIN0.05 versus SQL0.5",
)
add(
    "fan-association",
    ["CW-FAN-1"],
    {"supply_condenser_water_temperature": [11.666667] * 6},
    {
        "pandasComputeMask": [False] * 6,
        "sqlRawMask": [True] * 6,
        "binary64InputsHex": [
            "402755556084a516",
            "4014000000000000",
            "400f1c71d6063172",
            "400638e3ac0c62e5",
        ],
    },
    "IEEEbinary64 scalar arithmetic: (11.666667-5) <= (3.888889+2.777778), but11.666667 > ((5+3.888889)+2.777778)",
)
add(
    "unused-tower-slider",
    APR_FAN,
    {"parameters": {"tower_fan_hi": 0.9}},
    {"pandasComputeMask": [True] * 6, "sqlRendererRefusesRetiredParameter": True},
    "Registered tower_fan_hi never read by compute; original renderer rejects retired control. No full error text promised.",
)
add(
    "startup-override",
    ["CW-APR-1"],
    {"parameters": {"startup_delay_min": 0}},
    {"pandasPhysicalActiveMask": [True] * 6, "sqlRendererRefusesRetiredParameter": True},
    "Operational apply_startup_delay delay<=0 returnsON; original SQL renderer rejects retired control",
)
add(
    "legacy-disables-both-gates",
    ["CW-APR-1"],
    {"pump_operating_status": [0] * 6, "parameters": {"require_operational_gate": 0}},
    {"pandasGatedRawMask": [True] * 6, "sqlRawMask": [False] * 6},
    "Runner alias sets require_run_proof0 and disables physical gate; SQL alias disables resolved gate only, physical pump0 remainsOFF",
)
add(
    "opt-numeric-string-wetbulb",
    ["CW-OPT-1"],
    {
        "supply_condenser_water_temperature": [0] * 6,
        "weather_service_air_wet_bulb_temperature": ["5"] * 6,
    },
    {"pandasComputeRaisesTypeError": True},
    "cw_opt adds float approach to raw string wetbulb Series; future pinned runtime must confirm exception class, not guessed message; SQL typed ingress excluded from comparison",
)
add(
    "apr-numeric-string-wetbulb",
    ["CW-APR-1"],
    {"weather_service_air_wet_bulb_temperature": ["5"] * 6},
    {"pandasComputeMask": [True] * 6},
    "_cw_approach numeric-coerces string5 before15-5 comparison; SQL typed ingress excluded from comparison",
)

packet = {
    "format": "cw3-independent-pandas-differential-properties-v1",
    "sourceCommit": "16b34032255f76fc4ff527c094c1b63f6f7085bd",
    "scope": "PRE-EXECUTION hand/source properties; no upstream/native calls, no catalog goldens",
    "frameRecipe": {
        "equipmentId": "cw-hand",
        "equipmentKind": "chiller",
        "equipmentType": "CHILLER",
        "index": [
            "2024-01-01T00:00:00Z",
            "2024-01-01T00:05:00Z",
            "2024-01-01T00:10:00Z",
            "2024-01-01T00:15:00Z",
            "2024-01-01T00:20:00Z",
            "2024-01-01T00:25:00Z",
        ],
        "pollSeconds": 300,
        "applyQuality": False,
        "requireOperationalGates": True,
        "runProofResolved": True,
        "weather": None,
        "columns": {
            "supply_condenser_water_temperature": [15] * 6,
            "weather_service_air_wet_bulb_temperature": [5] * 6,
            "cooling_tower_fan_command": [1] * 6,
            "pump_operating_status": [1] * 6,
            "operating_status": [1] * 6,
        },
        "parameters": {
            "confirm_min": 15,
            "cw_approach": 3.888889,
            "cw_slack": 1.111111,
            "approach_max": 4.444444,
            "excess_beyond_approach": 2.777778,
        },
        "parameterProjection": "For SQL comparison use only that source rule's accepted keys; retired-control tests intentionally submit named retired key. Unmentioned columns absent; delta parameters merge, delta columns replace; no physical inference.",
    },
    "controls": controls,
    "deferred": [
        "qualityON versusOFF sentinel/bounds: separate product policy, pin bound role/unit and runtime first",
        "APR eager overflow while fanOFF: freeze NumPy error/warning context before expected failure status",
        "dataset duplicate-last versus SQL tied clocks: source ambiguity, no shared deterministic golden",
        "nullable equipment identity and non-datetime/wide clock contexts need full primary adapter design",
        "raw invalid params and finite underflow exact exception class/version remain separate source controls",
    ],
}
body = (json.dumps(packet, indent=2, ensure_ascii=False) + "\n").encode()
(ROOT / "_generated" / "HAND-CONTROLS.json").write_bytes(body)
print(
    json.dumps(
        {
            "controls": len(controls),
            "sha256": hashlib.sha256(body).hexdigest(),
            "evaluatorsCalled": 0,
        }
    )
)
