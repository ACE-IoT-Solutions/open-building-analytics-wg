"""NONLIVE static canonical/default/wire validation; no detector or row arithmetic."""

import json
import math

from aircx_clock import ContractError, segment
from aircx_static import PROPOSAL, allowed_parameters, validate_override_shape

PARAMETER_CONTRACT = json.loads((PROPOSAL / "parameter-contract.json").read_text())
DEFINITIONS = {}
for path in PARAMETER_CONTRACT["definitionParts"]:
    DEFINITIONS.update(json.loads((PROPOSAL / path).read_text()))
R = 9.0 / 5.0
INCH = float(PARAMETER_CONTRACT["fixedPolicy"]["inWaterPaLiteral"])
PSI = float(PARAMETER_CONTRACT["fixedPolicy"]["psiPaLiteral"])


def checked(value, path):
    if not math.isfinite(value):
        raise ContractError(
            "unrepresentable_static_value", path, "nonfinite static conversion"
        )
    return value


def canonical_default(source_value, source_unit, path):
    number = float(source_value)
    if source_unit == "°F":
        difference = checked(number - 32.0, path)
        return checked(difference / R, path)
    if source_unit == "°F difference":
        return checked(number / R, path)
    if source_unit == "inH2O":
        return checked(number * INCH, path)
    if source_unit == "psi":
        return checked(number * PSI, path)
    if source_unit in ("%", "percentage-points", "count", "s"):
        return number
    raise RuntimeError("unreviewed static default unit")


def effective_wire(canonical, source_unit, path):
    number = float(canonical)
    if source_unit == "°F":
        product = checked(number * R, path)
        return checked(product + 32.0, path)
    if source_unit == "°F difference":
        return checked(number * R, path)
    if source_unit == "inH2O":
        return checked(number / INCH, path)
    if source_unit == "psi":
        return checked(number / PSI, path)
    if source_unit in ("%", "percentage-points", "count", "s"):
        return number
    raise RuntimeError("unreviewed static wire unit")


def resolve_parameters(condition, binding, overrides):
    validate_override_shape(condition, binding, overrides)
    permitted = allowed_parameters(condition, binding)
    canonical, wire, evidence = {}, {}, {}
    for name in sorted(permitted):
        definition = DEFINITIONS[name]
        source_value = float(
            condition.get("defaultOverridesByGroup", {}).get(
                name, definition["sourceDefault"]
            )
        )
        path = "/parameters/" + segment(name)
        default = canonical_default(source_value, definition["sourceUnit"], path)
        value = float(overrides[name]) if name in overrides else default
        effective = effective_wire(value, definition["sourceUnit"], path)
        canonical[name], wire[name] = value, effective
        evidence[name] = {
            "canonicalValue": value,
            "canonicalUnit": definition["canonicalUnit"],
            "nominalSourceValue": source_value,
            "sourceUnit": definition["sourceUnit"],
            "effectiveWireValue": effective,
            "wireHex": effective.hex(),
            "explicitOverride": name in overrides,
        }
    pairs = [
        ("minimumOutdoorTemperature", "maximumOutdoorTemperature"),
        ("minimumReturnTemperature", "maximumReturnTemperature"),
        ("minimumMixedTemperature", "maximumMixedTemperature"),
        ("minimumLoopPressure", "maximumLoopPressure"),
        ("minimumSupplyWaterTemperature", "maximumSupplyWaterTemperature"),
        ("minimumReturnWaterTemperature", "maximumReturnWaterTemperature"),
        ("mixingWindowSeconds", "mixingMaximumSpanSeconds"),
        ("analysisWindowSeconds", "maximumSpanSeconds"),
    ]
    issues = []
    for lower, upper in pairs:
        if lower in wire and upper in wire and not wire[lower] < wire[upper]:
            issues.append(
                (
                    "/parameters/" + min(lower, upper),
                    f"effective {lower} must be strictly below {upper}",
                )
            )
    if issues:
        path, message = min(issues)
        raise ContractError("invalid_configuration", path, message)
    return {"canonical": canonical, "wire": wire, "evidence": evidence}
