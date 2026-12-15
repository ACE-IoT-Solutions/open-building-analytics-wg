"""Project original metadata and immutable literal fixtures; never evaluate C6 rules."""

import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.aircx_parameters import DEFINITIONS, canonical_default  # noqa: E402

FROZEN = Path("/tmp/oba-aircx-reviewed-hand-corpus-20261214")
PROPOSAL = ROOT / "spec/aircx"
EVIDENCE = ROOT / "docs/evidence/aircx-metadata-admission"
POLICY = "oba-aircx-pnnl27338-corrected-v1"
MAX = 1.7976931348623157e308
FACTS = {
    v["id"]: v for v in json.loads((EVIDENCE / "presentation-facts.json").read_text())["conditions"]
}
ROLE_NAMES = {
    "proof": ("aircx_operation_evidence", "1", "status"),
    "supplyTemperature": ("aircx_supply_air_temperature_cohort", "°C", "temperature"),
    "ductPressure": ("aircx_duct_pressure_cohort", "Pa", "pressure"),
    "zoneDampers": ("aircx_zone_damper_command_cohort", "%", "dimensionless"),
    "zoneReheat": ("aircx_zone_reheat_command_cohort", "%", "dimensionless"),
    "outdoorTemperature": ("aircx_outdoor_air_temperature_cohort", "°C", "temperature"),
    "returnTemperature": ("aircx_return_air_temperature_cohort", "°C", "temperature"),
    "mixedTemperature": ("aircx_mixed_air_temperature_cohort", "°C", "temperature"),
    "coolingCommand": ("aircx_cooling_command_cohort", "%", "dimensionless"),
    "outdoorDamperCommand": ("aircx_outdoor_damper_command_cohort", "%", "dimensionless"),
    "loopPressure": ("aircx_hot_water_pressure_cohort", "Pa", "pressure"),
    "supplyWaterTemperature": ("aircx_supply_water_temperature_cohort", "°C", "temperature"),
    "returnWaterTemperature": ("aircx_return_water_temperature_cohort", "°C", "temperature"),
    "pumpCommands": ("aircx_pump_command_cohort", "%", "dimensionless"),
    "supplyTemperatureTarget": ("aircx_supply_air_temperature_target_cohort", "°C", "temperature"),
    "ductPressureTarget": ("aircx_duct_pressure_target_cohort", "Pa", "pressure"),
    "loopPressureTarget": ("aircx_hot_water_pressure_target_cohort", "Pa", "pressure"),
    "supplyWaterTemperatureTarget": (
        "aircx_supply_water_temperature_target_cohort",
        "°C",
        "temperature",
    ),
}
STEPS = {
    "airside": [
        "Validate the selected condition, commissioned ordered cohorts, operation-proof choice and exact identity before input.",
        "Admit original strictly increasing UTC microsecond coordinates; use the explicit reporting calendar and schedule where required.",
        "Close the prior observed local date before applying destination-row quality. EOF stays pending.",
        "Require the full airside parent even when a leaf only names zone commands. Known OFF still contributes complete eligible daily evidence.",
        "For ordinary banks, known ON starts fixed 900-second warmup. Gaps above300s, OFF or unknown parent evidence reset collection.",
        "Ordinary readiness checks the OLD bank before appending current. Default900s and at least10 observations govern the parent.",
        "Evaluate only the selected ready leaf and its associated optional tracking companion. Keep skipped comparisons qualified.",
        "Return named completed-window/local-date outcomes, actual eligibility, pending state and genuine aborted banks.",
    ],
    "hot-water": [
        "Validate the selected condition, explicit boiler-status proof, ordered water/pump cohorts and exact identity before rows.",
        "Admit original increasing UTC microsecond coordinates. Close a prior local date before destination quality; EOF remains pending.",
        "Known boiler OFF skips unused numeric means. Unknown proof stays unknown; known ON needs every global member before strict envelope checks.",
        "Use strict source bounds2.5<DP<25psi,125<S<190F and115<R<180F. OAT is required only by the pressure leaf.",
        "For ordinary windows append current before readiness. Published parent7200s and at least20 observations differ from the standalone leaf timing.",
        "Evaluate displayed Boolean branches left to right; only attempted arithmetic can become unavailable. Do not add a load or pump gate.",
        "Daily reset streams need a complete observed date and eligible target counts; unrelated optional targets never gate collection.",
        "Return selected completed records and independent companions; retain actual pending/abort and quality evidence without duration substitution.",
    ],
    "economizer": [
        "Validate the selected condition, explicit operation-proof method, commissioned economizer method where used, and complete ordered cohorts.",
        "Admit original UTC microsecond rows and require the complete bounded temperature/command parent; no point is dropped.",
        "Run BOTH mixing and fully-open sensor collectors before the selected downstream leaf on every eligible current row.",
        "Mixing uses1800s and at least20 observations; fully-open proof needs damper>90, observed300s stabilization and more than20 post-stabilization observations.",
        "A failure latch survives missing/OFF/gap/closing. Only a matching-test pass or a new call repairs that latch. Positive qualification expires after3600s.",
        "Only currently qualified, applicable downstream rows enter their own1800s/at-least10 bank; retain a duration-ready short-count bank below maximum span3600s.",
        "Use the commissioned dry-bulb method and explicit source fraction/reliability gates; calculate a mean of paired ratios, never a ratio of means or a clamp.",
        "Emit selected completed records only, while exposing mandatory sensor qualification, current usable pass times, pending banks and real aborts.",
    ],
}
OUTPUT_FIELDS = [
    "profileId",
    "conditionId",
    "groupId",
    "equipmentId",
    "inputCount",
    "completedRecords",
    "observationEligibility",
    "pendingState",
    "abortedBanks",
    "parameterEvidence",
]


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n")


def role(key):
    name, unit, kind = ROLE_NAMES[key]
    return {"name": name, "quantityKind": kind, "unit": unit}


def parameters(condition):
    names = set(condition["parameterNames"])
    for values in condition.get("bindingConditionalParameters", {}).values():
        names.update(values)
    result = []
    for name in sorted(names):
        d = DEFINITIONS[name]
        nominal = condition.get("defaultOverridesByGroup", {}).get(name, d["sourceDefault"])
        bounds = d["schemaBounds"]
        result.append(
            {
                "name": name,
                "label": re.sub(r"(?<!^)([A-Z])", r" \1", name).capitalize(),
                "description": f"{d['scope']}. Domain: {d['domain']}. Machine/API bounds only; effective conversion, strict domains and ordered envelopes are additionally checked. Conditional controls apply only to their declared binding branch.",
                "unit": d["canonicalUnit"],
                "default": canonical_default(nominal, d["sourceUnit"], "/metadata/" + name),
                "min": bounds.get("minimum", bounds.get("exclusiveMinimum", -MAX)),
                "max": bounds.get("maximum", MAX),
                "defaultSource": "pnnl-27338" if d["basis"] == "PNNL-27338" else "oba-original",
            }
        )
    return result


def symbols(condition, facts):
    extra = {
        "meanUnoccupiedPressure": "inH2O",
        "meanAbsoluteOutdoorMixedDifference": "°F difference",
    }
    result = []
    for entry in facts["symbolBindings"]:
        kind, key = entry["operand"].split(".", 1)
        unit = (
            DEFINITIONS[key]["sourceUnit"]
            if kind == "wire"
            else condition["sourceUnitMetrics"].get(key, extra.get(key))
        )
        assert unit, entry
        result.append(
            {
                "symbol": entry["symbol"],
                "meaning": (
                    "Resolved source-wire parameter "
                    if kind == "wire"
                    else "Qualified completed-window source-unit metric "
                )
                + key,
                "unit": unit,
                "aircxOperand": entry["operand"],
            }
        )
    return result


overlays_path = EVIDENCE / "operative-overlays.json"
overlays = json.loads(overlays_path.read_text()) if overlays_path.exists() else {}
projection = []
index = []
for entry in json.loads((PROPOSAL / "condition-index.json").read_text())["conditions"]:
    condition = json.loads((PROPOSAL / entry["path"]).read_text())
    identifier = condition["conditionId"]
    facts = FACTS[identifier]
    folder = ROOT / "rules/aircx" / identifier.removeprefix("aircx.")
    folder.mkdir(parents=True, exist_ok=True)
    cases = []
    for source in sorted((FROZEN / "docs/evidence/aircx-hand-corpus/cases").iterdir()):
        c = json.loads((source / "case.json").read_text())
        if c["conditionId"] != identifier:
            continue
        target = folder / "vectors" / source.name
        target.mkdir(parents=True, exist_ok=True)
        pins = {"id": c["id"], "kind": c["kind"]}
        for name in ["case.json", "expected.json"]:
            selected = source / name
            if name == "case.json" and c["id"] in overlays:
                override = overlays[c["id"]]
                pins["originalCaseSha256"] = hashlib.sha256(selected.read_bytes()).hexdigest()
                assert pins["originalCaseSha256"] == override["originalCaseSha256"]
                selected = ROOT / override["casePath"]
                pins["inputCorrectionManifestSha256"] = override["manifestSha256"]
            shutil.copyfile(selected, target / name)
            pins[name] = hashlib.sha256(selected.read_bytes()).hexdigest()
        cases.append(pins)
    worked = next(c["id"] for c in cases if c["kind"] == "fault")
    required = [
        role("proof"),
        *[role(k) for k in condition["fullParent"]["requiredCohorts"]],
        *[role(k) for k in condition["fullParent"].get("leafSpecificRequiredCohorts", [])],
    ]
    optional_keys = (
        ["supplyTemperatureTarget", "ductPressureTarget"]
        if condition["groupId"] == "airside"
        else ["supplyWaterTemperatureTarget", "loopPressureTarget"]
        if condition["groupId"] == "hot-water"
        else []
    )
    optional = [role(k) for k in optional_keys]
    params = parameters(condition)
    math = {"latex": facts["latex"], "symbols": symbols(condition, facts)}
    logic = {
        "kind": "procedural",
        "steps": STEPS[condition["groupId"]],
        "cdlReason": "The current pinned CDL generator does not admit this completed-window/calendar/cohort/sensor-latch policy. This is a capability limit, not a mathematical impossibility claim.",
    }
    implementations = {
        lang: {
            "path": None,
            "status": "not_implemented",
            "notes": "Draft C6 definition and immutable literal hand examples only; no native implementation admitted.",
            "expressible": lang != "cdl",
            "reason": logic["cdlReason"] if lang == "cdl" else None,
        }
        for lang in ["python", "rust", "sql", "r", "axon", "cdl"]
    }
    card = {
        "id": identifier,
        "family": "aircx",
        "title": facts["title"],
        "revision": 1,
        "status": "draft",
        "specVersion": "0.4.0",
        "sources": [
            {
                "id": "pnnl-27338",
                "locator": f"PNNL-27338 {condition['source']['section']}; Figure{condition['source']['figure']}; conflicts/selection recorded in C6 source contract",
                "basis": "government-report",
            },
            {
                "id": "oba-original",
                "locator": "Named corrected completed-window policy: explicit binding, ordered IEEE primitives, exact microsecond calendar and qualified outputs; metadata only.",
                "basis": "oba-original",
            },
        ],
        "derivedFrom": [],
        "variants": facts["variants"],
        "licenceNote": "Original prose and diagrams CC-BY-4.0; PNNL/CEC PDFs and source artwork are not redistributed.",
        "equipment": [
            "hot-water-loop" if condition["groupId"] == "hot-water" else "air-handling-unit"
        ],
        "category": (
            "sensor"
            if identifier.endswith("temperature-sensor-inconsistency")
            else "schedule"
            if identifier.endswith("unoccupied-fan-operation")
            else "control"
            if "target-reset" in identifier
            else "performance"
        ),
        "applicability": {
            "operatingStates": [],
            "requiredGates": [
                "explicit commissioned full-parent cohorts",
                "selected operation-proof binding",
                "current qualified evidence",
                "actual completed source window/local date",
            ],
            "limitations": "Unavailable draft screening definition. Cohort availability does not establish qualified bindings, units, identities, operation proof, schedule/calendar, sensor qualification or assessment. There is no G36/APAR state-number alias or canonical confirmation stage.",
        },
        "roles": {"required": required, "optional": optional},
        "parameters": params,
        "logic": logic,
        "math": math,
        "pipeline": {
            "aircx": {
                "policyId": POLICY,
                "conditionId": identifier,
                "groupId": condition["groupId"],
            }
        },
        "outputs": {
            "kind": "completed-window-assessment",
            "schema": "aircx-completed-output.schema.json",
            "fields": OUTPUT_FIELDS,
        },
        "summary": facts["summary"],
        "whyItMatters": facts["whyItMatters"]
        + " See the cited PNNL section; no field savings or diagnostic-accuracy claim is made.",
        "likelyCauses": facts["nextChecks"],
        "falsePositiveNotes": [
            "Stable operation or a legitimate load can resemble a retuning opportunity. Investigate before changing controls.",
            "Unqualified cohorts, status/command confusion, missing evidence or a wrong reporting calendar invalidate interpretation.",
            "Source prose, figures and VOLTTRON defaults differ in documented places; this named corrected policy is not literal source-agent execution.",
        ],
        "figures": [
            {"kind": kind, "path": f"figures/{kind}.json"}
            for kind in ["equipment", "logic", "timing"]
        ],
        "workedExample": worked,
        "implementations": implementations,
        "reviewers": [],
        "nextChecks": [
            "Independent metadata review and native acceptance before public execution",
            *facts["nextChecks"],
        ],
    }
    dump(folder / "card.yaml", card)
    condition["metadataPresentation"] = {
        "roles": card["roles"],
        "parameters": params,
        "logic": logic,
        "math": math,
    }
    condition["status"] = (
        "Draft teaching metadata; native C6 unavailable; independent pre-native source/hand review complete (b11bb989); native implementation unavailable."
    )
    dump(PROPOSAL / entry["path"], condition)
    dump(
        PROPOSAL / "vector-custody" / f"{identifier}.json",
        {
            "conditionId": identifier,
            "frozenMasterSha256": "c28f5045144207f6e5e7e6473f4fba542f1cb67f1f91de06c8d1fe851a4eca48",
            "vectors": cases,
        },
    )
    projection.append(
        {
            "id": identifier,
            "cardPath": str((folder / "card.yaml").relative_to(ROOT)),
            "vectorCount": len(cases),
        }
    )
    index.append(
        {"conditionId": identifier, "groupId": condition["groupId"], "path": entry["path"]}
    )

dump(
    PROPOSAL / "registry.json",
    {
        "policyId": POLICY,
        "metadataVersion": "0.4.0",
        "nativeImplementations": [],
        "frozenMasterSha256": "c28f5045144207f6e5e7e6473f4fba542f1cb67f1f91de06c8d1fe851a4eca48",
        "conditions": index,
        "sourceProfileDistinction": "Not the faithful Open-FDD Source profile; no SourceSummary/raw/confirmed/duration adapter.",
    },
)
dump(
    EVIDENCE / "projection-index.json",
    {
        "scope": "Byte-identical frozen literal case/expected pairs; no CSV or numerical projection",
        "conditions": projection,
    },
)
# New roles are explicit qualified semantic availability inputs, not asserted points.
registry_path = ROOT / "spec/roles/oba-roles.json"
registry = json.loads(registry_path.read_text())
old_names = {r["name"] for r in registry["roles"]}
units = {"1": "UNITLESS", "%": "PERCENT", "°C": "DEG_C", "Pa": "PA"}
for key, (name, unit, quantity) in ROLE_NAMES.items():
    if name in old_names:
        continue
    scope = (
        "Availability of explicit commissioned operation-proof binding (status ANY or authorized complete mean-speed); no inferred fan/boiler state or raw-column identity."
        if key == "proof"
        else "Fixed nonempty ordered commissioned "
        + key
        + " cohort. Every member retains hardware identity, column, source unit and provenance. This is not a single physical sensor, exact ontology class, automatic aggregate or permission to drop missing points."
    )
    registry["roles"].append(
        {
            "name": name,
            "quantityKind": quantity,
            "canonicalUnit": "http://qudt.org/vocab/unit/" + units[unit],
            "unit": unit,
            "valueType": "number",
            "grounding": "oba:" + name,
            "upstreamRole": None,
            "s223": None,
            "haystack": {
                "markers": None,
                "scope": scope,
                "reason": "No exact whole-cohort ontology mapping is asserted.",
            },
            "brick": {
                "class": None,
                "scope": scope,
                "reason": "No exact whole-cohort physical-sensor mapping is asserted.",
            },
            "extensionStatus": "Local OBA C6 cohort proposal; binding context remains required, not submitted upstream.",
        }
    )
registry_path.write_text(
    '{\n  "roles": [\n'
    + ",\n".join("    " + json.dumps(v, ensure_ascii=False) for v in registry["roles"])
    + "\n  ]\n}\n"
)
print(
    {
        "cards": len(index),
        "literalCases": sum(p["vectorCount"] for p in projection),
        "roles": len(registry["roles"]),
    }
)
