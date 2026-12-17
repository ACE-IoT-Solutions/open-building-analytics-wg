"""Materialize predeclared literal inputs, never import an evaluator."""

import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).parent
SOURCE = ROOT.parent / "cw3-pandas-source-audit-20261217" / "_generated" / "HAND-CONTROLS.json"
packet = json.loads(SOURCE.read_bytes())
assert (
    hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    == "e0958d33d38c4e37eaf6f7df8477651c2644624008667644e10a62d48a7a2a05"
)
output = ROOT / "_generated" / "inputs"
output.mkdir(exist_ok=True)
entries = []


def emit(case_id, rule, recipe, expected, scope):
    body = {
        "caseId": case_id,
        "sourceRuleId": rule,
        "frame": recipe,
        "expectedProperty": expected,
        "scope": scope,
    }
    raw = (json.dumps(body, indent=2, ensure_ascii=False) + "\n").encode()
    path = output / (case_id + ".json")
    if path.exists():
        assert path.read_bytes() == raw, "Never overwrite changed input"
    else:
        path.write_bytes(raw)
    entries.append(
        {
            "caseId": case_id,
            "sourceRuleId": rule,
            "path": str(path.relative_to(ROOT)),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
        }
    )


for control in packet["controls"]:
    for rule in control["rules"]:
        recipe = copy.deepcopy(packet["frameRecipe"])
        recipe["columnDtypes"] = {name: "float64" for name in recipe["columns"]}
        for key, value in control["delta"].items():
            if key == "parameters":
                recipe[key].update(value)
            else:
                recipe["columns"][key] = value
                recipe["columnDtypes"][key] = (
                    "object" if any(isinstance(v, str) for v in value) else "float64"
                )
        recipe["indexKind"] = "datetime"
        emit(
            control["id"] + "--" + rule.lower(),
            rule,
            recipe,
            control["expectedProperty"],
            "Original 15-property packet; SQL properties refer to frozen source evidence, no SQL replay",
        )
for rule in ("CW-APR-1", "CW-FAN-1", "CW-OPT-1"):
    recipe = copy.deepcopy(packet["frameRecipe"])
    recipe["columnDtypes"] = {name: "float64" for name in recipe["columns"]}
    recipe["indexKind"] = "datetime"
    emit(
        "baseline--" + rule.lower(),
        rule,
        recipe,
        {},
        "Capture complete original RuleResult and parity summary; no invented complete expected envelope",
    )
    recipe["columns"]["supply_condenser_water_temperature"] = [999] * 6
    recipe["additionalProductQualityArm"] = True
    emit(
        "quality-sentinel--" + rule.lower(),
        rule,
        recipe,
        {"productRequiredRoleHasNoValidSamples": True, "productStatus": "SKIPPED_MISSING_ROLES"},
        "Independent source property quality.DEFAULT_SENTINELS999 + runner required-role worst coverage0; parity arm unchanged qualityOFF",
    )
for kind in ("range", "naive-datetime", "reverse-datetime"):
    recipe = copy.deepcopy(packet["frameRecipe"])
    recipe["columnDtypes"] = {name: "float64" for name in recipe["columns"]}
    recipe["indexKind"] = kind
    expected = {}
    if kind == "range":
        expected = {
            "pandasConfirmedMask": [False, False, False, True, True, True],
            "parityFaultHoursRational": [1, 4],
        }
    if kind == "naive-datetime":
        recipe["index"] = [value.removesuffix("Z") for value in recipe["index"]]
    if kind == "reverse-datetime":
        recipe["index"].reverse()
        expected = {"directFrameEligibleHoldsSeconds": [0] * 6}
    emit(
        "clock-" + kind + "--cw-apr-1",
        "CW-APR-1",
        recipe,
        expected,
        "Direct original frame interface, not dataset equip_frame; datetime recognition/negative holds/non-datetime fallback. No new admissible range claim",
    )
manifest = {
    "format": "cw3-original-pandas-inputs-v1",
    "handPacketSha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    "sourceCommit": packet["sourceCommit"],
    "entries": entries,
    "evaluatorsCalled": 0,
    "duplicateExecutionPolicy": "First source result directory must not exist",
}
(ROOT / "_generated" / "input-index.json").write_text(json.dumps(manifest, indent=2) + "\n")
print(
    json.dumps(
        {
            "inputs": len(entries),
            "rules": sorted({v["sourceRuleId"] for v in entries}),
            "evaluatorsCalled": 0,
        }
    )
)
