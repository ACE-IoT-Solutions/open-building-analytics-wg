"""Validate APAR metadata bindings; never execute a classifier, filter or predicate."""

import json
import math
from pathlib import Path

from scripts.apar_axon_custody import NOTES as AXON_NOTES, PATH as AXON_PATH
from scripts.apar_sql_custody import IDS as SQL_IDS, NOTES as SQL_NOTES, query_path

ROOT = Path(__file__).resolve().parents[1]
POLICY = "oba-apar-table-v1"
CLASSIFIER = "oba-apar-context-v1"


def definition(card, root=ROOT):
    selected = card["pipeline"].get("apar")
    if selected is None:
        return None
    if type(selected) is not dict or selected.get("policyId") != POLICY:
        raise ValueError("Unknown APAR assessment policy")
    if type(selected.get("ruleNumber")) is not int:
        raise ValueError("APAR rule number must be an exact integer")
    registry = json.loads((root / "spec/apar/registry.json").read_text())
    for rule in registry["rules"]:
        if rule["ruleNumber"] == selected.get("ruleNumber"):
            return rule
    raise ValueError("Unknown APAR rule number")


def references(expression):
    if isinstance(expression, dict):
        for key in ("role", "parameter", "sourceOperand", "aparOperand"):
            if key in expression:
                yield key, expression[key]
        for arg in expression.get("args", []):
            yield from references(arg)


def symbol_errors(card):
    errors, operands, texts = [], {}, {}
    for symbol in card["math"]["symbols"]:
        name = symbol.get("aparOperand")
        if name is None:
            continue
        text = symbol["symbol"]
        if name in operands and operands[name] != text:
            errors.append(f"Conflicting APAR symbol: {name}")
        if text in texts and texts[text] != name:
            errors.append(f"Ambiguous APAR symbol text: {text}")
        operands[name], texts[text] = text, name
    return errors


def validate_apar(card, root=ROOT):
    sql_errors = sql_capability_errors(card, root)
    try:
        rule = definition(card, root)
    except (OSError, ValueError, KeyError) as error:
        return [str(error)]
    if rule is None:
        if sql_errors:
            return sql_errors
        implementations = card.get("implementations")
        target = implementations.get("axon") if isinstance(implementations, dict) else None
        if isinstance(target, dict) and target.get("path") == AXON_PATH:
            return ["APAR Axon path requires its exact APAR pipeline"]
        if any(k == "aparOperand" for k, _ in references(card["logic"].get("expression", {}))):
            return ["APAR operands require an explicit APAR pipeline"]
        if any("aparOperand" in s for s in card["math"]["symbols"]):
            return ["APAR symbols require an explicit APAR pipeline"]
        return []
    errors = symbol_errors(card) + axon_capability_errors(card, root) + sql_errors
    if card["id"] != rule["cardId"] or card["family"] != "apar":
        errors.append("APAR identity/family differs from the rule registry")
    if {r["name"] for r in card["roles"]["required"]} != set(rule["requiredRoles"]):
        errors.append("APAR required roles differ from the rule registry")
    if card["roles"]["optional"]:
        errors.append("APAR optional roles must not imply unbound fallback")
    if {p["name"] for p in card["parameters"]} != set(rule["parameters"]):
        errors.append("APAR parameters differ from the rule registry")
    if card["applicability"]["operatingStates"] != [str(x) for x in rule["allowedModes"]]:
        errors.append("APAR applicable modes differ from the rule registry")
    for parameter in card["parameters"]:
        expected = rule["parameterDefinitions"].get(parameter["name"])
        if expected and any(parameter[k] != value for k, value in expected.items()):
            errors.append(f"APAR parameter metadata differs from policy: {parameter['name']}")
    symbols = {s["aparOperand"]: s for s in card["math"]["symbols"] if "aparOperand" in s}
    for name, symbol in symbols.items():
        if set(symbol) & {"role", "parameter", "stage", "sourceOperand"}:
            errors.append("APAR symbols cannot mix other binding families")
        if name not in rule["operands"] or symbol["unit"] != rule["operands"][name]["unit"]:
            errors.append(f"Unknown APAR operand or incorrect unit: {name}")
    if card["logic"] != rule["logic"]:
        errors.append("APAR displayed expression differs from the frozen symbolic registry")
    for key, name in references(card["logic"].get("expression", {})):
        if key != "aparOperand" or name not in symbols:
            errors.append(f"Undeclared or cross-family APAR operand: {name}")
    return errors


def axon_capability_errors(card, root):
    """Closed native metadata only; no classifier, clock or scientific execution."""
    implementations = card.get("implementations")
    target = implementations.get("axon") if isinstance(implementations, dict) else None
    if (
        type(target) is not dict
        or not {"status", "path", "notes", "expressible", "reason"} <= target.keys()
    ):
        return ["APAR Axon capability metadata is incomplete"]
    status, path = target["status"], target["path"]
    if status == "not_implemented" and path is None:
        return []
    if (
        type(status) is not str
        or status not in {"implemented", "verified"}
        or type(path) is not str
        or path != AXON_PATH
        or target["expressible"] is not True
        or target["reason"] is not None
        or type(target["notes"]) is not str
        or target["notes"] != AXON_NOTES
        or not (root / AXON_PATH).is_file()
    ):
        return ["APAR Axon capability requires the exact reviewed native declaration"]
    return []


def sql_capability_errors(card, root=ROOT):
    """Exact declared SQL path/identity policy; never open data or a backend."""
    implementations = card.get("implementations")
    target = implementations.get("sql") if type(implementations) is dict else None
    if type(target) is not dict:
        return ["APAR SQL capability must be an object"] if card.get("family") == "apar" else []
    path = target.get("path")
    is_path = type(path) is str and path.startswith("packages/sql/apar/")
    pipeline = card.get("pipeline")
    selected = pipeline.get("apar") if type(pipeline) is dict else None
    if selected is None:
        return ["APAR SQL path requires its exact APAR pipeline"] if is_path else []
    if target.get("status") == "not_implemented":
        return [] if path is None else ["Unavailable APAR SQL capability must have null path"]
    identifier = card.get("id")
    if type(identifier) is not str or identifier not in SQL_IDS:
        return ["APAR SQL requires its exact28 registered identities"]
    number = int(identifier.removeprefix("apar.r"))
    if (
        card.get("family") != "apar"
        or type(selected) is not dict
        or type(selected.get("ruleNumber")) is not int
        or selected != {"policyId": POLICY, "ruleNumber": number}
        or type(target.get("status")) is not str
        or target.get("status") not in {"implemented", "verified"}
        or path != query_path(number)
        or target.get("expressible") is not True
        or target.get("reason") is not None
        or target.get("notes") != SQL_NOTES
        or not (root / query_path(number)).is_file()
    ):
        return ["APAR SQL capability requires the exact reviewed native declaration"]
    return []


def validate_case_binding(card, case):
    """Check declarative case bindings/configuration only, never row arithmetic."""
    binding = case.get("aparBinding")
    if "apar" not in card["pipeline"]:
        return ["Non-APAR case cannot carry APAR binding"] if binding else []
    if binding is None:
        return ["APAR case requires explicit binding"]
    parameters = {p["name"]: p["default"] for p in card["parameters"]}
    parameters.update(case["params"])
    expected = {
        "heating": parameters["heatingTolerance"],
        "cooling": parameters["coolingTolerance"],
        "mixing": parameters["damperTolerance"],
    }
    errors = []
    for key, value in binding["tolerances"].items():
        if not _finite_number(value):
            errors.append(f"Classification tolerance must be finite numeric: {key}")
    for owner in (binding["commands"], binding["mode"]):
        endpoint = owner.get("minimumMixingCommand", {})
        if "constant" in endpoint and not _finite_number(endpoint["constant"]):
            errors.append("Constant mixing endpoint must be finite numeric")
    if binding["tolerances"] != expected:
        errors.append("Binding tolerances differ from resolved evaluation parameters")
    mode = binding["mode"]
    if mode["kind"] == "supplied" and mode["provenance"]["tolerances"] != expected:
        errors.append("Supplied classifier tolerances differ from evaluation parameters")
    required = {r["name"] for r in card["roles"]["required"]}
    commands = binding["commands"]
    if mode["kind"] == "derived":
        for key, source in commands.items():
            if mode.get(key) != source:
                errors.append(f"Derived classifier/predicate binding mismatch: {key}")
    for role, key in (
        ("heating_valve_position_command", "heatingColumn"),
        ("cooling_valve_position_command", "coolingColumn"),
        ("outdoor_air_intake_damper_position_command", "mixingColumn"),
    ):
        if role in required and commands.get(key) != role:
            errors.append(f"Missing explicit predicate command binding: {role}")
    if "outdoor_air_intake_damper_position_command" in required:
        endpoint = commands.get("minimumMixingCommand", {})
        if "constant" not in endpoint and endpoint != {
            "column": "effective_minimum_mixing_command_position"
        }:
            errors.append("Missing explicit current mixing-minimum endpoint binding")
    return errors


def _finite_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False
