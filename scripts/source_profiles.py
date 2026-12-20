"""Read-only source-profile binding/type registry; never evaluate fault arithmetic."""

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PROFILE = "openfdd-postgres-16b34032-v1"


def definition(card, root=ROOT):
    selected = card["pipeline"].get("profile")
    if selected is None:
        return None
    if selected.get("id") != PROFILE:
        raise ValueError("Unknown source profile")
    registry = json.loads((root / f"spec/profiles/{PROFILE}/registry.json").read_text())
    for rule in registry["rules"]:
        if rule["sourceRuleId"] == selected.get("sourceRuleId"):
            return rule
    raise ValueError("Unknown exact source rule id; aliases do not select a profile")


def references(expression):
    """Traverse reference syntax only; no numerical values are calculated."""
    if isinstance(expression, dict):
        for key in ("role", "parameter", "sourceOperand"):
            if key in expression:
                yield key, expression[key]
        for argument in expression.get("args", []):
            yield from references(argument)


def symbol_errors(card):
    """Reject ambiguous source symbols without evaluating their operands."""
    errors, by_operand, by_text = [], {}, {}
    owners = {
        "sourceOperand": "profile",
        "aparOperand": "apar",
        "vpaccOperand": "vpacc",
        "aircxOperand": "aircx",
        "unitaryOperand": "unitary",
        "economizerOperand": "economizerScreening",
    }
    for entry in card["math"]["symbols"]:
        for field, pipeline in owners.items():
            if field in entry and pipeline not in card["pipeline"]:
                errors.append(f"{field} requires its explicit {pipeline} pipeline")
        operand = entry.get("sourceOperand")
        if operand is None:
            continue
        text = entry["symbol"]
        if operand in by_operand and by_operand[operand] != text:
            errors.append(f"Conflicting source operand symbol: {operand}")
        if text in by_text and by_text[text] != operand:
            errors.append(f"Ambiguous source symbol text: {text}")
        by_operand[operand], by_text[text] = text, operand
    return errors


def validate_profile(card, root=ROOT):
    errors = []
    try:
        rule = definition(card, root)
    except (OSError, ValueError, KeyError) as error:
        return [str(error)]
    if rule is None:
        for key, _ in references(card["logic"].get("expression", {})):
            if key == "sourceOperand":
                errors.append("Source operands require an explicit source-profile pipeline")
        if any("sourceOperand" in symbol for symbol in card["math"]["symbols"]):
            errors.append("Source symbols require an explicit source-profile pipeline")
        return errors
    if card["id"] != rule["cardId"] or card["family"] != "openfdd":
        errors.append("Source profile does not match card identity/family")
    for kind, field in (("required", "requiredColumns"), ("optional", "optionalColumns")):
        if {r["name"] for r in card["roles"][kind]} != set(rule[field]):
            errors.append(f"Source {kind} column bindings differ from immutable profile")
    parameters = {p["name"]: p for p in card["parameters"]}
    if set(parameters) != set(rule["parameters"]):
        errors.append("Source parameter bindings differ from immutable profile")
    for name, parameter in parameters.items():
        expected = rule["parameters"].get(name)
        if expected is None:
            continue
        if parameter["unit"] != expected["canonicalUnit"]:
            errors.append(f"Source canonical parameter unit mismatch: {name}")
        for field in ("default", "min", "max"):
            if parameter[field] != expected["canonical" + field.capitalize()]:
                errors.append(f"Source canonical parameter {field} mismatch: {name}")
    errors.extend(symbol_errors(card))
    symbols: dict[str, Any] = {}
    for symbol in card["math"]["symbols"]:
        name = symbol.get("sourceOperand")
        if name is None:
            continue
        if "role" in symbol or "parameter" in symbol or "stage" in symbol:
            errors.append("Source symbol cannot mix canonical role/parameter/stage bindings")
        symbols[name] = symbol
        operand = rule["operands"].get(name)
        if operand is None or symbol["unit"] != operand["unit"]:
            errors.append(f"Unknown source symbol or incorrect wire unit: {name}")
    if card["logic"]["kind"] == "expression":
        if rule["sourceRuleId"] == "FC4":
            errors.append("FC4 requires its numbered retrospective procedural presentation")
        for key, name in references(card["logic"]["expression"]):
            if key != "sourceOperand":
                errors.append("Source predicate variables must use declared source operands")
            elif name not in rule["operands"] or name not in symbols:
                errors.append(f"Undeclared source operand/symbol: {name}")
    elif rule["sourceRuleId"] != "FC4":
        errors.append("Only source FC4 uses procedural presentation in this profile")
    return errors
