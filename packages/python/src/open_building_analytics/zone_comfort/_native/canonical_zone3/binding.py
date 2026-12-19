"""Explicit commissioned bindings and boundary-only unit normalization."""

from typing import Any

import math
from numbers import Real
import numpy as np
import pandas as pd
from .errors import AdmissionError, pointer
from .numeric import cell
from .role_policy import lookup, QUANTITY_UNITS

UNITS = frozenset(("degC", "K", "Pa", "m3/s", "W", "A", "%", "1"))
CONVERSIONS = {
    ("percent-RH", "1"): "divide100",
    ("ppm", "1"): "divide1000000",
    ("%", "1"): "divide100",
    ("degF", "degC"): "fahrenheit",
    ("L/s", "m3/s"): "divide1000",
    ("kW", "W"): "multiply1000",
    ("kPa", "Pa"): "multiply1000",
}


def validate(binding):
    if not isinstance(binding, dict):
        raise AdmissionError("invalid_configuration", "/binding")
    issues = []
    for role, row in binding.items():
        if type(role) is not str or not role:
            issues.append("/binding")
            continue
        where = pointer("binding", role)
        if not isinstance(row, dict):
            issues.append(where)
            continue
        if not isinstance(row.get("column"), str) or not row["column"]:
            issues.append(where + "/column")
        policy = lookup(role)
        unit = row.get("unit")
        unit_valid = type(unit) is str and unit in UNITS
        if not unit_valid:
            issues.append(where + "/unit")
        elif policy is not None and unit != policy["unit"]:
            issues.append(where + "/unit")
        default_carrier = policy["carrier"] if policy is not None else "numeric"
        carrier = row.get("carrier", default_carrier)
        carrier_valid = type(carrier) is str and carrier in ("numeric", "signal", "opaque")
        if not carrier_valid:
            issues.append(where + "/carrier")
        elif policy is not None and carrier != policy["carrier"]:
            issues.append(where + "/carrier")
        if carrier_valid and carrier == "opaque" and unit_valid and unit != "1":
            issues.append(where + "/carrier")
        if policy is not None and "quantity" in row:
            declared_quantity = row["quantity"]
            if type(declared_quantity) is not str or declared_quantity != policy["quantity"]:
                issues.append(where + "/quantity")
        if policy is None:
            quantity = row.get("quantity")
            if type(quantity) is not str or quantity not in QUANTITY_UNITS:
                issues.append(where + "/quantity")
            elif unit_valid and unit != QUANTITY_UNITS[quantity]:
                issues.append(where + "/unit")
            if "qualityBounds" not in row:
                issues.append(where + "/qualityBounds")
        source = row.get("sourceUnit", unit)
        if "sourceUnit" in row and type(source) is not str:
            issues.append(where + "/sourceUnit")
        elif unit_valid and type(source) is str:
            if source != unit and (source, unit) not in CONVERSIONS:
                issues.append(where + "/sourceUnit")
            if carrier_valid and carrier == "opaque" and source != unit:
                issues.append(where + "/sourceUnit")
        for key in ("missingValues", "qualityBounds"):
            if key not in row:
                continue
            values = row[key]
            if not isinstance(values, (list, tuple)) or (
                key == "qualityBounds" and len(values) != 2
            ):
                issues.append(where + "/" + key)
                continue
            for value in values:
                if value is None and key == "qualityBounds":
                    continue
                try:
                    if (
                        isinstance(value, bool)
                        or not isinstance(value, Real)
                        or not math.isfinite(float(value))
                    ):
                        issues.append(where + "/" + key)
                except (ValueError, TypeError, OverflowError):
                    issues.append(where + "/" + key)
        if set(row) - {
            "column",
            "unit",
            "sourceUnit",
            "carrier",
            "missingValues",
            "qualityBounds",
            "quantity",
        }:
            issues.append(where)
    if issues:
        raise AdmissionError("invalid_configuration", min(issues))
    return binding


def converted(value, operation, signal=False):
    number, reason = cell(value, signal=signal)
    if reason:
        return number, reason
    if signal and isinstance(number, (bool, np.bool_)):
        return number, ""
    if operation == "divide100":
        return number / 100.0, ""
    if operation == "divide1000000":
        return number / 1000000.0, ""
    if operation == "divide1000":
        return number / 1000.0, ""
    if operation == "multiply1000":
        return number * 1000.0, ""
    if operation == "fahrenheit":
        return ((number - 32.0) * 5.0) / 9.0, ""
    return number, ""


def apply(frame, binding):
    if not isinstance(frame, pd.DataFrame):
        raise AdmissionError("invalid_input", "/frame")
    columns, carriers, units, witness, conversion_reasons = {}, {}, {}, {}, {}
    for role, row in binding.items():
        policy = lookup(role)
        carrier = row.get("carrier", policy["carrier"] if policy is not None else "numeric")
        carriers[role] = carrier
        units[role] = row["unit"]
        if row["column"] not in frame:
            continue
        column = frame[row["column"]]
        source = row.get("sourceUnit", row["unit"])
        operation = CONVERSIONS.get((source, row["unit"])) if source != row["unit"] else None
        if operation is not None:
            original = column.copy()
            values = [
                converted(value, operation, signal=carrier == "signal") for value in column.tolist()
            ]
            preserved_boolean = carrier == "signal" and any(
                isinstance(value, (bool, np.bool_)) for value, _ in values
            )
            column = pd.Series(
                [value for value, _ in values],
                index=column.index,
                dtype=object if preserved_boolean else "float64",
            )
            conversion_reasons[role] = pd.Series(
                [code for _, code in values], index=column.index, dtype=object
            )
            witness[role] = {
                "original": original,
                "effective": column.copy(),
                "sourceUnit": source,
                "canonicalUnit": row["unit"],
                "operation": operation,
            }
        columns[role] = column
    result: Any = pd.DataFrame(columns, index=frame.index)
    result.attrs.update(frame.attrs)
    result.attrs.update(
        role_units=units,
        _canonical_binding=binding,
        _canonical_unit_witnesses=witness,
        _canonical_conversion_reasons=conversion_reasons,
    )
    return result, carriers
