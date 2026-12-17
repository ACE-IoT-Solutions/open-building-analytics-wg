"""Type-check and present rule logic; never generate a native implementation."""

import argparse
from dataclasses import dataclass
from fractions import Fraction
import json
import sys
from pathlib import Path
from typing import Any


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.source_profiles import ROOT as PROFILE_ROOT, definition, symbol_errors
from scripts.apar_profiles import definition as apar_definition, symbol_errors as apar_symbol_errors
from scripts.vpacc_profiles import validate_vpacc
from scripts.card_document import read_card

ARITY = {
    "add": (2, None),
    "sub": (2, 2),
    "mul": (2, None),
    "div": (2, 2),
    "abs": (1, 1),
    "min": (2, None),
    "max": (2, None),
    "sqrt": (1, 1),
    "lt": (2, 2),
    "lte": (2, 2),
    "gt": (2, 2),
    "gte": (2, 2),
    "eq": (2, 2),
    "and": (2, None),
    "or": (2, None),
    "not": (1, 1),
    "isNull": (1, 1),
    "countTransitions": (2, 2),
    "rollingRange": (2, 2),
    "rollingMean": (2, 2),
    "rollingStd": (2, 2),
    "delta": (1, 1),
    "rateOfChange": (1, 1),
    "cusum": (3, 3),
    "startsPerWindow": (2, 2),
    "heldFor": (2, 2),
}
COMPARISONS = {"lt": "<", "lte": r"\le", "gt": ">", "gte": r"\ge", "eq": "="}
INFIX = {
    **COMPARISONS,
    "add": "+",
    "sub": "-",
    "mul": r"\cdot",
    "div": "/",
    "and": r"\land",
    "or": r"\lor",
}


@dataclass(frozen=True)
class _Dimension:
    # Unit names are opaque atoms: do not parse '/' inside canonical role units.
    factors: tuple[tuple[str, Fraction], ...]

    def __str__(self):
        return (
            "*".join(name if power == 1 else f"{name}^({power})" for name, power in self.factors)
            or "ratio"
        )


def _compose(types, powers):
    """Canonical dimensional exponents; this never evaluates a numeric expression."""
    factors: dict[str, Fraction] = {}
    for kind, power in zip(types, powers):
        if isinstance(kind, _Dimension):
            for name, exponent in kind.factors:
                factors[name] = factors.get(name, Fraction(0)) + exponent * power
    return _Dimension(tuple(sorted((name, power) for name, power in factors.items() if power)))


def dimension(unit):
    name = {
        "%": "ratio",
        "1": "ratio",
        "K": "temperature",
        "°C": "temperature",
        "degC": "temperature",
        "Pa": "pressure",
        "s": "time",
    }.get(unit, unit)
    return _Dimension(()) if name == "ratio" else _Dimension(((name, Fraction(1)),))


def _expression(card, expression, root=PROFILE_ROOT) -> dict[str, Any]:
    """Return independently checkable presentation and error detail for one card."""
    roles = {
        r["name"]: dimension(r["unit"])
        for r in card["roles"]["required"] + card["roles"]["optional"]
    }
    parameters = {p["name"]: dimension(p["unit"]) for p in card["parameters"]}
    nodes, edges, errors = [], [], []
    window_roles = {w["role"] for w in card["pipeline"].get("smoothing", {}).get("windows", [])}
    try:
        source = definition(card, root)
    except (OSError, ValueError, KeyError) as error:
        errors.append(str(error))
        source = None
    operands = source["operands"] if source else {}
    if source:
        errors.extend(symbol_errors(card))
    qualified_symbols = {}
    for symbol in card["math"]["symbols"]:
        if "stage" not in symbol:
            continue
        key = (symbol.get("role"), symbol["stage"])
        if key in qualified_symbols:
            errors.append(f"ambiguous qualified symbol: {key[0]} [{key[1]}]")
        qualified_symbols[key] = symbol["symbol"]

    try:
        apar = apar_definition(card, root)
    except (OSError, ValueError, KeyError) as error:
        errors.append(str(error))
        apar = None
    if apar:
        errors.extend(apar_symbol_errors(card))

    def walk(expr):
        index = len(nodes)
        node_id = f"n{index}"
        nodes.append({"id": node_id, "label": ""})
        if "aparOperand" in expr:
            name = expr["aparOperand"]
            operand = apar["operands"].get(name) if apar else None
            symbol = next(
                (s for s in card["math"]["symbols"] if s.get("aparOperand") == name), None
            )
            if operand is None or symbol is None:
                errors.append(f"undeclared APAR operand/symbol: {name}")
            stage = operand.get("stage", "unknown") if operand else "unknown"
            nodes[index]["label"] = name + f" [APAR {stage}]"
            return (
                dimension(operand["unit"]) if operand else "unknown",
                symbol["symbol"] if symbol else name,
                node_id,
            )
        if "sourceOperand" in expr:
            name = expr["sourceOperand"]
            operand = operands.get(name)
            symbol = next(
                (s for s in card["math"]["symbols"] if s.get("sourceOperand") == name), None
            )
            if operand is None or symbol is None:
                errors.append(f"undeclared source operand/symbol: {name}")
            stage = "derived" if operand and operand.get("kind") == "derived" else "wire"
            nodes[index]["label"] = name + f" [source {stage}]"
            return (
                dimension(operand["unit"]) if operand else "unknown",
                symbol["symbol"] if symbol else name,
                node_id,
            )
        if "role" in expr or "parameter" in expr:
            key = "role" if "role" in expr else "parameter"
            name = expr[key]
            mapping = roles if key == "role" else parameters
            if name not in mapping:
                errors.append(f"undeclared {key}: {name}")
            stage = expr.get("stage")
            text = name.replace("_", r"\_")
            if key == "parameter" and (qualified_symbols or "inputEligibility" in card["pipeline"]):
                text = next(
                    (
                        symbol["symbol"]
                        for symbol in card["math"]["symbols"]
                        if symbol.get("parameter") == name
                    ),
                    text,
                )
            if (
                stage is None
                and key == "role"
                and any(role == name for role, _ in qualified_symbols)
            ):
                errors.append(f"ambiguous unstaged role: {name}")
            if stage is not None:
                if key != "role" or stage not in {"current", "processed"}:
                    errors.append(f"unsupported stage reference: {name} [{stage}]")
                if stage == "processed" and name not in window_roles:
                    errors.append(f"processed role has no declared window: {name}")
                symbol = qualified_symbols.get((name, stage))
                if symbol is None:
                    errors.append(f"missing qualified symbol: {name} [{stage}]")
                else:
                    text = symbol
            nodes[index]["label"] = name + (f" [{stage}]" if stage is not None else "")
            return mapping.get(name, "unknown"), text, node_id
        if "constant" in expr:
            value = expr["constant"]
            nodes[index]["label"] = str(value)
            return ("boolean" if isinstance(value, bool) else "constant"), str(value), node_id
        op, args = expr["op"], expr["args"]
        nodes[index]["label"] = op
        if op not in ARITY:
            errors.append(f"unknown operator: {op}")
            return "unknown", op, node_id
        low, high = ARITY[op]
        if len(args) < low or (high is not None and len(args) > high):
            errors.append(f"{op}: invalid argument count {len(args)}")
        children = [walk(arg) for arg in args]
        for _, _, child in children:
            edges.append({"from": child, "to": node_id})
        types = [t for t, _, _ in children]
        texts = [s for _, s, _ in children]
        concrete = {t for t in types if t not in {"constant", "unknown"}}
        if op in {"and", "or", "not"}:
            if any(t != "boolean" for t in types):
                errors.append(f"{op}: boolean operands required")
            result = "boolean"
        elif op == "isNull":
            result = "boolean"
        elif op == "heldFor":
            if types != ["boolean", dimension("s")]:
                errors.append("heldFor requires boolean and duration in seconds")
            result = "boolean"
        elif op in {
            "countTransitions",
            "startsPerWindow",
            "rollingRange",
            "rollingMean",
            "rollingStd",
        }:
            if len(types) > 1 and types[1] not in {dimension("s"), "constant"}:
                errors.append(f"{op}: window must be seconds")
            if types and types[0] == "boolean" and op not in {"startsPerWindow"}:
                errors.append(f"{op}: numeric signal required")
            result = dimension("1") if op in {"countTransitions", "startsPerWindow"} else types[0]
        elif op == "cusum":
            if len(concrete) > 1 or "boolean" in concrete:
                errors.append("cusum requires compatible numeric operands")
            result = "boolean"
        else:
            if "boolean" in concrete:
                errors.append(f"{op}: numeric operands required")
            if op in set(COMPARISONS).union({"add", "sub", "min", "max"}) and len(concrete) > 1:
                errors.append(f"{op}: incompatible dimensions {sorted(map(str, concrete))}")
            result = "boolean" if op in COMPARISONS else next(iter(concrete), "constant")
            if op == "rateOfChange":
                result = _compose([types[0], dimension("s")], [1, -1])
            elif op == "mul":
                result = _compose(types, [1] * len(types))
            elif op == "div":
                result = _compose(types, [1, -1])
            elif op == "sqrt":
                result = _compose(types, [Fraction(1, 2)])
        if op in INFIX:
            latex = "(" + (" " + INFIX[op] + " ").join(texts) + ")"
        elif op == "sqrt":
            latex = r"\sqrt{" + ",".join(texts) + "}"
        elif op == "abs":
            latex = "|" + ",".join(texts) + "|"
        else:
            latex = r"\operatorname{" + op + "}(" + ",".join(texts) + ")"
        return result, latex, node_id

    result, latex, _ = walk(expression)
    if result != "boolean":
        errors.append(f"rule predicate must be boolean, got {result}")
    return {
        "expressible": True,
        "errors": errors,
        "latex": latex,
        "latexMatches": latex == card["math"]["latex"],
        "graph": {"nodes": nodes, "edges": edges},
    }


def analyse(card, root=PROFILE_ROOT) -> dict[str, Any]:
    """Present the fault predicate and optional independent eligibility gate."""
    if "aircx" in card["pipeline"]:
        from scripts.aircx_metadata import presentation

        return presentation(card, root)
    if "unitary" in card["pipeline"]:
        from scripts.unitary_metadata import presentation

        return presentation(card, root)
    logic = card["logic"]
    result: dict[str, Any]
    if logic["kind"] == "procedural":
        result = {
            "expressible": False,
            "reason": logic["cdlReason"],
            "errors": symbol_errors(card),
            "latex": None,
            "latexMatches": None,
            "graph": None,
        }
    else:
        result = _expression(card, logic["expression"], root)
    result["errors"].extend(validate_vpacc(card, root))
    eligibility = card["pipeline"].get("inputEligibility")
    try:
        apar = apar_definition(card, root)
    except (OSError, ValueError, KeyError) as error:
        if str(error) not in result["errors"]:
            result["errors"].append(str(error))
        apar = None
    if apar:
        eligibility = apar.get("inputEligibility")
    if eligibility is not None:
        gate = _expression(card, eligibility, root)
        result["errors"].extend(f"inputEligibility: {error}" for error in gate["errors"])
        result["eligibility"] = {"latex": gate["latex"], "graph": gate["graph"]}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("card", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = analyse(read_card(args.card))
    serialized = json.dumps(result, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(serialized)
    else:
        print(serialized)
    raise SystemExit(bool(result["errors"]))


if __name__ == "__main__":
    main()
