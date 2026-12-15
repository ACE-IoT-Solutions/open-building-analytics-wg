"""Immutable packaged declarative defaults and handwritten parameter resolution."""

from importlib.resources import files
import json

from ._binding import finite
from ._errors import Refusal, pointer
from ._numbers import ArithmeticUnavailable, forward, inverse


def read_data(name: str) -> dict:
    return json.loads(files(__package__).joinpath(name).read_text(encoding="utf-8"))


def associated_target(condition: str) -> tuple[str, str] | None:
    leaf = condition.rsplit(".", 1)[1]
    if condition.startswith("aircx.air."):
        if leaf in {"low-sat", "high-sat", "no-sat-target-reset"}:
            return "supplyTemperatureTarget", "supplyTemperature"
        if leaf in {"low-duct-pressure", "high-duct-pressure", "no-pressure-target-reset"}:
            return "ductPressureTarget", "ductPressure"
    if condition.startswith("aircx.hw."):
        if leaf in {"high-loop-pressure", "no-loop-pressure-target-reset"}:
            return "loopPressureTarget", "loopPressure"
        return "supplyWaterTemperatureTarget", "supplyWaterTemperature"
    return None


def resolve(condition: str, binding: dict, overrides: object) -> tuple[dict, dict, dict]:
    spec = read_data("_condition_data.json")[condition]
    definitions = read_data("_parameter_data.json")
    names = set(spec["parameterNames"])
    if binding["proof"]["kind"] == "mean-speed":
        names.add("operationSpeedThreshold")
    if (
        binding.get("economizerMethod") == "fixed-high-limit"
        and "economizerTemperatureMargin" in names
    ):
        names.add("fixedHighLimitTemperature")
    associated = associated_target(condition)
    if spec["resultKind"] == "window" and associated:
        if binding["optionalTargets"][associated[0]].get("kind") != "absent":
            names.add("trackingAllowance")
    if overrides is None:
        overrides = {}
    if not isinstance(overrides, dict):
        raise Refusal("invalid_configuration", "/parameters")
    errors = []
    for name in overrides:
        if not isinstance(name, str) or name not in names:
            errors.append((f"/parameters/{pointer(str(name))}", "invalid_configuration"))
    wire, evidence = {}, {}
    for name in sorted(names):
        definition = definitions[name]
        source = float(spec["defaultOverridesByGroup"].get(name, definition["sourceDefault"]))
        unit = definition["sourceUnit"]
        canonical = inverse(source, unit)
        if name in overrides:
            value = overrides[name]
            bounds = definition["schemaBounds"]
            valid = finite(value)
            if valid:
                canonical = float(value)
                valid = (
                    ("minimum" not in bounds or canonical >= bounds["minimum"])
                    and ("maximum" not in bounds or canonical <= bounds["maximum"])
                    and ("exclusiveMinimum" not in bounds or canonical > bounds["exclusiveMinimum"])
                    and (bounds["type"] != "integer" or canonical.is_integer())
                )
            if not valid:
                errors.append((f"/parameters/{name}", "invalid_configuration"))
                continue
        try:
            effective = forward(canonical, unit)
        except ArithmeticUnavailable:
            errors.append((f"/parameters/{name}", "unrepresentable_static_value"))
            continue
        wire[name] = effective
        evidence[name] = {
            "canonicalValue": canonical,
            "canonicalUnit": definition["canonicalUnit"],
            "nominalSourceValue": source,
            "sourceUnit": unit,
            "effectiveWireValue": effective,
            "wireHex": effective.hex(),
            "explicitOverride": name in overrides,
        }
    for lower in sorted(wire):
        upper = "maximum" + lower[len("minimum") :] if lower.startswith("minimum") else None
        if upper in wire and not wire[lower] < wire[upper]:
            errors.append((f"/parameters/{lower}", "invalid_configuration"))
    for maximum, window in (
        ("mixingMaximumSpanSeconds", "mixingWindowSeconds"),
        ("maximumSpanSeconds", "analysisWindowSeconds"),
    ):
        if maximum in wire and window in wire and not wire[maximum] > wire[window]:
            errors.append((f"/parameters/{maximum}", "invalid_configuration"))
    if errors:
        path, code = min(errors)
        raise Refusal(code, path)
    return wire, evidence, spec
