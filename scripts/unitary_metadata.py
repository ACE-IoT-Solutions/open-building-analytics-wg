"""Read-only unitary metadata, presentation and fixture validation; no evaluator."""

import csv
import json
import math
import re
from datetime import datetime
from typing import Any, cast

import jsonschema
import referencing

POLICY = "oba-g36-fcu-sz-60s-v1"
KINDS = {"healthy", "fault", "boundary", "missing", "gate_off", "gap", "irregular"}


def definition(card, root):
    registry = json.loads((root / "spec/unitary/registry.json").read_text())
    return next((r for r in registry["rules"] if r["cardId"] == card["id"]), None)


def schema_errors(root, name, value):
    schemas = [json.loads(p.read_text()) for p in (root / "spec").glob("*.schema.json")]
    registry = referencing.Registry().with_resources(
        (s["$id"], referencing.Resource.from_contents(s)) for s in schemas if "$id" in s
    )
    schema = json.loads((root / "spec" / name).read_text())
    validator_class = cast(Any, jsonschema.validators.validator_for(schema))
    validator = validator_class(schema, registry=registry)
    return [
        f"/{'/'.join(map(str, e.absolute_path))}: {e.message}" for e in validator.iter_errors(value)
    ]


def symbol_tex(key, card):
    if key.endswith("mean"):
        base = key.removesuffix("mean")
        if len(base) > 1:
            base = r"T_{\mathrm{" + base + "}}"
        return r"\overline{" + base + "}"
    if key in {"SP", "CSP"}:
        suffix = (
            "cool" if key == "CSP" else "heat/econ" if card["family"] == "g36.szvav" else "supply"
        )
        return r"T_{\mathrm{sp," + suffix + "}}"
    if key in {"H", "C"}:
        return key + r"_{\mathrm{current}}"
    if key.startswith("e"):
        return r"e_{\mathrm{" + key[1:] + "}}"
    return {
        "transitions": r"N_{\mathrm{changes}}",
        "maxTransitions": r"N_{\max}",
        "fanRise": r"\Delta T_{\mathrm{fan}}",
        "includedFanRise": r"\Delta T_{\mathrm{fan,included}}",
        "fullCommand": r"u_{\mathrm{full}}",
        "minimumSeparationK": r"\Delta T_{\min}",
        "flowErrorPercentagePoints": r"e_{\mathrm{fraction}}",
        "selectedOutdoorFraction": r"f_{\mathrm{selected}}",
        "minimumOutdoorFraction": r"f_{\mathrm{min}}",
    }[key]


def expression_tex(expression, card):
    """Render a symbolic expression only; never evaluate numerical operands."""
    if "unitaryOperand" in expression:
        return symbol_tex(expression["unitaryOperand"], card)
    operator = expression["op"]
    children = [expression_tex(child, card) for child in expression["args"]]
    if operator == "assessWhen":
        return (
            r"\begin{cases}"
            + children[1]
            + r", & "
            + children[0]
            + r" = \mathrm{true} \\ \mathrm{unknown}, & \mathrm{otherwise} \end{cases}"
        )
    if operator == "abs":
        return r"\left|" + children[0] + r"\right|"
    if operator == "sqrt":
        return r"\sqrt{" + children[0] + "}"
    if operator in {"min", "max"}:
        return "\\" + operator + r"\left(" + ", ".join(children) + r"\right)"
    if operator == "div":
        return r"\frac{" + children[0] + "}{" + children[1] + "}"
    token = {
        "add": "+",
        "sub": "-",
        "mul": r"\cdot",
        "lt": "<",
        "lte": r"\le",
        "gt": ">",
        "gte": r"\ge",
        "and": r"\land",
        "or": r"\lor",
    }[operator]
    return r"\left(" + f" {token} ".join(children) + r"\right)"


def presentation(card, root) -> dict[str, Any]:
    """Check a closed presentation operator namespace without executing its AST."""
    rule = definition(card, root)
    errors, nodes, edges = [], [], []
    if rule is None:
        return {"errors": ["Unknown unitary condition"], "graph": None, "latex": None}
    operands = rule["operands"]

    def walk(expr):
        index = f"u{len(nodes)}"
        if "unitaryOperand" in expr:
            key = expr["unitaryOperand"]
            item = operands.get(key)
            if item is None:
                errors.append(f"Unknown unitary operand {key}")
                unit = "invalid"
                label = key
            else:
                unit = item["unit"]
                label = f"{key} ({item['stage']})"
            nodes.append({"id": index, "label": label})
            return index, unit
        operator = expr["op"]
        nodes.append(
            {
                "id": index,
                "label": "Eligibility true? Otherwise unassessed"
                if operator == "assessWhen"
                else operator,
            }
        )
        children = [walk(x) for x in expr["args"]]
        edges.extend({"from": child, "to": index} for child, _ in children)
        units = [unit for _, unit in children]
        unit = "invalid"
        if operator in {"and", "or", "assessWhen"}:
            if units != ["boolean", "boolean"]:
                errors.append(f"{operator} requires Boolean branches")
            unit = "boolean"
        elif operator in {"lt", "lte", "gt", "gte"}:
            if units[0] != units[1]:
                errors.append(f"{operator} compares unlike units {units}")
            unit = "boolean"
        elif operator in {"min", "max"}:
            if units[0] != units[1]:
                errors.append(f"{operator} requires like units")
            unit = units[0]
        elif operator in {"add", "sub"}:
            if units == ["°C", "°C"] and operator == "sub":
                unit = "K"
            elif units in (["°C", "K"], ["K", "°C"]) and operator == "add":
                unit = "°C"
            elif units == ["°C", "K"] and operator == "sub":
                unit = "°C"
            elif units[0] == units[1] and units[0] != "°C":
                unit = units[0]
            else:
                errors.append(f"{operator} has invalid units {units}")
        elif operator == "mul" and units == ["K", "K"]:
            unit = "K²"
        elif operator == "abs":
            unit = units[0]
        elif operator == "sqrt" and units == ["K²"]:
            unit = "K"
        else:
            errors.append(f"Unsupported unitary operator/unit combination {operator}: {units}")
        return index, unit

    _, unit = walk(card["logic"]["expression"])
    if unit != "boolean":
        errors.append("Unitary fault expression must be Boolean")
    return {
        "expressible": False,
        "reason": "No reviewed CDL mapping exists for the separate unitary classifier, branch-local readiness and alarm-only suppression policy.",
        "errors": errors,
        "latex": expression_tex(card["logic"]["expression"], card),
        "latexMatches": expression_tex(card["logic"]["expression"], card) == card["math"]["latex"],
        "graph": {"nodes": nodes, "edges": edges},
    }


def clock_error(rows):
    """Validate supplied exact 60-second clock shape, without synthesizing samples."""
    previous: datetime | None = None
    for index, row in enumerate(rows):
        token = row.get("timestamp_utc", "")
        try:
            if not re.fullmatch(
                r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z", token
            ):
                return index
            current = datetime.fromisoformat(token.replace("Z", "+00:00"))
            if previous is not None:
                elapsed = current - previous
                microseconds = (elapsed.days * 86400 + elapsed.seconds) * 1_000_000
                microseconds += elapsed.microseconds
                if microseconds <= 0 or microseconds % 60_000_000:
                    return index
            previous = current
        except (ValueError, TypeError):
            return index
    return None


def binding_errors(root, binding, rule=None):
    errors = []

    def finite(value, path):
        if isinstance(value, dict):
            for key, child in value.items():
                finite(child, f"{path}/{key}")
        elif isinstance(value, list):
            for index, child in enumerate(value):
                finite(child, f"{path}/{index}")
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            try:
                known = math.isfinite(float(value))
            except (OverflowError, ValueError):
                known = False
            if not known:
                errors.append(f"{path}: static numeric binding must be finite binary64")

    finite(binding, "")
    errors.extend(schema_errors(root, "unitary-binding.schema.json", binding))
    if errors:
        return errors
    if rule is not None:
        family = rule["pipeline"]["unitary"]["family"]
        if binding["family"] != family:
            errors.append("Binding family differs from the card's unitary family")
        if rule["cardId"] == "g36.szvav.fc06":
            if binding.get("method") not in {"thermalRatio", "airflowStation"}:
                errors.append("FC06 requires an explicit thermalRatio or airflowStation method")
            if any(key not in binding for key in ("totalFlow", "activeMinimumDemand")):
                errors.append("FC06 requires explicit total-flow and active-minimum bindings")
        elif binding.get("method") is not None:
            errors.append("A fraction method applies only to single-zone condition 6")
    for name in ("heating", "cooling"):
        if binding[f"{name}Installed"] != binding["coils"][name]["installed"]:
            errors.append(f"Inconsistent {name} installed declaration")
    geometry = binding.get("temperatureGeometry")
    if geometry and not geometry["pairIncludesFan"] and geometry["includedFanRiseK"] != 0:
        errors.append("Outside-pair fan rise must be zero")
    return errors


def structural_unavailable(rule, binding):
    return any(binding.get(key) is False for key in rule["structuralRequirements"])


def bound_columns(rule, binding):
    """Declared fixture columns, with structural/method qualifiers kept explicit."""
    if structural_unavailable(rule, binding):
        return set()
    required = {
        binding["proof"]["column"],
        binding["operatorSuppression"]["column"],
        binding["servedGroups"]["latestModeChangedColumn"],
    }
    required.update(c["commandColumn"] for c in binding["coils"].values() if c["installed"])
    topology = binding.get("outdoorTopology")
    if topology:
        required.update([topology["damperColumn"], topology["minimumEndpoint"]["column"]])
    for operand in rule["operands"].values():
        symbol = operand.get("columnSymbol")
        if symbol and not (symbol == "M" and binding.get("MATInstalled") is False):
            required.add(symbol)
    if rule["cardId"] == "g36.szvav.fc06":
        required.add(binding["activeMinimumDemand"]["column"])
        flow = binding["totalFlow"]
        if flow["source"] == "measured":
            required.add(flow["column"])
        else:
            required.add(flow["fanSpeedColumn"])
            if "column" in flow["MaxCoolSpeed"]:
                required.add(flow["MaxCoolSpeed"]["column"])
        if binding["method"] == "airflowStation":
            required.add(binding["outdoorFlowStation"]["column"])
    return required


def validate_unitary(path, root):
    card = json.loads(path.read_text())
    errors = []
    rule = definition(card, root)
    if rule is None:
        return ["Unknown unitary card ID"]
    for key in ("pipeline", "roles", "parameters", "logic", "math"):
        if card[key] != rule[key]:
            errors.append(f"Immutable unitary {key} differs from reviewed registry")
    if list(map(str, rule["allowedStates"])) != card["applicability"]["operatingStates"]:
        errors.append("Unitary applicability differs from registered states")
    if card["status"] != "draft":
        errors.append("Unitary metadata must remain draft until native admission")
    for language, capability in card["implementations"].items():
        if capability["status"] != "not_implemented" or capability["path"] is not None:
            errors.append(f"{language}: no unitary capability has been admitted")
        if language != "cdl" and (
            capability["expressible"] is not True or capability["reason"] is not None
        ):
            errors.append(f"{language}: implementation absence is not an expressibility limitation")
        if language == "cdl" and (
            capability["expressible"] is not False or not capability["reason"]
        ):
            errors.append("CDL requires its specific unadmitted-policy mapping limitation")
    sources = {x["id"] for x in json.loads((root / "spec/sources.json").read_text())["sources"]}
    roles = {
        x["name"]: x for x in json.loads((root / "spec/roles/oba-roles.json").read_text())["roles"]
    }
    for source in card["sources"]:
        if source["id"] not in sources:
            errors.append(f"Unknown source {source['id']}")
    for item in card["roles"]["required"] + card["roles"]["optional"]:
        known = roles.get(item["name"])
        if known is None or any(
            item.get(k) != known.get(k) for k in ("quantityKind", "unit", "allowedValues")
        ):
            errors.append(f"Unregistered unitary role contract {item['name']}")
    for p in card["parameters"]:
        if p["defaultSource"] not in sources:
            errors.append(f"Unknown parameter source {p['defaultSource']}")
        if p["default"] is None:
            if p.get("commissioningRequired") is not True:
                errors.append(f"{p['name']}: missing commissioned allowance")
        elif not p["min"] <= p["default"] <= p["max"]:
            errors.append(f"{p['name']}: default outside bounds")
    result = presentation(card, root)
    errors.extend(result["errors"])
    for figure in card["figures"]:
        target = path.parent / figure["path"]
        if not target.is_file():
            errors.append(f"Missing figure {figure['path']}")
        elif figure["kind"] == "logic" and json.loads(target.read_text()) != result:
            errors.append("Stale unitary logic presentation")
    kinds, ids = set(), set()
    params = {p["name"]: p for p in card["parameters"]}
    for case_path in sorted(path.parent.glob("vectors/*/case.json")):
        case = json.loads(case_path.read_text())
        expected = json.loads((case_path.parent / "expected.json").read_text())
        label = f"{case_path.parent.name}: "
        shape_errors = schema_errors(root, "unitary-vector-case.schema.json", case)
        shape_errors.extend(schema_errors(root, "unitary-vector-expected.schema.json", expected))
        if shape_errors:
            errors.extend(label + error for error in shape_errors)
            continue
        kinds.add(case["kind"])
        if case["id"] in ids or case["id"] != case_path.parent.name:
            errors.append(label + "Duplicate or inconsistent case ID")
        ids.add(case["id"])
        with (case_path.parent / "input.csv").open() as stream:
            reader = csv.DictReader(stream)
            rows = list(reader)
            headers = reader.fieldnames or []
        b_errors = binding_errors(root, case["unitaryBinding"], rule)
        c_error = clock_error(rows)
        if "error" in expected:
            code = expected["error"]["code"]
            if code == "invalid_configuration" and not b_errors:
                errors.append(label + "Refusal control has a valid binding")
            if code == "invalid_timestamp" and c_error is None:
                errors.append(label + "Refusal control has a valid clock")
            control = case.get("bindingControl")
            if control:
                positive = control["validBindingBeforeDelete"]
                if binding_errors(root, positive, rule):
                    errors.append(label + "Positive binding before isolated deletion is invalid")
                positive = json.loads(json.dumps(positive))
                del positive["totalFlow"]["designCoolingFlow"]
                if positive != case["unitaryBinding"]:
                    errors.append(label + "Refusal is not an isolated design-flow deletion")
            continue
        errors.extend(label + e for e in b_errors)
        if not b_errors and not bound_columns(rule, case["unitaryBinding"]).issubset(headers):
            errors.append(label + "Bound current/measurement column is absent")
        if len(headers) != len(set(headers)) or any(
            None in row or None in row.values() for row in rows
        ):
            errors.append(label + "Malformed CSV column shape")
        if not b_errors and not structural_unavailable(rule, case["unitaryBinding"]):
            if (
                card["id"] in {"g36.szvav.fc14", "g36.szvav.fc15"}
                and "referenceStations" not in case["unitaryBinding"]
            ):
                errors.append(label + "Explicit qualified reference-station binding required")
            if (
                card["id"] in {"g36.fcu.fc04", "g36.fcu.fc05"}
                and "temperatureGeometry" not in case["unitaryBinding"]
            ):
                errors.append(label + "Explicit own FCU return/supply geometry required")
        if c_error is not None:
            errors.append(label + "Unexpected invalid clock")
        for key in ("raw", "unsuppressedConfirmed", "confirmed"):
            if len(expected[key]) != len(rows):
                errors.append(label + f"{key} length differs from actual input")
        for raw, public, unsuppressed in zip(
            expected["raw"], expected["confirmed"], expected["unsuppressedConfirmed"], strict=True
        ):
            if (
                public is True
                and unsuppressed is not True
                or unsuppressed is True
                and raw is not True
            ):
                errors.append(label + "Confirmed truth lacks raw/unsuppressed evidence")
        summary = expected["summary"]
        if (
            not 0
            <= summary["faultSeconds"]
            <= summary["coveredSeconds"]
            <= summary["activeSeconds"]
        ):
            errors.append(label + "Invalid summary duration ordering")
        for key, value in case["params"].items():
            p = params.get(key)
            if p is None or not p["min"] <= value <= p["max"]:
                errors.append(label + f"Invalid parameter override {key}")
    if KINDS - kinds:
        errors.append(f"Missing S5 kinds {sorted(KINDS - kinds)}")
    if card["workedExample"] not in ids:
        errors.append("Worked example does not resolve")
    return errors


def validate_shared_clock(root):
    """Check the separate pre-authored null-clock refusal without running a rule."""
    base = root / "classifiers/unitary/vectors/null-original-clock"
    case = json.loads((base / "case.json").read_text())
    expected = json.loads((base / "expected.json").read_text())
    errors = schema_errors(root, "unitary-clock-case.schema.json", case)
    errors.extend(schema_errors(root, "unitary-vector-expected.schema.json", expected))
    if errors:
        return errors
    ticks = case["input"]["timestamps"]
    invalid = next((i for i, value in enumerate(ticks) if value is None), None)
    if expected != {"policyId": POLICY, "error": {"code": "invalid_timestamp", "row": invalid}}:
        return ["Shared null-clock refusal differs from its pre-authored input"]
    if invalid is None:
        return ["Shared null-clock control no longer contains a missing timestamp"]
    with (base / "input.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    if clock_error(rows) != invalid or len(rows) != len(ticks):
        return ["Shared clock CSV differs from its isolated hand-clock refusal"]
    return []
