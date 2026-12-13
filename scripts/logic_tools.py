"""Type-check and present rule logic; never generate a native implementation."""

import argparse
import json
from pathlib import Path
from typing import Any

import yaml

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


def dimension(unit):
    return {
        "%": "ratio",
        "1": "ratio",
        "K": "temperature",
        "°C": "temperature",
        "degC": "temperature",
        "Pa": "pressure",
        "s": "time",
    }.get(unit, unit)


def analyse(card) -> dict[str, Any]:
    """Return independently checkable presentation and error detail for one card."""
    logic = card["logic"]
    if logic["kind"] == "procedural":
        return {
            "expressible": False,
            "reason": logic["cdlReason"],
            "errors": [],
            "latex": None,
            "latexMatches": None,
            "graph": None,
        }
    roles = {
        r["name"]: dimension(r["unit"])
        for r in card["roles"]["required"] + card["roles"]["optional"]
    }
    parameters = {p["name"]: dimension(p["unit"]) for p in card["parameters"]}
    nodes, edges, errors = [], [], []

    def walk(expr):
        index = len(nodes)
        node_id = f"n{index}"
        nodes.append({"id": node_id, "label": ""})
        if "role" in expr or "parameter" in expr:
            key = "role" if "role" in expr else "parameter"
            name = expr[key]
            mapping = roles if key == "role" else parameters
            if name not in mapping:
                errors.append(f"undeclared {key}: {name}")
            nodes[index]["label"] = name
            return mapping.get(name, "unknown"), name.replace("_", r"\_"), node_id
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
            if types != ["boolean", "time"]:
                errors.append("heldFor requires boolean and duration in seconds")
            result = "boolean"
        elif op in {
            "countTransitions",
            "startsPerWindow",
            "rollingRange",
            "rollingMean",
            "rollingStd",
        }:
            if len(types) > 1 and types[1] not in {"time", "constant"}:
                errors.append(f"{op}: window must be seconds")
            if types and types[0] == "boolean" and op not in {"startsPerWindow"}:
                errors.append(f"{op}: numeric signal required")
            result = "ratio" if op in {"countTransitions", "startsPerWindow"} else types[0]
        elif op == "cusum":
            if len(concrete) > 1 or "boolean" in concrete:
                errors.append("cusum requires compatible numeric operands")
            result = "boolean"
        else:
            if "boolean" in concrete:
                errors.append(f"{op}: numeric operands required")
            if op in set(COMPARISONS).union({"add", "sub", "min", "max"}) and len(concrete) > 1:
                errors.append(f"{op}: incompatible dimensions {sorted(concrete)}")
            result = "boolean" if op in COMPARISONS else next(iter(concrete), "constant")
            if op == "rateOfChange":
                result += "/time"
            if op in {"mul", "div"} and len(concrete) > 1:
                result = ("*" if op == "mul" else "/").join(types)
        if op in INFIX:
            latex = "(" + (" " + INFIX[op] + " ").join(texts) + ")"
        elif op == "sqrt":
            latex = r"\sqrt{" + ",".join(texts) + "}"
        elif op == "abs":
            latex = "|" + ",".join(texts) + "|"
        else:
            latex = r"\operatorname{" + op + "}(" + ",".join(texts) + ")"
        return result, latex, node_id

    result, latex, _ = walk(logic["expression"])
    if result != "boolean":
        errors.append(f"rule predicate must be boolean, got {result}")
    return {
        "expressible": True,
        "errors": errors,
        "latex": latex,
        "latexMatches": latex == card["math"]["latex"],
        "graph": {"nodes": nodes, "edges": edges},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("card", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = analyse(yaml.safe_load(args.card.read_text()))
    serialized = json.dumps(result, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(serialized)
    else:
        print(serialized)
    raise SystemExit(bool(result["errors"]))


if __name__ == "__main__":
    main()
