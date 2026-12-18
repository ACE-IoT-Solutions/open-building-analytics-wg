"""Supply declared parameter DATA; native SQL resolves units, domains and ordering."""

import struct

from . import engine, metadata
from .codec import Number
from .errors import Refusal, pointer

ASSOCIATED = {
    "air.low-sat": ("supplyTemperatureTarget", "supplyTemperature"),
    "air.high-sat": ("supplyTemperatureTarget", "supplyTemperature"),
    "air.no-sat-target-reset": ("supplyTemperatureTarget", "supplyTemperature"),
    "air.low-duct-pressure": ("ductPressureTarget", "ductPressure"),
    "air.high-duct-pressure": ("ductPressureTarget", "ductPressure"),
    "air.no-pressure-target-reset": ("ductPressureTarget", "ductPressure"),
    "hw.high-loop-pressure": ("loopPressureTarget", "loopPressure"),
    "hw.no-loop-pressure-target-reset": ("loopPressureTarget", "loopPressure"),
    "hw.high-supply-water-temperature": ("supplyWaterTemperatureTarget", "supplyWaterTemperature"),
    "hw.no-supply-water-target-reset": ("supplyWaterTemperatureTarget", "supplyWaterTemperature"),
    "hw.low-water-delta-t": ("supplyWaterTemperatureTarget", "supplyWaterTemperature"),
}


def association(condition_id):
    return ASSOCIATED.get(condition_id[6:])


def _number(value, lexical):
    if type(value) in (int, float) or (lexical and type(value) is Number):
        try:
            return float(value), True
        except (OverflowError, ValueError):
            pass
    return None, False


def inputs(spec, binding, overrides, lexical=False):
    if overrides is None:
        overrides = {}
    if type(overrides) is not dict or any(type(k) is not str for k in overrides):
        raise Refusal("invalid_configuration", "/parameters")
    names = set(spec["parameterNames"])
    if binding["proof"]["kind"] == "mean-speed":
        names.add("operationSpeedThreshold")
    if (
        binding.get("economizerMethod") == "fixed-high-limit"
        and "economizerTemperatureMargin" in names
    ):
        names.add("fixedHighLimitTemperature")
    target = association(spec["conditionId"])
    if spec["resultKind"] == "window" and target:
        if binding["optionalTargets"][target[0]].get("kind") != "absent":
            names.add("trackingAllowance")
    errors = [
        ("/parameters/" + pointer(k), "invalid_configuration") for k in overrides if k not in names
    ]
    definitions = {}
    for i in (1, 2, 3):
        definitions.update(metadata.data("spec/aircx/parameters/definitions-" + str(i) + ".json"))
    rows = []
    for name in sorted(names):
        definition = definitions[name]
        defaults = spec["defaultOverridesByGroup"]
        nominal = float(defaults.get(name, definition["sourceDefault"]))
        override, valid = _number(overrides[name], lexical) if name in overrides else (None, True)
        bounds = definition["schemaBounds"]
        rows.append(
            (
                name,
                nominal,
                override,
                name in overrides,
                valid,
                definition["sourceUnit"],
                definition["canonicalUnit"],
                bounds.get("minimum"),
                bounds.get("maximum"),
                bounds.get("exclusiveMinimum"),
                bounds["type"] == "integer",
                struct.unpack(">q", struct.pack(">d", nominal))[0],
                struct.unpack(">q", struct.pack(">d", override))[0]
                if override is not None
                else None,
            )
        )
    return rows, errors


def resolve(connection, backend, supplied, errors):
    engine.relation(
        connection,
        backend,
        "aircx_parameter_inputs",
        (
            "name",
            "nominal_default",
            "override_value",
            "explicit_override",
            "kind_valid",
            "source_unit",
            "canonical_unit",
            "bound_min",
            "bound_max",
            "exclusive_min",
            "integral",
            "nominal_bits",
            "override_bits",
        ),
        (
            "TEXT",
            "DOUBLE PRECISION",
            "DOUBLE PRECISION",
            "BOOLEAN",
            "BOOLEAN",
            "TEXT",
            "TEXT",
            "DOUBLE PRECISION",
            "DOUBLE PRECISION",
            "DOUBLE PRECISION",
            "BOOLEAN",
            "BIGINT",
            "BIGINT",
        ),
        supplied,
    )
    connection.execute((engine.BASE / "stages/parameters.sql").read_text())
    native_errors = engine.fetch(
        connection, backend, "SELECT name,error_code FROM aircx_parameter_errors"
    )
    errors += [("/parameters/" + pointer(r["name"]), r["error_code"]) for r in native_errors]
    if errors:
        path, code = min(errors)
        raise Refusal(code, path)
